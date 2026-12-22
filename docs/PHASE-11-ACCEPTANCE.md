# PASCAL Phase 11 acceptance check

**Follow-up.** The [Phase 11.1 corrective release](PHASE-11.1-REPORT.md) addresses the defect in this historical acceptance record. Saved versions remain unchanged.

**Decision — hold sign-off on the bundled template.** Live OpenRouter chat, workflow execution, history and interrupted-run recovery passed. The packaged Durable template can report success with the wrong text. The corrected example passed.

## What was exercised

| Check | Evidence |
| --- | --- |
| Windows launch and onboarding | Opened the packaged Phase 11 workstation in a separate profile and opened Getting Started Center. The welcome topic appeared as topic 1 of 9. |
| OpenRouter | The workstation showed a saved Global connection. PASCAL authenticated, listed 416 models and used its chat service with `openrouter/free`. Given “What is nineteen plus twenty-three? Answer with only the two digits.” it returned exactly `42`. Discovery and generation took 4.5 seconds together. |
| Workflow creation | Saved a three-step workflow through the desktop service. Submitted it through the packaged CLI using a reviewed, action-specific approval. |
| Recovery | Stopped the local Durable worker and API while the six-second wait was running. Closed the test desktop service, waited past the lease and restarted the services against the same PostgreSQL database. |
| Result | The wait took two attempts. Uppercase and append each took one. The run completed with `PASCAL PHASE 11!` from input `pascal phase 11`. The timeline recorded 30 events across four attempts. |
| History | A fresh desktop service loaded the saved version and one receipt for the submission. The packaged workstation displayed the same run ID in **Automation Studio → History**. |
| Duplicate prevention | Replaying the original request with the same idempotency key returned the original run ID. |
| Corrected Studio import | A separate headless Chrome test imported the JSON file through Studio, validated it, saved version 1, reviewed and submitted it, and verified `COMPLETED` and `PASCAL PHASE 11!` on the live timeline for input `pAsCaL phase 11`. |

Recovered run `568d789c-184b-4634-9ceb-47583411a470` corresponds to local submission `ac919f4144344d5cb13853e9db4a1f30`. See the [recorded result](../build/phase11-acceptance-result.json).

The test used a disposable local PostgreSQL database and Durable service. They were shut down after verification. The normal workstation profile does not contain the test workflows. The test interrupted a harmless wait. It does not establish exactly-once behavior for external side effects or recovery after database loss.

The test window saved OpenRouter as its chat provider. The normal profile retained its existing default. PASCAL stores connection settings per data directory, while both Global profiles on this Windows account can access the same OpenRouter credential in the OS vault. A separate data directory alone does not isolate Global secrets. Keep the original key shared in chat revoked.

## Reproduced template defect

Both runs below used the same lowercase input and reached `COMPLETED`. The [comparison](../build/phase11-template-results.json) used the template extracted from the packaged workstation.

| Durable text processing | Output | Native run |
| --- | --- | --- |
| Shipped definition | `pascal phase 11!` | `403f63d1-81e3-4c62-8921-a29ad93b0d64` |
| With `"source": "format"` added to the report arguments | `PASCAL PHASE 11!` | `141fc655-2ae4-45a3-95f9-a9893e5b8954` |

In [studio.js](../pascal/ui/studio.js), the report step waits for the format step through `depends`. Durable reads the original input unless `args.source` selects a previous result. The current [browser smoke check](../tests/studio_durable_smoke.py) starts with uppercase text, so either behavior yields the expected output.

To try the corrected copy, open **Automation → Automation Studio → Workflow Home → Import workflow**, choose [PHASE-11-DURABLE-EXAMPLE.json](PHASE-11-DURABLE-EXAMPLE.json), then select **Validate & open**. The example passed Studio import validation. Save it and submit it to a configured Durable service with `{"text":"pascal phase 11"}`.

For the next build, add the explicit source to the bundled template and run the desktop smoke check with mixed-case input. Assert the final text as well as the run status. This acceptance check did not change application code, the executable or the ZIP.
