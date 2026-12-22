"""Strict SSH agent references and projection of Phase 6 capabilities."""

import socket
import stat
from contextlib import contextmanager

from . import dev_state as db
from . import lifecycle, machines, netprobe, store
from .infra_core import match, pick, require, sensitive

NAME = "SSH"
FIELDS = {
    NAME: {
        "host": "Server DNS name or IP",
        "port": "Port",
        "user": "Username",
        "host_pin": "Verified host SHA256 fingerprint",
        "identity": "SSH agent public SHA256 fingerprint",
    }
}
AUTH = {NAME: "Pinned host key and one explicitly selected key in the local SSH agent"}
READ = {
    NAME: {
        "Test SSH": "",
        "SFTP directory": "Remote absolute directory",
        "SFTP metadata": "Remote absolute file",
    }
}
WRITE = {NAME: {"SFTP download": "Remote absolute file||New project destination"}}
IMPACT = {
    "SFTP download": "Copies up to 512 KiB into a new project file. Check data classification before transfer."
}


def workers(c):
    pid = store.scope.get()
    result = []
    for row in c.execute(
        """SELECT * FROM rm_machines WHERE owner=? AND mode!='removed'
        AND (?='' OR id IN (SELECT machine FROM rm_grants WHERE project=?)) ORDER BY label""",
        (machines.owner(), pid, pid),
    ):
        info = machines.info(c, row, pid)
        result.append(
            pick(info, "id label fingerprint status seen mode usable caps expires")
        )
    allowed = {item["id"] for item in result}
    return dict(
        machines=result,
        remote_operations=[
            r for r in machines.operations(c, pid) if r["machine"] in allowed
        ],
    )


def config(kind, cfg):
    netprobe.hostname(cfg["host"])
    require(
        cfg["port"].isdigit() and 0 < int(cfg["port"]) < 65536,
        "Choose a valid TCP port.",
    )
    match(cfg["user"], r"[a-zA-Z0-9_][\w.@-]{0,100}")
    for label in ("host_pin", "identity"):
        match(cfg[label], r"SHA256:[a-zA-Z0-9+/]{43}")


def bind(b):
    b.caps.add("network.access")
    if b.resource:
        require(
            b.resource.startswith("/")
            and not b.resource.startswith("//")
            and ".." not in b.resource.split("/")
            and "\\" not in b.resource,
            "Use an absolute remote SFTP path without traversal.",
        )
    if b.file:
        p = db.path(b.file)
        require(not p.exists() and p.parent.is_dir(), "Choose a new project file.")
        b.caps.add("file.create")
        b.identity["destination"] = str(p)


@contextmanager
def connection(cfg):
    import paramiko

    transport = agent = None
    with socket.create_connection((cfg["host"], int(cfg["port"])), timeout=5) as sock:
        try:
            transport = paramiko.Transport(sock)
            transport.banner_timeout = 5
            transport.auth_timeout = 6
            transport.start_client(timeout=6)
            remote = transport.get_remote_server_key()
            require(
                remote.fingerprint == cfg["host_pin"],
                "HOST KEY CHANGED or unknown host. Authentication blocked. Verify independently and revoke the old profile.",
            )
            lifecycle.checkpoint()
            agent = paramiko.Agent()
            key = next(
                (key for key in agent.get_keys() if key.fingerprint == cfg["identity"]),
                None,
            )
            require(key, "The selected SSH agent key is unavailable.")
            transport.auth_publickey(cfg["user"], key)
            require(
                transport.is_authenticated(), "SSH public-key authentication failed."
            )
            yield transport
        finally:
            if agent:
                agent.close()
            if transport:
                transport.close()


def run(b, phase):
    import paramiko

    with connection(b.cfg) as transport:
        if b.action == "Test SSH":
            return dict(
                host=b.cfg["host"],
                verified=transport.get_remote_server_key().fingerprint,
                server=transport.remote_version,
                authenticated=True,
            )
        with transport.open_session(timeout=5) as channel:
            channel.settimeout(6)
            channel.invoke_subsystem("sftp")
            s = paramiko.SFTPClient(channel)
            if b.action == "SFTP directory":
                rows = []
                for item in s.listdir_iter(b.resource, read_aheads=1):
                    lifecycle.checkpoint()
                    rows.append(
                        dict(
                            name=item.filename,
                            bytes=item.st_size,
                            modified=item.st_mtime,
                        )
                    )
                    if len(rows) >= 200:
                        break
                return dict(entries=rows, limited=len(rows) == 200)
            meta = s.lstat(b.resource)
            require(stat.S_ISREG(meta.st_mode), "Select a regular remote file.")
            entry = dict(bytes=meta.st_size, modified=meta.st_mtime)
            if b.action == "SFTP metadata":
                return entry
            require(0 <= meta.st_size <= 524288, "File exceeds transfer limit.")
            with s.open(b.resource, "rb") as f:
                payload = f.read(524289)
            require(len(payload) == meta.st_size, "Source changed during transfer.")
            require(
                not sensitive(payload.decode("utf8", "replace")),
                "Transfer blocked. Remote file appears to contain credentials.",
            )
            entry["sha256"] = db.digest(payload)
            if phase == "apply":
                require(b.data["observed"] == entry, "Remote source changed.")
                lifecycle.checkpoint()
                with db.path(b.file).open("xb") as out:
                    out.write(payload)
                entry["destination"] = b.file
            return entry
