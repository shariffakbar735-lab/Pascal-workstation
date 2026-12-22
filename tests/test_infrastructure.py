"""Infrastructure operations through the desktop dispatcher and real signed reviews."""

import json
import os
import socket
import sqlite3
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import legacy_schema
import paramiko
import test_development
import test_laboratory
import yaml

from pascal import (
    agents,
    infra_cloud,
    infra_core,
    infra_kube,
    infra_local,
    knowledge,
    lifecycle,
    permissions,
    projects,
    store,
)


class InfrastructureTests(unittest.TestCase):
    base = test_laboratory.LabTests
    dev = test_development.DevelopmentTests
    manager, op, grant, step = base.manager, base.op, base.grant, base.step
    switch, register, begin, wait, review = (
        base.switch,
        base.register,
        base.begin,
        base.wait,
        base.review,
    )
    setUp, allow, dispatch, call, profile = (
        dev.setUp,
        dev.allow,
        dev.dispatch,
        dev.call,
        dev.profile,
    )

    def i(self, op, **kw):
        return self.call("infra." + op, **kw)

    def see(self, action, profile="Local", **kw):
        return self.i("inspect", action=action, profile=profile, **kw)

    def plan(self, action, profile="Local", **kw):
        return self.i("plan", action=action, profile=profile, **kw)

    def apply(self, row):
        return self.i("apply", report=row["run"], confirm=row["confirmation"])

    def add(self, provider, **cfg):
        return self.i(
            "profile",
            name="lab",
            provider=provider,
            environment="Test",
            settings=json.dumps(cfg),
        )

    def mock_cli(self, side):
        for obj in [
            patch.object(infra_core, "executable", return_value=str(Path(os.__file__))),
            patch.object(infra_core.Bound, "command", side_effect=side),
        ]:
            value = obj.start()
            self.addCleanup(obj.stop)
        return value

    def test_docker_network_and_volume_inventory(self):
        self.add("Docker")

        def docker(*args, **kw):
            if "info" in args:
                return "engine"
            if "volume" in args:
                self.assertNotIn("--no-trunc", args)
                return '{"Name":"my-data","Driver":"local"}'
            if "inspect" in args:
                return '[{"Id":"abcd","Name":"testnet","Scope":"local","Containers":{"1":{"Name":"live"}}}]'
            return ""

        cmd = self.mock_cli(docker)
        self.assertIn("my-data", str(self.see("Volumes", "lab")))
        self.assertIn("live", str(self.see("Network", "lab", resource="testnet")))
        with self.assertRaises(ValueError):
            self.plan("Remove network", "lab", resource="testnet")
        self.assertFalse(any("rm" in c.args for c in cmd.call_args_list))

    def test_sftp_project_file_fixture(self):
        import stat
        from io import BytesIO
        from types import SimpleNamespace

        self.add(
            "SSH",
            host="example.invalid",
            port="22",
            user="demo",
            identity="SHA256:" + "a" * 43,
            host_pin="SHA256:" + "b" * 43,
        )
        with (
            patch("pascal.infra_access.connection"),
            patch("paramiko.SFTPClient") as client,
        ):
            s = client.return_value
            s.lstat.return_value = SimpleNamespace(
                st_mode=stat.S_IFREG, st_size=4, st_mtime=10
            )
            s.open.side_effect = lambda *_: BytesIO(b"test")
            row = self.plan(
                "SFTP download", "lab", resource="/file.txt", file="new.txt"
            )
            self.assertFalse((self.p / "new.txt").exists())
            self.apply(row)
            self.assertEqual((self.p / "new.txt").read_bytes(), b"test")
            with self.assertRaises(ValueError):
                self.plan("SFTP download", "lab", resource="/file.txt", file="new.txt")
            with self.assertRaises((ValueError, PermissionError)):
                self.plan(
                    "SFTP download", "lab", resource="/file.txt", file="../new.txt"
                )

    def test_stale_editor_and_expired_plan(self):
        import time

        p = self.p / "editor.yaml"
        p.write_text("key: 1")
        rev = self.see("Open configuration", file=p.name)["artifact"]
        p.write_text("key: 2")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.plan("Save configuration", file=p.name, text="key: 3", baseline=rev)
        row = self.plan("Save configuration", file=p.name, text="key: 4")
        with patch("time.time", return_value=time.time() + 901):
            with self.assertRaisesRegex(ValueError, "expired"):
                self.apply(row)
        self.assertEqual(p.read_text(), "key: 2")

    def test_recreated_profile_rejects_old_generation(self):
        p = self.add("Docker")
        self.i("revoke", name="lab", revision=p["revision"])
        self.add("Docker")
        with self.assertRaisesRegex(ValueError, "profile changed"):
            self.see("Containers", "lab", revision=p["revision"])

    def test_aws_metadata_owner_and_logs(self):
        self.aws()
        with patch.object(infra_cloud, "session") as session:
            client = session.return_value.return_value
            client.get_caller_identity.return_value = {
                "Account": "123456789012",
                "Arn": "abc",
            }
            client.head_object.return_value = dict(
                ContentLength=8, Metadata={"data": "withheld"}
            )
            r = self.see(
                "Object metadata", "lab", resource="example-bucket", option="item"
            )
            self.assertNotIn("withheld", str(r))
            self.assertEqual(
                client.head_object.call_args.kwargs["ExpectedBucketOwner"],
                "123456789012",
            )
            client.filter_log_events.return_value = {
                "events": [
                    dict(
                        timestamp=123, logStreamName="server", message="API_KEY=hidden"
                    )
                ]
            }
            self.assertNotIn(
                "hidden",
                str(
                    self.see("CloudWatch logs", "lab", resource="/app/log", option="20")
                ),
            )

    def test_real_kubeconfig_fixture_and_services(self):
        (self.p / ".kube").mkdir()
        (self.p / ".kube" / "config").write_text(
            "current-context: a\ncontexts:\n- name: a\n  context:\n    cluster: demo\n    user: operator\n"
        )
        with patch.object(Path, "home", return_value=self.p):
            ctx = self.i("contexts")
            self.assertEqual(ctx["contexts"][0]["cluster"], "demo")
            self.assertNotIn("operator", str(ctx))
        if os.name == "nt":
            self.assertTrue(self.see("Services")["data"]["services"])

    def test_kube_scale_subresource_and_generation(self):
        cli = self.cluster()
        row = self.plan("Scale", "lab", resource="web", option="deployments:3")
        result = self.apply(row)
        self.assertEqual(result["rollback"]["option"], "deployments:2")
        self.assertTrue(
            any("--subresource=scale" in c.args for c in cli.call_args_list)
        )
        self.assertTrue(
            any("--resource-version=5" in c.args for c in cli.call_args_list)
        )

    def test_schema_ten_fault_rollback(self):
        self.profile(
            "Database", "app", driver="SQLite", path="old.db", access="Read only"
        )
        with store.db() as c:
            before = c.execute("SELECT sealed FROM dev_profiles").fetchone()[0]
            legacy_schema.drop_infrastructure(c)
            c.execute("PRAGMA user_version=10")
            c.execute("CREATE TABLE infra_history(fault)")
        with self.assertRaises(sqlite3.OperationalError):
            store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 10)
            self.assertFalse(
                c.execute(
                    "SELECT name FROM sqlite_master WHERE name='infra_profiles'"
                ).fetchone()
            )
            c.execute("DROP TABLE infra_history")
        store.initialize()
        store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 12)
            self.assertEqual(
                c.execute("SELECT sealed FROM dev_profiles").fetchone()[0], before
            )
            self.assertFalse(c.execute("PRAGMA foreign_key_check").fetchall())

    def test_workstation_dashboard_real_samples(self):
        self.assertEqual(self.i("home")["project"], self.pid)
        self.assertGreater(self.see("Health")["data"]["memory_total"], 0)
        self.assertTrue(self.see("Network interfaces")["data"]["interfaces"])
        self.assertTrue(self.see("Processes")["data"]["processes"])
        # patch.dict(os.environ) loses empty native variables when restored on Windows.
        with patch.object(infra_local, "os", wraps=os) as local_os:
            local_os.environ = {
                "APP_PASSWORD": "hidden-value",
                "PUBLIC_SETTING": "not-for-display",
            }
            got = self.see("Environment names")
            self.assertIn("PUBLIC_SETTING", str(got))
            self.assertNotIn("not-for-display", str(got))
            self.assertNotIn("APP_PASSWORD", str(got))

    def test_configuration_diff_history_and_replay(self):
        p = self.p / "app.yaml"
        p.write_bytes(b"count: 1\r\n")
        self.assertIn("app.yaml", str(self.see("Project configurations")))
        self.assertEqual(
            self.see("Open configuration", file=p.name)["data"]["format"], "YAML"
        )
        row = self.plan("Save configuration", file=p.name, text="count: 2\n")
        self.assertIn("+count: 2", row["data"]["diff"])
        self.assertNotIn("private", row)
        with self.assertRaises(ValueError):
            self.i("apply", report=row["run"], confirm="yes")
        self.assertEqual(p.read_bytes(), b"count: 1\r\n")
        receipt = self.apply(row)
        self.assertEqual(p.read_bytes(), b"count: 2\r\n")
        self.assertEqual(
            self.i("report", report=row["run"])["consumed"], receipt["run"]
        )
        with self.assertRaises(ValueError):
            self.apply(row)

    def test_stale_plan_and_modified_file(self):
        p = self.p / "app.json"
        p.write_text("{}")
        row = self.plan("Save configuration", file=p.name, text='{"x":1}')
        p.write_text('{"edited":true}')
        with self.assertRaises(ValueError):
            self.apply(row)
        self.assertIn("edited", p.read_text())

    def test_secret_input_and_invalid_config(self):
        p = self.p / "app.yaml"
        p.write_text("password: private-value")
        self.assertNotIn(
            "private-value", str(self.see("Open configuration", file=p.name))
        )
        p.write_text("a: 1")
        for text in ["a: [", "a: 1\na: 2", "password: private-value", "a: &a [*a]"]:
            with self.assertRaises(ValueError):
                self.plan("Save configuration", file=p.name, text=text)
        with self.assertRaises((PermissionError, ValueError)):
            self.see("Open configuration", file="../outside.yaml")
        self.assertIn(
            "Structural", infra_local.validate("main.tf", 'resource "type" "id" {}')[1]
        )
        with self.assertRaises(ValueError):
            infra_local.validate("main.tf", "resource {")

    def test_logs_redaction_history_and_machine_isolation(self):
        (self.p / "app.log").write_text(
            "INFO OK\nERROR unavailable\nAuthorization: Bearer private-value\nDB_PASSWORD=leave-out"
        )
        row = self.see("Application log", file="app.log")
        self.assertIn("ERROR", str(row))
        self.assertNotIn("private-value", str(row))
        self.assertNotIn("leave-out", str(row))
        with patch("socket.gethostname", return_value="other-machine"):
            with self.assertRaises(ValueError):
                self.i("report", report=row["run"])
        self.switch(self.register("Bravo"))
        self.assertFalse(self.i("home")["history"])
        with self.assertRaises(ValueError):
            self.i("report", report=row["run"])

    def test_publish_summary_only(self):
        with projects.use(self.pid):
            cid = knowledge.manage("collection", {"name": "Records"})
        (self.p / "test.log").write_text("do-not-index-this")
        row = self.see("Application log", file="test.log")
        result = self.i("publish", report=row["run"], collection=cid)
        self.assertGreater(result["chunks"], 0)
        with store.db() as c:
            self.assertNotIn(
                "do-not-index-this",
                str([tuple(x) for x in c.execute("SELECT * FROM kb_chunks")]),
            )
            self.assertIn(
                "/infrastructure/",
                c.execute(
                    "SELECT location FROM kb_sources WHERE id=?", (result["source"],)
                ).fetchone()[0],
            )

    def test_supervised_evidence_only(self):
        self.switch("")
        row = self.see("Health")
        a = self.manager(
            "create", config=dict(agents.template(), tools=["infra.evidence"])
        )
        args = dict(report=row["run"])
        with self.assertRaises(PermissionError):
            self.begin(self.step("infra.evidence", args, a))
        a = self.grant(a, "infra.evidence")
        oid = self.begin(self.step("infra.evidence", args, a))
        self.review(oid, "infra.evidence")
        self.assertEqual(self.wait(oid)["state"], "completed")
        with self.assertRaises((ValueError, PermissionError)):
            self.begin(self.step("infra.apply", args, a))

    def test_worker_boundary(self):
        from pascal import machines

        self.assertEqual(
            set(machines.OPS),
            {"system.info", "machine.sample", "files.hash", "hash.text"},
        )
        self.assertFalse(self.i("home")["machines"])
        with self.assertRaises((ValueError, PermissionError)):
            self.call("remote.run", machine="0" * 32, operation="infra.apply")
        with self.assertRaises(ValueError):
            self.see("Health", profile="0" * 32)

    def test_sqlite_health_schema_and_backup(self):
        self.profile(
            "Database", "app", driver="SQLite", path="db.db", access="Read and write"
        )
        cx = sqlite3.connect(self.p / "db.db")
        cx.execute("CREATE TABLE customers(id INTEGER)")
        cx.close()
        self.add("Database", database="app")
        self.assertEqual(
            self.see("Database health", "lab")["data"]["quick_check"], "ok"
        )
        self.assertIn("customers", str(self.see("Schema inventory", "lab")))
        self.apply(self.plan("SQLite backup", "lab", file="copy.db"))
        self.assertTrue((self.p / "copy.db").is_file())
        with self.assertRaises(ValueError):
            self.plan("SQLite backup", "lab", file="copy.db")

    def test_remote_database_read_only_fixtures(self):
        for driver in ["MySQL", "PostgreSQL"]:
            self.profile(
                "Database",
                driver,
                driver=driver,
                host="localhost",
                user="app",
                port="1234",
                database="db",
                access="Read only",
            )
            row = self.add("Database", database=driver)
            with patch(
                "pascal.dev_services.remote_sql", return_value={"rows": [["42"]]}
            ) as query:
                self.see("Database health", "lab")
                self.assertFalse(query.call_args.args[-1])
                self.assertIn("SELECT", query.call_args.args[1])
            self.i("revoke", name="lab", revision=row["revision"])

    def docker(self):
        self.add("Docker")
        self.state = "exited"
        self.id = "f" * 64

        def docker(*args, **kw):
            self.assertEqual(args[0], "--host")
            args = args[2:]
            if args[0] == "info":
                return "engine"
            if args[:2] == ("container", "inspect"):
                return json.dumps(
                    [
                        dict(
                            Id=self.id,
                            State={"Status": self.state},
                            Config={"Env": ["X=never-show"]},
                            NetworkSettings=dict(Ports={}, Networks={}),
                        )
                    ]
                )
            if args[:2] == ("container", "start"):
                self.state = "running"
                return ""
            if args[:2] == ("container", "stop"):
                self.state = "exited"
                return ""
            if args[:2] == ("volume", "inspect"):
                return '[{"Driver":"local","Name":"data"}]'
            if args[0] == "ps":
                return "abc busy"
            if args[:2] == ("image", "inspect"):
                return '[{"Id":"test","Config":{"Env":["SECRET=never-show"]}}]'
            if args[:2] == ("image", "history"):
                return '{"Size":"8MB","CreatedBy":"never-show"}'
            if args[:2] == ("image", "ls"):
                return ""
            if args[:2] == ("compose", "--project-name"):
                return ""
            if args[0] == "build":
                self.assertTrue((Path(kw["cwd"]) / "Dockerfile").exists())
                return ""
            raise AssertionError(args)

        return self.mock_cli(docker)

    def test_container_change_and_reviewed_rollback(self):
        cli = self.docker()
        row = self.plan("Start", "lab", resource="app")
        self.assertNotIn("never-show", str(row))
        receipt = self.apply(row)
        self.assertEqual(self.state, "running")
        undo = self.i("plan", **receipt["rollback"], origin=receipt["run"])
        self.apply(undo)
        self.assertEqual(self.state, "exited")
        self.assertTrue(any(c.args[-1] == self.id for c in cli.call_args_list))

    def test_docker_preflight_drift(self):
        self.docker()
        r = self.plan("Start", "lab", resource="app")
        self.id = "b" * 64
        with self.assertRaisesRegex(ValueError, "changed"):
            self.apply(r)
        self.assertEqual(self.state, "exited")
        with self.assertRaises(ValueError):
            self.plan("Start", "lab", resource="--help")

    def test_volume_in_use_protected(self):
        cli = self.docker()
        with self.assertRaisesRegex(ValueError, "in use"):
            self.plan("Remove volume", "lab", resource="data")
        self.assertFalse(any("rm" in c.args for c in cli.call_args_list))

    def test_image_layers_and_authorized_build(self):
        self.docker()
        self.assertNotIn("never-show", str(self.see("Layers", "lab", resource="app:1")))
        (self.p / "ctx").mkdir()
        (self.p / "ctx/Dockerfile").write_text("FROM scratch\n")
        r = self.plan("Build image", "lab", resource="app:1", file="ctx")
        self.assertNotIn("never-show", str(self.apply(r)))
        (self.p / "ctx/.env").write_text("hidden-value")
        with self.assertRaises((ValueError, PermissionError)):
            self.plan("Build image", "lab", resource="app:1", file="ctx")

    def test_compose_isolated_project(self):
        self.docker()
        p = self.p / "compose.yaml"
        p.write_text("services:\n  app:\n    image: my-app:1\n")
        r = self.plan("Compose up", "lab", resource="sample", file=p.name)
        self.assertIn("my-app", str(r))
        self.apply(r)
        p.write_text("services:\n  app:\n    image: app\n    volumes: [/:/host]\n")
        with self.assertRaises(ValueError):
            self.plan("Compose up", "lab", resource="sample", file=p.name)

    def cluster(self):
        self.add("Kubernetes", context="lab", namespace="test")
        self.kube = {
            "current-context": "prod",
            "contexts": [
                {"name": "lab", "context": {"cluster": "dev", "user": "operator"}}
            ],
            "clusters": [
                {
                    "name": "dev",
                    "cluster": {
                        "server": "https://example.invalid",
                        "certificate-authority-data": "fixture",
                    },
                }
            ],
            "users": [{"name": "operator", "user": {"token": "never-show"}}],
        }
        obj = patch.object(
            infra_kube,
            "kubeconfig",
            side_effect=lambda: (self.kube, infra_core.digest(self.kube)),
        )
        obj.start()
        self.addCleanup(obj.stop)

        def client(*args):
            self.assertIn("--context", args)
            self.assertIn("lab", args)
            self.assertIn("test", args)
            if "can-i" in args:
                return "yes"
            if "secrets" in args:
                self.assertTrue(args[-1].startswith("custom-columns="))
                return "NAME        VERSION\ninternal    1"
            if "get" in args:
                return json.dumps(
                    {
                        "kind": "Deployment",
                        "metadata": {
                            "name": "web",
                            "resourceVersion": "5",
                            "annotations": {"deployment.kubernetes.io/revision": "3"},
                        },
                        "spec": {
                            "replicas": 2,
                            "template": {
                                "spec": {
                                    "containers": [
                                        {
                                            "name": "web",
                                            "env": [{"value": "never-show"}],
                                        }
                                    ]
                                }
                            },
                        },
                    }
                )
            return ""

        return self.mock_cli(client)

    def test_kube_context_workload_and_secret_projection(self):
        self.cluster()
        self.assertEqual(self.i("contexts")["current"], "prod")
        self.assertNotIn("never-show", str(self.see("deployments", "lab")))
        self.assertIn("internal", str(self.see("secrets", "lab")))
        self.kube["users"][0]["user"] = {"exec": {"command": "forbidden"}}
        with self.assertRaises(ValueError):
            self.see("nodes", "lab")

    def test_manifest_diff_namespace_drift_and_rollout(self):
        cli = self.cluster()
        p = self.p / "deploy.yaml"
        doc = dict(
            kind="Deployment",
            apiVersion="apps/v1",
            metadata={"name": "web", "namespace": "wrong"},
            spec={"replicas": 3},
        )
        p.write_text(yaml.safe_dump(doc))
        with self.assertRaises(ValueError):
            self.plan("Apply manifest", "lab", file=p.name)
        doc["metadata"]["namespace"] = "test"
        p.write_text(yaml.safe_dump(doc))
        plan = self.plan("Apply manifest", "lab", file=p.name)
        self.assertIn("replicas", plan["data"]["diff"])
        self.assertTrue(any("--dry-run=server" in c.args for c in cli.call_args_list))
        self.assertNotIn("never-show", str(plan))
        applied = self.apply(plan)
        self.assertEqual(applied["rollback"]["option"], "3")
        self.apply(self.i("plan", origin=applied["run"], **applied["rollback"]))
        self.assertTrue(any("undo" in x.args for x in cli.call_args_list))
        r = self.plan("Scale", "lab", resource="web", option="deployments:3")
        self.kube["clusters"][0]["cluster"]["server"] = "https://other.invalid"
        with self.assertRaises(ValueError):
            self.apply(r)

    def aws(self):
        return self.add(
            "AWS", profile="fixture", region="us-east-1", account="123456789012"
        )

    def test_cloud_sts_account_boundary_and_credentials(self):
        with self.assertRaises(ValueError):
            self.add(
                "AWS",
                profile="fixture",
                region="us-east-1",
                account="123456789012",
                password="hidden",
            )
        self.aws()
        with patch.object(infra_cloud, "session") as session:
            client = session.return_value.return_value
            client.get_caller_identity.return_value = {
                "Account": "111111111111",
                "Arn": "abc",
            }
            with self.assertRaisesRegex(ValueError, "account mismatch"):
                self.see("Instances", "lab")
            client.describe_instances.assert_not_called()
            client.get_caller_identity.return_value = {
                "Account": "123456789012",
                "Arn": "abc",
            }
            client.describe_instances.return_value = {
                "Reservations": [
                    {"Instances": [{"InstanceId": "i-12345678", "UserData": "hidden"}]}
                ]
            }
            result = self.see("Instances", "lab")
            self.assertIn("i-12345678", str(result))
            self.assertNotIn("hidden", str(result))

    def test_sdk_models_no_network(self):
        from botocore.credentials import Credentials

        with patch(
            "botocore.credentials.SharedCredentialProvider.load",
            return_value=Credentials("fixture", "fixture"),
        ):
            client = infra_cloud.session(dict(region="us-east-1", profile="fixture"))
            for name in ("sts", "ec2", "iam", "s3", "eks", "logs", "cloudwatch"):
                self.assertTrue(client(name).meta.endpoint_url.startswith("https://"))

    def test_aws_tag_requires_review_and_dry_run(self):
        from botocore.exceptions import ClientError

        self.aws()
        with patch.object(infra_cloud, "session") as session:
            client = session.return_value.return_value
            client.get_caller_identity.return_value = {
                "Account": "123456789012",
                "Arn": "abc",
            }
            client.describe_instances.return_value = {
                "Reservations": [{"Instances": [{"InstanceId": "i-12345678"}]}]
            }
            error = ClientError({"Error": {"Code": "DryRunOperation"}}, "CreateTags")
            client.create_tags.side_effect = [error, error, {}]
            r = self.plan(
                "Tag instance", "lab", resource="i-12345678", option="Owner=Lab"
            )
            self.assertTrue(client.create_tags.call_args.kwargs["DryRun"])
            self.apply(r)
            self.assertNotIn("DryRun", client.create_tags.call_args.kwargs)

    def test_ssh_loopback_pin_authentication_and_revocation(self):
        server = paramiko.RSAKey.generate(2048)
        key = paramiko.RSAKey.generate(2048)
        accepted = []

        class S(paramiko.ServerInterface):
            def get_allowed_auths(self, username):
                return "publickey"

            def check_auth_publickey(self, username, pub):
                accepted.append(username)
                return paramiko.AUTH_SUCCESSFUL if key == pub else paramiko.AUTH_FAILED

        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(2)
            listener.settimeout(10)

            def serve():
                for _ in range(2):
                    peer, _ = listener.accept()
                    with paramiko.Transport(peer) as t:
                        t.add_server_key(server)
                        try:
                            t.start_server(server=S())
                            t.join(6)
                        except (EOFError, OSError, paramiko.SSHException):
                            pass

            worker = threading.Thread(target=serve, daemon=True)
            worker.start()
            cfg = dict(
                host="127.0.0.1",
                port=str(listener.getsockname()[1]),
                user="demo",
                identity=key.fingerprint,
            )
            bad = self.add("SSH", host_pin=key.fingerprint, **cfg)
            with patch("paramiko.Agent") as agent:
                agent.return_value.get_keys.return_value = [key]
                with self.assertRaisesRegex(ValueError, "HOST KEY"):
                    self.see("Test SSH", "lab")
                agent.assert_not_called()
                self.i("revoke", name="lab", revision=bad["revision"])
                self.add("SSH", host_pin=server.fingerprint, **cfg)
                self.assertTrue(self.see("Test SSH", "lab")["data"]["authenticated"])
            worker.join(8)
            self.assertEqual(accepted, ["demo"])

    def test_network_policy_and_profile_bound_approval(self):
        profile = self.aws()
        payload = dict(
            id="infra.inspect", args={"profile": "lab", "action": "Identity"}
        )
        with self.assertRaises(permissions.PendingApproval) as event:
            self.dispatch("run", **payload)
        aid = self.allow(event.exception)
        self.i("revoke", name="lab", revision=profile["revision"])
        self.add("AWS", profile="new", region="us-east-2", account="111111111111")
        with patch.object(infra_cloud, "session") as session:
            with self.assertRaises(PermissionError):
                self.dispatch("run", approval_id=aid, **payload)
            projects.configure(self.pid, dict(network=False))
            with self.assertRaises(PermissionError):
                self.dispatch("run", **payload)
            session.assert_not_called()

    def test_timeout_and_cancellation_distinguished(self):
        for exc, outcome in [
            (lifecycle.Cancelled(), "cancelled"),
            (lifecycle.DeadlineExceeded(), "timeout"),
        ]:
            with patch.object(infra_local, "run", side_effect=exc):
                with self.assertRaises(type(exc)):
                    self.see("Health")
            row = self.i("home")["history"][0]
            self.assertEqual(row["outcome"], outcome)
            with projects.use(self.pid):
                self.assertIn(
                    lifecycle.runs(row["run"])["state"], {"cancelled", "failed"}
                )

    def test_uncertain_apply_is_consumed(self):
        self.docker()
        row = self.plan("Start", "lab", resource="app")
        from pascal import infra_docker

        original = infra_docker.run

        def interrupted(b, phase):
            if phase == "apply":
                raise RuntimeError("sensitive provider failure")
            return original(b, phase)

        with patch.object(infra_docker, "run", interrupted):
            with self.assertRaisesRegex(ValueError, "Reconcile"):
                self.apply(row)
        latest = self.i("home")["history"][0]
        self.assertEqual(latest["outcome"], "unconfirmed")
        with projects.use(self.pid):
            self.assertEqual(
                lifecycle.runs(latest["run"])["state"], "recovery_required"
            )
        self.assertNotIn("sensitive provider failure", str(latest))
        with self.assertRaises(ValueError):
            self.apply(row)
