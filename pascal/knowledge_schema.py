"""Transactional schema for the local knowledge index and memory."""


def migrate(c):
    statements = """
    CREATE TABLE kb_collections(
      id TEXT PRIMARY KEY,owner TEXT NOT NULL,pid TEXT NOT NULL,kind TEXT NOT NULL,name TEXT NOT NULL,
      description TEXT NOT NULL,priority INTEGER NOT NULL,revision INTEGER NOT NULL,created REAL NOT NULL,updated REAL NOT NULL,
      UNIQUE(owner,pid,name));
    CREATE TABLE kb_access(
      collection TEXT REFERENCES kb_collections(id) ON DELETE CASCADE,kind TEXT,subject TEXT,
      PRIMARY KEY(collection,kind,subject));
    CREATE TABLE kb_sources(
      id TEXT PRIMARY KEY,collection TEXT NOT NULL REFERENCES kb_collections(id) ON DELETE CASCADE,
      kind TEXT NOT NULL,name TEXT NOT NULL,location TEXT NOT NULL,options TEXT NOT NULL,
      version INTEGER NOT NULL DEFAULT 0, revision INTEGER NOT NULL DEFAULT 1, status TEXT NOT NULL,
      error TEXT,created REAL NOT NULL,indexed REAL,synced REAL,interval INTEGER NOT NULL, due REAL,paused INTEGER NOT NULL DEFAULT 0,
      run TEXT, UNIQUE(collection,location));
    CREATE INDEX kb_due ON kb_sources(paused,due);
    CREATE TABLE kb_source_versions(
      source TEXT REFERENCES kb_sources(id) ON DELETE CASCADE,version INTEGER,stamp REAL,
      manifest TEXT,options TEXT,PRIMARY KEY(source,version));
    CREATE TABLE kb_documents(
      id TEXT PRIMARY KEY,source TEXT NOT NULL REFERENCES kb_sources(id) ON DELETE CASCADE,
      path TEXT NOT NULL,mime TEXT NOT NULL,digest TEXT NOT NULL,modified INTEGER,size INTEGER,version INTEGER NOT NULL,
      UNIQUE(source,path));
    CREATE TABLE kb_sync(
      run TEXT PRIMARY KEY,source TEXT NOT NULL REFERENCES kb_sources(id) ON DELETE CASCADE,
      started REAL NOT NULL,finished REAL,status TEXT NOT NULL,changed INTEGER,retained INTEGER,removed INTEGER);
    CREATE INDEX kb_jobs ON kb_sync(source,started);
    CREATE TABLE kb_errors(
      id INTEGER PRIMARY KEY,run TEXT REFERENCES kb_sync(run) ON DELETE CASCADE,path TEXT,reason TEXT,status TEXT);
    CREATE TABLE kb_memory(
      id TEXT PRIMARY KEY,owner TEXT NOT NULL,pid TEXT NOT NULL,scope TEXT NOT NULL,agent TEXT NOT NULL,category TEXT NOT NULL,
      subject TEXT NOT NULL,content TEXT NOT NULL,digest TEXT NOT NULL,provenance TEXT NOT NULL,reason TEXT NOT NULL,
      reliability TEXT NOT NULL,importance INTEGER NOT NULL,created REAL NOT NULL,updated REAL NOT NULL,
      expires REAL,status TEXT NOT NULL,version INTEGER NOT NULL,access TEXT NOT NULL,
      UNIQUE(owner,pid,agent,digest));
    CREATE INDEX kb_mem_scope ON kb_memory(owner,pid,agent,status);
    CREATE TABLE kb_memory_versions(
      memory TEXT REFERENCES kb_memory(id) ON DELETE CASCADE,version INTEGER,snapshot TEXT NOT NULL,stamp REAL,
      PRIMARY KEY(memory,version));
    CREATE TABLE kb_chunks(
      number INTEGER PRIMARY KEY,id TEXT NOT NULL UNIQUE,document TEXT REFERENCES kb_documents(id) ON DELETE CASCADE,
      memory TEXT REFERENCES kb_memory(id) ON DELETE CASCADE,section TEXT,page INTEGER,offset INTEGER,content TEXT NOT NULL,
      created REAL NOT NULL,CHECK((document IS NULL)!=(memory IS NULL)));
    CREATE INDEX kb_doc_chunks ON kb_chunks(document);
    CREATE INDEX kb_memory_chunks ON kb_chunks(memory);
    CREATE VIRTUAL TABLE kb_fts USING fts5(content,section,tokenize='unicode61 remove_diacritics 2');
    CREATE TABLE kb_profiles(
      id TEXT PRIMARY KEY,owner TEXT NOT NULL,pid TEXT NOT NULL,kind TEXT NOT NULL,endpoint TEXT NOT NULL,model TEXT NOT NULL,
      version TEXT NOT NULL,credential TEXT NOT NULL,dimension INTEGER,selected INTEGER NOT NULL,active INTEGER NOT NULL);
    CREATE INDEX kb_profile_scope ON kb_profiles(owner,pid);
    CREATE TABLE kb_vectors(
      profile TEXT REFERENCES kb_profiles(id) ON DELETE CASCADE,chunk TEXT REFERENCES kb_chunks(id) ON DELETE CASCADE,
      vector BLOB NOT NULL,stamp REAL NOT NULL,PRIMARY KEY(profile,chunk));
    CREATE TABLE kb_history(
      id INTEGER PRIMARY KEY,owner TEXT NOT NULL,pid TEXT NOT NULL,agent TEXT,task TEXT,run TEXT,
      stamp REAL NOT NULL,mode TEXT NOT NULL,refs TEXT NOT NULL);
    CREATE INDEX kb_audit_scope ON kb_history(owner,pid,stamp)
    """
    for sql in statements.split(";"):
        if sql.strip():
            c.execute(sql)
    c.execute("""CREATE TRIGGER kb_insert AFTER INSERT ON kb_chunks BEGIN
      INSERT INTO kb_fts(rowid,content,section) VALUES(new.rowid,new.content,new.section); END""")
    c.execute("""CREATE TRIGGER kb_delete AFTER DELETE ON kb_chunks BEGIN
      DELETE FROM kb_fts WHERE rowid=old.rowid; END""")
    c.execute("PRAGMA user_version=6")
