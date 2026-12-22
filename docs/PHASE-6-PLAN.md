# Authenticated worker implementation plan

The Phase 5 inspection found a shared registry with signed single-use approvals, a durable run tree, a desktop job pool, project-bound paths, versioned agent claims, separate knowledge grants and scoped OS credentials. The standalone CLI and desktop use the same dispatch contract. The baseline passed 147 tests.

1. Migrate schema 6 transactionally. Add controller, invitation, identity, scoped grant, group, audit, delivery and receipt records alongside existing runs. Preserve the local execution default.
2. Use an explicitly started TLS listener. Transfer a short-lived invitation out of band. Pin the controller authority, verify its hostname, compare a worker public-key fingerprint and issue a unique client certificate after approval. Reject replay, rotation of stale identities and unregistered peers.
3. Limit the worker to fixed read-only operations. Require explicit local mapping of project roots and independent grants. Use the shared dispatcher on both ends. Bind the controller review to the exact machine, certificate, policy, resource, caller and arguments. Store worker evidence against the controller execution.
4. Use outbound polling for authentication, resource samples, progress, cancellation and recovery. Preserve uncertain outcomes and never move work silently. Add management, project and agent integration, a terminal-independent CLI and desktop views using the existing styles.
5. Exercise disposable schema migration and rollback, certificate and authorization failures, real processes over TLS, interruption, independent worker bundles, and the existing desktop and CLI. State hardware and OS qualification separately.
