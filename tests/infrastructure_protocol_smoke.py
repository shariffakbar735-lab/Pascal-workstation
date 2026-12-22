"""Run the real SSH/SFTP protocol on loopback and exercise AWS serializers offline."""

import io
import os
import socket
import stat
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import paramiko
from botocore.credentials import Credentials
from botocore.stub import Stubber

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import test_infrastructure

from pascal import infra_cloud, infra_core


def transfer():
    server = paramiko.RSAKey.generate(2048)
    identity = paramiko.RSAKey.generate(2048)
    content = b"status: operational\n"

    class Access(paramiko.ServerInterface):
        def get_allowed_auths(self, username):
            return "publickey"

        def check_auth_publickey(self, username, key):
            return (
                paramiko.AUTH_SUCCESSFUL
                if username == "fixture" and key == identity
                else paramiko.AUTH_FAILED
            )

        def check_channel_request(self, kind, chanid):
            return (
                paramiko.OPEN_SUCCEEDED
                if kind == "session"
                else paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED
            )

    class Files(paramiko.SFTPServerInterface):
        def lstat(self, path):
            if path != "/status.yaml":
                return paramiko.SFTP_NO_SUCH_FILE
            item = paramiko.SFTPAttributes()
            item.filename = "status.yaml"
            item.st_mode = stat.S_IFREG | 0o400
            item.st_size = len(content)
            item.st_mtime = item.st_atime = 1
            return item

        def open(self, path, flags, attr):
            if path != "/status.yaml" or flags & (
                os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC
            ):
                return paramiko.SFTP_PERMISSION_DENIED
            item = paramiko.SFTPHandle(flags)
            item.readfile = io.BytesIO(content)
            return item

    case = test_infrastructure.InfrastructureTests()
    done = threading.Event()
    try:
        case.setUp()
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(4)
            listener.settimeout(0.2)

            def serve():
                while not done.is_set():
                    try:
                        peer, _ = listener.accept()
                    except TimeoutError:
                        continue
                    except OSError:
                        return
                    with paramiko.Transport(peer) as transport:
                        transport.add_server_key(server)
                        transport.set_subsystem_handler(
                            "sftp", paramiko.SFTPServer, Files
                        )
                        transport.start_server(server=Access())
                        transport.join(12)

            thread = threading.Thread(target=serve, daemon=True)
            thread.start()
            case.add(
                "SSH",
                host="127.0.0.1",
                port=str(listener.getsockname()[1]),
                user="fixture",
                identity=identity.fingerprint,
                host_pin=server.fingerprint,
            )
            with patch("paramiko.Agent") as agent:
                agent.return_value.get_keys.return_value = [identity]
                info = case.see("SFTP metadata", "lab", resource="/status.yaml")
                assert info["data"]["bytes"] == len(content)
                row = case.plan(
                    "SFTP download", "lab", resource="/status.yaml", file="result.yaml"
                )
                assert not (case.p / "result.yaml").exists()
                case.apply(row)
                assert (case.p / "result.yaml").read_bytes() == content
            done.set()
            thread.join(8)
            assert not thread.is_alive()
            print(
                "Loopback SSH public-key login, SFTP metadata, approved transfer, source digest and destination bytes verified. In-memory server, substituted agent key. No external SSH server.",
                flush=True,
            )
    finally:
        done.set()
        case.doCleanups()


def aws():
    cfg = dict(region="us-east-1", profile="offline", account="123456789012")
    with patch(
        "botocore.credentials.SharedCredentialProvider.load",
        return_value=Credentials("fixture", "fixture"),
    ):
        create = infra_cloud.session(cfg)
    clients = {
        name: create(name) for name in ("ec2", "iam", "eks", "s3", "cloudwatch", "logs")
    }

    def invoke(action, svc, method, response, r="", o=""):
        b = infra_core.Bound(dict(settings=cfg), action, r, o)
        infra_cloud.bind(b)
        with Stubber(clients[svc]) as stub:
            stub.add_response(method, response)
            infra_cloud.operation(b, "inspect", clients.__getitem__)
            stub.assert_no_pending_responses()

    for action, (method, field, _) in infra_cloud.EC2.items():
        invoke(action, "ec2", method, {field: []})
        invoke(action, "ec2", method, {field: []}, "fixture")
    invoke("Buckets", "s3", "list_buckets", dict(Buckets=[]))
    invoke("Objects", "s3", "list_objects_v2", dict(Contents=[]), "example")
    invoke(
        "Object metadata", "s3", "head_object", dict(ContentLength=3), "example", "item"
    )
    for group in ("Users", "Roles", "Policies"):
        invoke(
            "IAM " + group.lower(),
            "iam",
            "list_" + group.lower(),
            {group: [], "IsTruncated": False},
        )
    invoke(
        "Role policies",
        "iam",
        "list_attached_role_policies",
        dict(AttachedPolicies=[]),
        "example",
    )
    invoke("EKS clusters", "eks", "list_clusters", dict(clusters=[]))
    invoke(
        "EKS cluster",
        "eks",
        "describe_cluster",
        dict(cluster=dict(name="example")),
        "example",
    )
    invoke("Log groups", "logs", "describe_log_groups", dict(logGroups=[]))
    invoke(
        "CloudWatch logs", "logs", "filter_log_events", dict(events=[]), "/app", "60"
    )
    invoke(
        "CPU metrics",
        "cloudwatch",
        "get_metric_statistics",
        dict(Datapoints=[dict(Timestamp=datetime.now(timezone.utc), Average=3.1)]),
        "i-12345678",
        "60",
    )
    print(
        "24 AWS SDK calls serialized against Botocore Stubber for EC2, S3, IAM, EKS, CloudWatch and Logs. Offline only.",
        flush=True,
    )


if __name__ == "__main__":
    aws()
    transfer()
