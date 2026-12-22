import json
import os
import sqlite3
import sys
import time
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path

scope = ContextVar("pascal_project", default="")


def data_dir():
    if os.environ.get("PASCAL_DATA_DIR"):
        return Path(os.environ["PASCAL_DATA_DIR"]).expanduser()
    if sys.platform == "win32":
        return Path(os.environ["LOCALAPPDATA"]) / "PASCAL"
    if sys.platform == "darwin":
        return Path.home() / "Library/Application Support/PASCAL"
    return (
        Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "pascal"
    )


@contextmanager
def db():
    folder = data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(folder / "workstation.sqlite3", timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys=ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize():
    with db() as c:
        # SQLite can skip its busy timeout during a journal-mode change.
        deadline = time.monotonic() + 10
        while True:
            try:
                c.execute("PRAGMA journal_mode=WAL").fetchone()
                break
            except sqlite3.OperationalError as exc:
                if (
                    exc.sqlite_errorcode != sqlite3.SQLITE_BUSY
                    or time.monotonic() >= deadline
                ):
                    raise
                time.sleep(0.05)
        c.execute("BEGIN IMMEDIATE")
        version = c.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
            raise RuntimeError(f"Unsupported PASCAL database schema: {version}")
        upgrade = not c.execute(
            "SELECT 1 FROM sqlite_master WHERE name='op_schema'"
        ).fetchone()
        if version and upgrade:
            from . import snapshots

            snapshots.make("migration")
        if version == 0:
            _create_core(c)
        if version < 2:
            _add_approvals(c)
        if version < 3:
            _add_lifecycle(c)
        if version < 4:
            _add_projects(c)
        if version < 5:
            _add_agents(c)
        if version < 6:
            from .knowledge_schema import migrate

            migrate(c)
        if version < 7:
            from . import remote_schema

            remote_schema.migrate(c)
        if version < 8:
            c.execute("""CREATE TABLE network_reports(
                run TEXT PRIMARY KEY,owner TEXT NOT NULL,project TEXT NOT NULL,
                stamp REAL NOT NULL,operation TEXT NOT NULL,sealed TEXT NOT NULL)""")
            c.execute(
                "CREATE INDEX network_scope ON network_reports(owner,project,stamp)"
            )
            c.execute("PRAGMA user_version=8")
        if version < 9:
            c.execute("""CREATE TABLE security_assessments(
                run TEXT PRIMARY KEY, owner TEXT NOT NULL, project TEXT NOT NULL,
                machine TEXT NOT NULL,stamp REAL NOT NULL,operation TEXT NOT NULL,sealed TEXT NOT NULL)""")
            c.execute("""CREATE TABLE security_findings(
                id TEXT PRIMARY KEY, assessment TEXT NOT NULL REFERENCES security_assessments(run) ON DELETE CASCADE,
                status TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 0)""")
            c.execute("CREATE INDEX security_parent ON security_findings(assessment)")
            c.execute("""CREATE TABLE security_changes(
                run TEXT PRIMARY KEY,finding TEXT NOT NULL REFERENCES security_findings(id) ON DELETE CASCADE,
                stamp REAL NOT NULL,actor TEXT NOT NULL,approval TEXT NOT NULL,previous TEXT NOT NULL,status TEXT NOT NULL)""")
            c.execute(
                "CREATE INDEX security_changes_by_id ON security_changes(finding,stamp)"
            )
            c.execute(
                "CREATE INDEX security_scope ON security_assessments(owner,project,machine,stamp)"
            )
            c.execute("PRAGMA user_version=9")
        if version < 10:
            c.execute("""CREATE TABLE dev_profiles(
               owner TEXT NOT NULL, project TEXT NOT NULL, machine TEXT NOT NULL,
               kind TEXT NOT NULL, name TEXT NOT NULL, revision INTEGER NOT NULL, sealed TEXT NOT NULL,
               PRIMARY KEY(owner,project,machine,kind,name))""")
            c.execute("""CREATE TABLE dev_reports(
               run TEXT PRIMARY KEY, owner TEXT NOT NULL, project TEXT NOT NULL, machine TEXT NOT NULL,
               stamp REAL NOT NULL, operation TEXT NOT NULL, sealed TEXT NOT NULL)""")
            c.execute(
                "CREATE INDEX dev_history ON dev_reports(owner,project,machine,stamp)"
            )
            c.execute("PRAGMA user_version=10")
        if version < 11:
            c.execute("""CREATE TABLE infra_profiles(
              owner TEXT NOT NULL, project TEXT NOT NULL, machine TEXT NOT NULL,
              name TEXT NOT NULL, revision TEXT NOT NULL, sealed TEXT NOT NULL,
              PRIMARY KEY(owner,project,machine,name))""")
            c.execute("""CREATE TABLE infra_reports(
              run TEXT PRIMARY KEY, owner TEXT NOT NULL, project TEXT NOT NULL, machine TEXT NOT NULL,
              stamp REAL NOT NULL, kind TEXT NOT NULL, sealed TEXT NOT NULL, consumed TEXT)""")
            c.execute(
                "CREATE INDEX infra_history ON infra_reports(owner,project,machine,stamp)"
            )
            c.execute("PRAGMA user_version=11")
        if version < 12:
            c.execute("""CREATE TABLE studio_versions(
                owner TEXT, project TEXT, machine TEXT, flow TEXT, version INTEGER, stamp REAL, content TEXT NOT NULL,
                PRIMARY KEY(owner,project,machine,flow,version))""")
            c.execute("""CREATE TABLE studio_receipts(
                owner TEXT, project TEXT, machine TEXT, nonce TEXT, flow TEXT, version INTEGER,
                stamp REAL, mode TEXT, reference TEXT, receipt TEXT,
                PRIMARY KEY(owner,project,machine,nonce))""")
            c.execute("""CREATE TABLE studio_triggers(
                owner TEXT, project TEXT, machine TEXT, id TEXT PRIMARY KEY, flow TEXT, version INTEGER,
                seconds INTEGER, due REAL, watch TEXT, cursor TEXT, status TEXT)""")
            c.execute("PRAGMA user_version=12")
        # Independent extension schema, within this same rollback boundary.
        _extend(c)
        _operations(c)
    from . import lifecycle

    lifecycle.recover()


def _operations(c):
    c.execute("CREATE TABLE IF NOT EXISTS op_schema(version INTEGER PRIMARY KEY)")
    versions = [r[0] for r in c.execute("SELECT version FROM op_schema")]
    if versions:
        if versions != [1]:
            raise RuntimeError("Unsupported workstation extension version.")
        return
    statements = """
    CREATE TABLE op_config(owner TEXT,project TEXT,machine TEXT,revision INTEGER,stamp REAL,data TEXT, PRIMARY KEY(owner,project,machine,revision));
    CREATE TABLE op_samples(owner TEXT,project TEXT,machine TEXT,stamp REAL,data TEXT,PRIMARY KEY(owner,project,machine,stamp));
    CREATE TABLE op_incidents(id TEXT PRIMARY KEY,owner TEXT,project TEXT,machine TEXT,signature TEXT,status TEXT,stamp REAL,data TEXT);
    CREATE INDEX op_scope ON op_incidents(owner,project,machine,signature,stamp);
    CREATE TABLE op_links(run TEXT PRIMARY KEY,owner TEXT,project TEXT,machine TEXT,stamp REAL,data TEXT);
    CREATE INDEX op_evidence ON op_links(owner,project,machine,stamp);
    CREATE TABLE ai_versions(owner TEXT,project TEXT,machine TEXT,name TEXT,version INTEGER,stamp REAL,sealed TEXT,PRIMARY KEY(owner,project,machine,name,version));
    CREATE TABLE ai_trials(run TEXT PRIMARY KEY,owner TEXT,project TEXT,machine TEXT,stamp REAL,sealed TEXT);
    CREATE INDEX ai_history ON ai_trials(owner,project,machine,stamp);
    CREATE INDEX IF NOT EXISTS run_observation ON runs(account,created);
    INSERT INTO op_schema VALUES(1);
    """
    for sql in statements.split(";"):
        if sql.strip():
            c.execute(sql)


def _extend(c):
    c.execute(
        "CREATE TABLE IF NOT EXISTS extension_schema(version INTEGER PRIMARY KEY)"
    )
    rows = c.execute("SELECT version FROM extension_schema").fetchall()
    if not rows:
        c.execute("""CREATE TABLE extension_state(
          owner TEXT,project TEXT,machine TEXT,revision INTEGER NOT NULL,state TEXT NOT NULL,
          PRIMARY KEY(owner,project,machine))""")
        c.execute("""CREATE TABLE extension_events(
          seq INTEGER PRIMARY KEY, owner TEXT,project TEXT,machine TEXT,plugin TEXT,
          version TEXT,stamp REAL,event TEXT,run TEXT,message TEXT)""")
        c.execute(
            "CREATE INDEX extension_scope ON extension_events(owner,project,machine,seq)"
        )
        c.execute(
            "CREATE TABLE extension_agents(agent TEXT PRIMARY KEY,owner TEXT,project TEXT,machine TEXT,plugin TEXT)"
        )
        c.execute("INSERT INTO extension_schema VALUES(1)")
    elif len(rows) != 1 or rows[0][0] != 1:
        raise RuntimeError("Unsupported extension schema.")


def _add_agents(c):
    # Do not use executescript here. It would commit the migration prematurely.
    statements = """
    CREATE TABLE agents(
      id TEXT PRIMARY KEY, owner TEXT NOT NULL, home TEXT NOT NULL, builtin TEXT NOT NULL,
      version INTEGER NOT NULL, retired INTEGER NOT NULL DEFAULT 0, created REAL NOT NULL, updated REAL NOT NULL);
    CREATE UNIQUE INDEX builtin_owner ON agents(owner,builtin) WHERE builtin!='';
    CREATE TABLE agent_versions(
      agent_id TEXT REFERENCES agents(id), version INTEGER, config TEXT NOT NULL, created REAL NOT NULL,
      PRIMARY KEY(agent_id,version));
    CREATE TABLE agent_grants(
      agent_id TEXT REFERENCES agents(id), project_id TEXT, tool TEXT, PRIMARY KEY(agent_id,project_id,tool));
    CREATE TABLE objectives(
      id TEXT PRIMARY KEY, owner TEXT NOT NULL, project_id TEXT NOT NULL, title TEXT NOT NULL,
      mode TEXT NOT NULL, state TEXT NOT NULL, session TEXT, pid INTEGER, birth REAL,
      created REAL NOT NULL, finished REAL, result TEXT);
    CREATE INDEX objective_scope ON objectives(owner,project_id,created);
    CREATE TABLE agent_tasks(
      id TEXT PRIMARY KEY, objective TEXT NOT NULL REFERENCES objectives(id), position INTEGER,
      parent TEXT REFERENCES agent_tasks(id), agent_id TEXT NOT NULL, version INTEGER NOT NULL,
      tool TEXT NOT NULL, payload TEXT NOT NULL, priority INTEGER, state TEXT NOT NULL,
      attempt INTEGER NOT NULL DEFAULT 0, initiated INTEGER NOT NULL DEFAULT 0,
      created REAL NOT NULL, finished REAL, error TEXT, result TEXT,
      FOREIGN KEY(agent_id,version) REFERENCES agent_versions(agent_id,version),
      UNIQUE(objective,position));
    CREATE TABLE agent_edges(
      task TEXT REFERENCES agent_tasks(id), prerequisite TEXT REFERENCES agent_tasks(id),
      PRIMARY KEY(task,prerequisite), CHECK(task!=prerequisite));
    CREATE TABLE delegations(
      task TEXT REFERENCES agent_tasks(id), attempt INTEGER, agent_id TEXT, version INTEGER,
      state TEXT NOT NULL, started REAL, finished REAL, result TEXT, error TEXT,
      PRIMARY KEY(task,attempt), FOREIGN KEY(agent_id,version) REFERENCES agent_versions(agent_id,version));
    CREATE INDEX delegated_agent ON delegations(agent_id,started);
    CREATE TABLE agent_runs(
      run_id TEXT PRIMARY KEY REFERENCES runs(run_id), task TEXT, attempt INTEGER,
      FOREIGN KEY(task,attempt) REFERENCES delegations(task,attempt));
    CREATE INDEX delegated_runs ON agent_runs(task,attempt);
    CREATE TABLE agent_events(
      seq INTEGER PRIMARY KEY, time REAL NOT NULL, owner TEXT NOT NULL, project_id TEXT NOT NULL,
      agent_id TEXT REFERENCES agents(id), objective TEXT REFERENCES objectives(id),
      task TEXT REFERENCES agent_tasks(id), kind TEXT NOT NULL, detail TEXT NOT NULL);
    CREATE INDEX objective_events ON agent_events(objective,seq);
    CREATE INDEX identity_events ON agent_events(agent_id,seq);
    """
    for sql in statements.split(";"):
        if sql.strip():
            c.execute(sql)
    c.execute("PRAGMA user_version=5")


def _add_projects(c):
    c.execute("""CREATE TABLE projects(
        id TEXT PRIMARY KEY NOT NULL, owner TEXT NOT NULL, name TEXT NOT NULL,
        root TEXT NOT NULL, device TEXT NOT NULL, inode TEXT NOT NULL,
        profile TEXT NOT NULL, revision INTEGER NOT NULL, archived INTEGER NOT NULL,
        created REAL NOT NULL, updated REAL NOT NULL, opened REAL)""")
    c.execute("CREATE INDEX projects_recent ON projects(owner,archived,opened DESC)")
    c.execute("""CREATE TABLE project_activity(
        id INTEGER PRIMARY KEY, project_id TEXT NOT NULL, time REAL NOT NULL,
        actor TEXT NOT NULL, event TEXT NOT NULL)""")
    c.execute("CREATE INDEX project_events ON project_activity(project_id,id)")
    for table in ("activity", "runs", "approvals"):
        c.execute(f"ALTER TABLE {table} ADD COLUMN project_id TEXT NOT NULL DEFAULT ''")
        c.execute(f"CREATE INDEX {table}_scope ON {table}(project_id)")
    c.execute("ALTER TABLE docs RENAME TO previous_docs")
    c.execute("""CREATE TABLE docs(kind TEXT,name TEXT,value TEXT NOT NULL,
        project_id TEXT NOT NULL DEFAULT '',PRIMARY KEY(project_id,kind,name))""")
    c.execute(
        "INSERT INTO docs(kind,name,value) SELECT kind,name,value FROM previous_docs"
    )
    c.execute("DROP TABLE previous_docs")
    c.execute("ALTER TABLE schedules RENAME TO previous_schedules")
    c.execute("""CREATE TABLE schedules(name TEXT, recipe TEXT, seconds INTEGER, due REAL,
        enabled INTEGER, input TEXT DEFAULT '',project_id TEXT NOT NULL DEFAULT '',
        PRIMARY KEY(project_id,name))""")
    c.execute("""INSERT INTO schedules(name,recipe,seconds,due,enabled,input)
        SELECT name,recipe,seconds,due,enabled,input FROM previous_schedules""")
    c.execute("DROP TABLE previous_schedules")
    c.execute("PRAGMA user_version=4")


def _add_lifecycle(c):
    c.execute("""CREATE TABLE runs(
        run_id TEXT PRIMARY KEY NOT NULL, parent_run_id TEXT, root_id TEXT NOT NULL,
        step INTEGER, depends_on TEXT, account TEXT NOT NULL, caller_id TEXT NOT NULL,
        caller_type TEXT NOT NULL, tool_id TEXT NOT NULL, tool_version TEXT NOT NULL,
        arguments TEXT NOT NULL, created REAL NOT NULL, started REAL, finished REAL,
        state TEXT NOT NULL, progress INTEGER, total INTEGER, unit TEXT,
        error TEXT, result TEXT, approval_id TEXT, execution_id TEXT,
        attempt INTEGER NOT NULL, retry_of TEXT UNIQUE, retry_digest TEXT,
        retry_limit INTEGER NOT NULL, timeout REAL NOT NULL, effect TEXT,
        reason TEXT, recovery TEXT, resolved_by TEXT, cpu_ms REAL,
        owner_pid INTEGER NOT NULL, owner_birth REAL NOT NULL, owner_session TEXT,
        seq INTEGER NOT NULL DEFAULT 0)""")
    c.execute("CREATE INDEX run_queue ON runs(state,created)")
    c.execute("CREATE INDEX run_tree ON runs(root_id,created)")
    c.execute("CREATE INDEX run_children ON runs(parent_run_id)")
    c.execute("CREATE INDEX run_effect ON runs(effect) WHERE effect IS NOT NULL")
    c.execute("""CREATE TABLE run_events(
        cursor INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL,
        seq INTEGER NOT NULL, time REAL NOT NULL, kind TEXT NOT NULL,
        state TEXT NOT NULL, progress INTEGER, total INTEGER, unit TEXT, detail TEXT,
        UNIQUE(run_id,seq))""")
    c.execute("""CREATE TABLE run_keys(
        digest TEXT PRIMARY KEY NOT NULL, run_id TEXT NOT NULL)""")
    c.execute("PRAGMA user_version=3")


def _create_core(c):
    schema = """
            CREATE TABLE IF NOT EXISTS docs(kind TEXT, name TEXT, value TEXT NOT NULL, PRIMARY KEY(kind,name));
            CREATE TABLE IF NOT EXISTS activity(id INTEGER PRIMARY KEY, time REAL, tool TEXT, source TEXT, ok INTEGER, ms INTEGER, detail TEXT);
            CREATE TABLE IF NOT EXISTS schedules(name TEXT PRIMARY KEY, recipe TEXT, seconds INTEGER, due REAL, enabled INTEGER, input TEXT DEFAULT '');
        """
    for statement in schema.strip().split(";"):
        if statement.strip():
            c.execute(statement)
    if "input" not in {r["name"] for r in c.execute("PRAGMA table_info(schedules)")}:
        c.execute("ALTER TABLE schedules ADD COLUMN input TEXT DEFAULT ''")
    for column in ("run_id", "parent_run_id", "error_code"):
        c.execute(f"ALTER TABLE activity ADD COLUMN {column} TEXT")
    c.execute("PRAGMA user_version=1")


def _add_approvals(c):
    # All migration statements share initialize's immediate transaction.
    c.execute("ALTER TABLE activity ADD COLUMN approval_id TEXT")
    c.execute("""CREATE TABLE authorization_state(
        singleton INTEGER PRIMARY KEY CHECK(singleton=1),
        revision INTEGER NOT NULL CHECK(revision > 0))""")
    c.execute("INSERT INTO authorization_state VALUES(1,1)")
    c.execute("""CREATE TABLE approvals(
        approval_id TEXT PRIMARY KEY NOT NULL,
        run_id TEXT UNIQUE NOT NULL,
        parent_run_id TEXT,
        execution_run_id TEXT UNIQUE,
        tool_id TEXT NOT NULL, tool_version TEXT NOT NULL,
        caller_id TEXT NOT NULL, caller_type TEXT NOT NULL,
        fingerprint TEXT NOT NULL, target TEXT NOT NULL, capabilities TEXT NOT NULL,
        policy_version TEXT NOT NULL,
        created_at REAL NOT NULL, expires_at REAL NOT NULL CHECK(expires_at > created_at),
        status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected','cancelled','expired','consumed')),
        decided_by TEXT, decided_at REAL, approved_by TEXT, consumed_at REAL,
        outcome TEXT, finished_at REAL, preview TEXT, signature TEXT NOT NULL
    )""")
    c.execute(
        "CREATE INDEX approvals_status_time ON approvals(status, created_at DESC)"
    )
    # An independent uniqueness constraint also rejects a restored older copy of
    # an approved row while its original consumption receipt is still present.
    c.execute("""CREATE TABLE approval_receipts(
        approval_id TEXT PRIMARY KEY NOT NULL, run_id TEXT UNIQUE NOT NULL,
        consumed_at REAL NOT NULL)""")
    c.execute("PRAGMA user_version=2")


def profile(c):
    row = c.execute(
        "SELECT value FROM docs WHERE kind='settings' AND name='profile' AND project_id=''"
    ).fetchone()
    return json.loads(row[0]) if row else {}


def update_profile(values, *, replace=False):
    with db() as c:
        c.execute("BEGIN IMMEDIATE")
        before = profile(c)
        after = values if replace else {**before, **values}
        policy_fields = ("network", "modifications")
        if any(type(after.get(k, True)) is not bool for k in policy_fields):
            raise ValueError("Permission settings must be true or false.")
        if any(before.get(k, True) != after.get(k, True) for k in policy_fields):
            c.execute(
                "UPDATE authorization_state SET revision=revision+1 WHERE singleton=1"
            )
        encoded = json.dumps(after, allow_nan=False)
        if len(encoded) > 1000000:
            raise ValueError("Settings must be smaller than 1 MB.")
        c.execute(
            "INSERT OR REPLACE INTO docs(kind,name,value) VALUES('settings','profile',?)",
            (encoded,),
        )
        return after


def save(kind, name, value):
    if (kind, name) == ("settings", "profile"):
        update_profile(value, replace=True)
        return
    if not isinstance(name, str) or not name.strip() or len(name) > 100:
        raise ValueError("Give this item a name of 1–100 characters.")
    encoded = json.dumps(value, allow_nan=False)
    if len(encoded) > 1000000:
        raise ValueError("Saved items must be smaller than 1 MB.")
    with db() as c:
        check_scope(c)
        c.execute(
            "INSERT OR REPLACE INTO docs VALUES(?,?,?,?)",
            (kind, name, encoded, scope.get()),
        )


def check_scope(c):
    if scope.get():
        from . import projects

        projects.get(scope.get(), c=c)


def items(kind):
    with db() as c:
        check_scope(c)
        return {
            r["name"]: json.loads(r["value"])
            for r in c.execute(
                "SELECT name,value FROM docs WHERE kind=? AND project_id=? ORDER BY name COLLATE NOCASE",
                (kind, scope.get()),
            )
        }


def remove(kind, name):
    if (kind, name) == ("settings", "profile"):
        update_profile({}, replace=True)
        return
    with db() as c:
        check_scope(c)
        c.execute(
            "DELETE FROM docs WHERE kind=? AND name=? AND project_id=?",
            (kind, name, scope.get()),
        )
        if kind == "workflow":
            c.execute(
                "DELETE FROM schedules WHERE recipe=? AND project_id=?",
                (name, scope.get()),
            )


def prefs():
    with db() as c:
        return profile(c)


def record(
    tool,
    source,
    ok,
    ms,
    detail="",
    *,
    run_id=None,
    parent_run_id=None,
    error_code=None,
    approval_id=None,
):
    if tool == "history.clear" and ok:
        # The approval ledger retains the decision and result separately.
        return
    if prefs().get("history", True):
        with db() as c:
            c.execute(
                """INSERT INTO activity(time,tool,source,ok,ms,detail,run_id,parent_run_id,error_code,approval_id,project_id)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    time.time(),
                    tool,
                    source,
                    int(ok),
                    int(ms),
                    detail,
                    run_id,
                    parent_run_id,
                    error_code,
                    approval_id,
                    scope.get(),
                ),
            )
            c.execute(
                """DELETE FROM activity WHERE id IN (SELECT id FROM activity WHERE project_id=?
                   ORDER BY id DESC LIMIT -1 OFFSET 2000)""",
                (scope.get(),),
            )


def history(limit=200):
    with db() as c:
        return [
            dict(r)
            for r in c.execute(
                "SELECT * FROM activity WHERE project_id=? ORDER BY id DESC LIMIT ?",
                (scope.get(), limit),
            )
        ]
