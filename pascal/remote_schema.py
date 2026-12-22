"""Machine and transport state. SQLite still owns the shared run timeline."""


def migrate(c):
    statements = """
    CREATE TABLE rm_controller(owner TEXT PRIMARY KEY,identity TEXT UNIQUE,host TEXT,port INTEGER,ca TEXT,leaf TEXT,expires REAL,server_key TEXT);
    CREATE TABLE rm_groups(id TEXT PRIMARY KEY,owner TEXT,name TEXT,ceiling TEXT,revision INTEGER,UNIQUE(owner,name));
    CREATE TABLE rm_machines(id TEXT PRIMARY KEY,owner TEXT,install TEXT,name TEXT,label TEXT,role TEXT,group_id TEXT REFERENCES rm_groups(id),
        cert TEXT UNIQUE,public TEXT UNIQUE,expires REAL,enrolled REAL,seen REAL,peer TEXT,mode TEXT,revision INTEGER,seq INTEGER,heartbeat INTEGER,
        caps TEXT,refresh INTEGER DEFAULT 1, UNIQUE(owner,install));
    CREATE TABLE rm_invites(id TEXT PRIMARY KEY,owner TEXT,token TEXT UNIQUE,expires REAL,state TEXT,rotate TEXT,install TEXT,name TEXT,csr TEXT,
        public TEXT,mid TEXT,certificate TEXT,created REAL);
    CREATE TABLE rm_grants(machine TEXT REFERENCES rm_machines(id),project TEXT,principal TEXT,operation TEXT,
        PRIMARY KEY(machine,project,principal,operation));
    CREATE TABLE rm_revoked(cert TEXT PRIMARY KEY,machine TEXT,stamp REAL,reason TEXT);
    CREATE TABLE rm_audit(num INTEGER PRIMARY KEY,owner TEXT,stamp REAL,machine TEXT,project TEXT,kind TEXT,run TEXT);
    CREATE INDEX rm_audit_machine ON rm_audit(machine,project,num);
    CREATE TABLE rm_dispatch(run TEXT PRIMARY KEY,machine TEXT REFERENCES rm_machines(id),cert TEXT,owner TEXT,project TEXT,principal TEXT,
        task TEXT,operation TEXT,approval TEXT UNIQUE,authority TEXT,request TEXT,deadline REAL,created REAL,phase TEXT,
        issued REAL,worker_run TEXT,cancel INTEGER DEFAULT 0,result TEXT,updated REAL);
    CREATE INDEX rm_delivery ON rm_dispatch(machine,phase,created);
    CREATE TABLE rm_worker(k TEXT PRIMARY KEY,v TEXT);
    CREATE TABLE rm_receipts(run TEXT PRIMARY KEY,machine TEXT,local_run TEXT UNIQUE,phase TEXT,output TEXT,ack INTEGER DEFAULT 0,stamp REAL,approval TEXT UNIQUE);
    CREATE INDEX rm_receipt_ack ON rm_receipts(ack,stamp)
    """
    for sql in statements.split(";"):
        if sql.strip():
            c.execute(sql)
    c.execute("PRAGMA user_version=7")
