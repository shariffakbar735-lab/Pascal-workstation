# E Dependency Inventory

[Handbook](../README.md) · [Previous](../appendices/D-ENVIRONMENT-CONFIGURATION.md) · [Next](../appendices/F-HISTORICAL-TEST-RESULTS.md)

[SOURCE VERIFIED] Project constraints below are distinct from the observed local Python environment. That environment is not a frozen executable manifest. A range can resolve differently on a later install. Inspect license notices and regenerate SBOM evidence for any release.


| Declared runtime constraint | Role | Observed version | Direct Python imports |
|---|---|---|---|
| `boto3>=1.40,<2` | AWS SDK | 1.45.5 | [infra_cloud.py](../../../pascal/infra_cloud.py) |
| `paramiko>=4,<5` | SSH and SFTP | 4.0.0 | [infra_access.py](../../../pascal/infra_access.py), [infrastructure_protocol_smoke.py](../../../tests/infrastructure_protocol_smoke.py), [test_infrastructure.py](../../../tests/test_infrastructure.py) |
| `pg8000>=1.31.8,<2` | PostgreSQL client | 1.31.8 | [dev_services.py](../../../pascal/dev_services.py) |
| `PyMySQL>=1.2.4,<2` | MySQL client | 1.2.4 | [dev_services.py](../../../pascal/dev_services.py) |
| `PyYAML>=6.0.5,<7` | YAML configuration | 6.0.5 | [dev_files.py](../../../pascal/dev_files.py), [dev_services.py](../../../pascal/dev_services.py), [infra_local.py](../../../pascal/infra_local.py), [test_infrastructure.py](../../../tests/test_infrastructure.py) |
| `psutil>=6,<8` | system measurements | 7.2.2 | [verify.py](../../../packaging/windows/verify.py), [ai_lab.py](../../../pascal/ai_lab.py), [dev_process.py](../../../pascal/dev_process.py), [host.py](../../../pascal/host.py), [infra_local.py](../../../pascal/infra_local.py), [lifecycle.py](../../../pascal/lifecycle.py), [netobserve.py](../../../pascal/netobserve.py), [operations.py](../../../pascal/operations.py), [orchestration.py](../../../pascal/orchestration.py), [remote.py](../../../pascal/remote.py), [worker.py](../../../pascal/worker.py), [test_lifecycle.py](../../../tests/test_lifecycle.py) |
| `dnspython>=2.6,<3` | DNS records | 2.9.2 | [netprobe.py](../../../pascal/netprobe.py), [toolkit.py](../../../pascal/toolkit.py), [test_laboratory.py](../../../tests/test_laboratory.py) |
| `regex>=2024.5` | bounded regular expressions | 2026.12.2 | [toolkit.py](../../../pascal/toolkit.py) |
| `keyring>=25,<27` | OS secret storage | 25.7.0 | [agent_runtime.py](../../../pascal/agent_runtime.py), [assistant.py](../../../pascal/assistant.py), [dev_services.py](../../../pascal/dev_services.py), [embeddings.py](../../../pascal/embeddings.py), [projects.py](../../../pascal/projects.py), [providers.py](../../../pascal/providers.py), [knowledge_smoke.py](../../../tests/knowledge_smoke.py), [vault_smoke.py](../../../tests/vault_smoke.py) |
| `cryptography>=43` | signatures and authenticated encryption | 51.0.1 | [agents.py](../../../pascal/agents.py), [netprobe.py](../../../pascal/netprobe.py), [permissions.py](../../../pascal/permissions.py), [security_crypto.py](../../../pascal/security_crypto.py), [snapshots.py](../../../pascal/snapshots.py), [transport.py](../../../pascal/transport.py), [trust.py](../../../pascal/trust.py), [__init__.py](../../../pascal_sdk/__init__.py), [__main__.py](../../../pascal_sdk/__main__.py), [test_extensions.py](../../../tests/test_extensions.py), [test_laboratory.py](../../../tests/test_laboratory.py), [test_remote.py](../../../tests/test_remote.py), [test_security.py](../../../tests/test_security.py) |
| `pypdf>=7.4,<8` | PDF reading | 7.4.0 | [documents.py](../../../pascal/documents.py), [security_review_distribution_smoke.py](../../../tests/security_review_distribution_smoke.py), [security_review_smoke.py](../../../tests/security_review_smoke.py), [test_knowledge.py](../../../tests/test_knowledge.py), [test_security_review.py](../../../tests/test_security_review.py) |
| `reportlab==4.5.1` | PDF generation | 4.5.1 | [security_reports.py](../../../pascal/security_reports.py) |
| `pathspec>=1.1,<2` | ignore patterns | 1.1.1 | [documents.py](../../../pascal/documents.py) |
| `pywebview>=6,<7` | native desktop | 6.2.1 | [desktop.py](../../../pascal/desktop.py) |
| `pywinpty>=2,<4; sys_platform == "win32"` | Windows PTY | 3.1.2 | [native.py](../../../pascal/native.py) |
| `ptyprocess>=0.7,<1; sys_platform != "win32"` | Unix PTY | absent here | [native.py](../../../pascal/native.py) |


## Build and authoring

| Tool | Observed |
|---|---|
| PyInstaller | 6.22.3 |
| ruff | 0.17.6 |
| playwright | 1.65.3 |
| setuptools | 65.5.0 |
| pip | 24.0 |

[pascal_sdk/pyproject.toml L1-L13](../../../pascal_sdk/pyproject.toml#L1-L13)

```toml
[build-system]
requires = ["setuptools>=65"]
build-backend = "setuptools.build_meta"

[project]
name = "pascal-plugin-sdk"
version = "1.0.0"
requires-python = ">=3.11"
dependencies = ["cryptography>=43"]

[tool.setuptools]
packages = ["pascal_sdk"]
package-dir = {pascal_sdk = "."}
```

[packaging/editor/package.json L1-L31](../../../packaging/editor/package.json#L1-L31)

```json
{
  "name": "pascal-local-editor",
  "private": true,
  "version": "1.0.0",
  "dependencies": {
    "codemirror": "^6.0.0",
    "@codemirror/state": "^6.0.0",
    "@codemirror/view": "^6.0.0",
    "@codemirror/commands": "^6.0.0",
    "@codemirror/search": "^6.0.0",
    "@codemirror/lint": "^6.0.0",
    "@codemirror/language": "^6.0.0",
    "@codemirror/autocomplete": "^6.0.0",
    "@codemirror/lang-python": "^6.0.0",
    "@codemirror/lang-javascript": "^6.0.0",
    "@codemirror/lang-cpp": "^6.0.0",
    "@codemirror/lang-rust": "^6.0.0",
    "@codemirror/lang-java": "^6.0.0",
    "@codemirror/lang-go": "^6.0.0",
    "@codemirror/lang-html": "^6.0.0",
    "@codemirror/lang-css": "^6.0.0",
    "@codemirror/lang-sql": "^6.0.0",
    "@codemirror/lang-json": "^6.0.0",
    "@codemirror/lang-yaml": "^6.0.0",
    "@codemirror/lang-markdown": "^6.0.0",
    "@codemirror/legacy-modes": "^6.0.0",
    "@lezer/highlight": "^1.2.0",
    "esbuild": "^0.25.0",
    "typescript": "^5.9.0"
  }
}
```

Resolution record — [packaging/editor/pnpm-lock.yaml](../../../packaging/editor/pnpm-lock.yaml). Bundled UI notices — `pascal/ui/vendor/EDITOR-LICENSES` and `XTERM-LICENSE`. Windows compiler and packaging evidence — [packaging/windows/README.md](../../../packaging/windows/README.md).

## External Durable service only

[build/durable11/backend/requirements.txt L1-L15](../../../build/durable11/backend/requirements.txt#L1-L15)

```text
fastapi==0.116.1
uvicorn==0.35.0
pydantic==2.11.7
SQLAlchemy==2.0.43
asyncpg==0.30.0
alembic==1.16.5
redis==6.4.0
httpx==0.28.1
pytest==8.4.1
pytest-asyncio==1.1.0
psycopg[binary]==3.2.9
pydantic-settings==2.10.1
PyJWT==2.10.1
passlib==1.7.4
bcrypt==4.0.1
```

---

[Handbook](../README.md) · [Previous](../appendices/D-ENVIRONMENT-CONFIGURATION.md) · [Next](../appendices/F-HISTORICAL-TEST-RESULTS.md)
