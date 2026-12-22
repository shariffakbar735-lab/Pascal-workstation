# 07 Projects and Isolation

[Handbook](README.md) · [Previous](06-PERMISSIONS-AND-SECURITY.md) · [Next](08-AGENTS-AND-ORCHESTRATION.md)

[SOURCE VERIFIED] Identity is independent of display name. Discover reads directory markers under the chosen start path. Registration or import establishes a persistent project, checked root and profile. The profile whitelists settings including environment, references, AI context, repository, GitHub owner/repository and account. Inspecting manifests and tools is separate from installing dependencies. Configuration updates invalidate old authority. [pascal/projects.py L259](../../pascal/projects.py#L259) [pascal/projects.py L390](../../pascal/projects.py#L390) [pascal/projects.py L309](../../pascal/projects.py#L309) [pascal/projects.py L442](../../pascal/projects.py#L442) [pascal/projects.py L661](../../pascal/projects.py#L661).

### What isolation covers

Scope follows a ContextVar through store operations. Documents, schedules, workflow definitions, history and credentials need independent filtering. Validate project identity, root identity, containment and links again at use. Git has additional configuration and worktree checks. Project credential lookup uses an independent service namespace and checks the origin for token references. A project is still local data readable by the owning OS account. Toolchains and terminal programs can carry their own ambient privileges. [pascal/projects.py L201](../../pascal/projects.py#L201) [pascal/projects.py L574](../../pascal/projects.py#L574) [pascal/projects.py L560](../../pascal/projects.py#L560) [pascal/projects.py L833](../../pascal/projects.py#L833) [pascal/store.py L403](../../pascal/store.py#L403).

### Ending a registration

Export a profile for inspection, without assuming it contains source files or keys. Leave the scope first. Active work and unresolved effects block changes. Removal requires archiving and typing the exact ID. The routine removes managed rows and keys. This is not a repository eraser. [pascal/projects.py L537](../../pascal/projects.py#L537) [pascal/projects.py L472](../../pascal/projects.py#L472).

### Maintenance exercise

[INFERRED] Read the project test with two scopes and same-named workflows. Predict the visible rows after switching and again after returning to Global. Verify that a stale request fails even if both directories have identical filenames.

**Tests to read**  [tests/test_projects.py](../../tests/test_projects.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


## Walkthrough 3 · Select an imported project

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/project-context.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Projects: Choose a recent project
    Projects->>Desktop: Request project_switch
    Desktop->>Store: Validate and log opening
    Desktop->>Projects: Replace scope and return epoch
```

1. **Choose a recent project**. The projects workspace obtains registration data. Discovery alone creates no project records. [pascal/ui/projects.js](../../pascal/ui/projects.js)
2. **Request project_switch**. Check view epoch under the selection lock. An active native shell blocks the switch. [pascal/desktop.py L107](../../pascal/desktop.py#L107)
3. **Validate and log opening**. Look up project status and record opening activity for recent tracking. A missing or archived registration fails. [pascal/projects.py L165](../../pascal/projects.py#L165)
4. **Replace scope and return epoch**. Clear cached plans. Subsequent state runs under projects.use and builds a project view. A stale project can cause a reset. No remote Git fetch is implied. [pascal/desktop.py L119](../../pascal/desktop.py#L119)

---

[Handbook](README.md) · [Previous](06-PERMISSIONS-AND-SECURITY.md) · [Next](08-AGENTS-AND-ORCHESTRATION.md)
