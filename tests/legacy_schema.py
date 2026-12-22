"""Reconstruct pre-knowledge migration fixtures in disposable test databases."""


def drop_studio(c):
    for table in ("studio_receipts", "studio_versions", "studio_triggers"):
        c.execute("DROP TABLE " + table)


def drop_infrastructure(c):
    drop_studio(c)
    c.execute("DROP TABLE infra_reports")
    c.execute("DROP TABLE infra_profiles")


def drop_development(c):
    drop_infrastructure(c)
    c.execute("DROP TABLE dev_reports")
    c.execute("DROP TABLE dev_profiles")


def drop_security(c):
    drop_development(c)
    for table in ("security_changes", "security_findings", "security_assessments"):
        c.execute("DROP TABLE " + table)


def drop_remote(c):
    drop_security(c)
    c.execute("DROP TABLE network_reports")
    for table in (
        "rm_receipts",
        "rm_worker",
        "rm_dispatch",
        "rm_audit",
        "rm_revoked",
        "rm_grants",
        "rm_invites",
        "rm_machines",
        "rm_groups",
        "rm_controller",
    ):
        c.execute("DROP TABLE " + table)


def drop_knowledge(c):
    drop_remote(c)
    for table in (
        "kb_vectors",
        "kb_profiles",
        "kb_chunks",
        "kb_fts",
        "kb_memory_versions",
        "kb_memory",
        "kb_errors",
        "kb_sync",
        "kb_documents",
        "kb_source_versions",
        "kb_sources",
        "kb_access",
        "kb_collections",
        "kb_history",
    ):
        c.execute("DROP TABLE " + table)
