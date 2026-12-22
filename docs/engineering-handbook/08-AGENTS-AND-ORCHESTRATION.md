# 08 Agents and Orchestration

[Handbook](README.md) · [Previous](07-PROJECTS-AND-ISOLATION.md) · [Next](09-AI-PROVIDER-ARCHITECTURE.md)

[SOURCE VERIFIED] The builder persists a versioned configuration, enabled state, role, instructions, model choice, tools and grants. Tools only excludes model settings. Read only and Reviewed edits constrain capability selection. The latter requires project.source for edits. Manual and Supervised are the accepted policies. A fallback must be distinct and the provider must be available when saved. [pascal/agents.py L146](../../pascal/agents.py#L146) [pascal/agents.py L193](../../pascal/agents.py#L193) [pascal/agents.py L274](../../pascal/agents.py#L274).

### A concrete plan

For an enabled project ask to inspect project dependencies. The regex planner considers research/files.list and infrastructure/project.dependencies for path dot. Selection depends on current roles and available tools. With a file path, later work can depend on preceding ordinal tasks. A suggested list is editable. create validates the graph before committing tasks and edges. A decision to run is separate. [pascal/orchestration.py L166](../../pascal/orchestration.py#L166) [pascal/orchestration.py L311](../../pascal/orchestration.py#L311).

### Where state lives

The graph is the communication channel. Tasks carry sealed payloads, result evidence, status and links to runs. The coordinator records agent events and recomputes the objective. Failure can block dependants. Manual retry and reassignment check eligibility and clarification. Recovery must account for ownership and unresolved effects. An agent version is persistent configuration, whereas a Claim is short-lived authority for one assignment. [pascal/agents.py L110](../../pascal/agents.py#L110) [pascal/orchestration.py L482](../../pascal/orchestration.py#L482) [pascal/orchestration.py L557](../../pascal/orchestration.py#L557) [pascal/orchestration.py L616](../../pascal/orchestration.py#L616) [pascal/agent_runtime.py L26](../../pascal/agent_runtime.py#L26).

### Maintenance exercise

[INFERRED] Draw two independent reads feeding one review. Reverse one edge to make a cycle. In test_graph_validation_no_partial_plan locate the assertion proving that graph rejection leaves no partial plan. Inspect control for how an unresolved write differs from a failed read.

**Tests to read**  [tests/test_agents.py](../../tests/test_agents.py), [tests/agent_smoke.py](../../tests/agent_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


## Walkthrough 6 · From instruction to assignment

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/agent-orchestration.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Coordinator: Supply title and optional path
    Coordinator->>Planner: Suggest a tool plan
    Planner->>Store: Create the accepted graph
    User->>Coordinator: Start the saved objective
```

1. **Supply title and optional path**. The objectives bridge accepts a requested operation under the current project. [pascal/desktop.py L198](../../pascal/desktop.py#L198)
2. **Suggest a tool plan**. Match local rules against available enabled agent roles. No inference request routes this objective. [pascal/orchestration.py L166](../../pascal/orchestration.py#L166)
3. **Create the accepted graph**. Validate assigned tools and edges. Reject a malformed graph before committing objectives, tasks and dependencies. [pascal/orchestration.py L311](../../pascal/orchestration.py#L311)
4. **Start the saved objective**. Bind the session, advance state and pump eligible tasks. Inspect reconstructs progress for the agent view. [pascal/orchestration.py L616](../../pascal/orchestration.py#L616)


## Walkthrough 7 · One delegated read

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/agent-tool.mmd)

```mermaid
sequenceDiagram
    autonumber
    Coordinator->>Runtime: Open a claimed task
    Runtime->>Engine: Request a permitted tool
    Engine->>Runtime: Return observed output
    Runtime->>Coordinator: Publish task outcome
```

1. **Open a claimed task**. Construct the claim for a task with its session and sealed payload. Check delegation before each invocation. [pascal/agent_runtime.py L119](../../pascal/agent_runtime.py#L119)
2. **Request a permitted tool**. Use current claim, project and tool arguments. A required approval can suspend the task. Unassigned tools fail. [pascal/agent_runtime.py L157](../../pascal/agent_runtime.py#L157)
3. **Return observed output**. Record child run evidence. A project.source read checks path and source restrictions. No model call is needed for a tools-only task. [pascal/agent_runtime.py L243](../../pascal/agent_runtime.py#L243)
4. **Publish task outcome**. Persist result or failure and schedule another evaluation. The monitor can distinguish task evidence from a model interpretation. [pascal/orchestration.py L830](../../pascal/orchestration.py#L830)


## Walkthrough 8 · Fan out and join

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/agent-dependencies.mmd)

```mermaid
sequenceDiagram
    autonumber
    Coordinator->>Store: Load the running objective
    Store->>Coordinator: Compute ready tasks
    Coordinator->>Pool: Dispatch assignments
    Pool->>Coordinator: Process completion
```

1. **Load the running objective**. Use a write transaction and verify session ownership. Skip a finished or stopped graph. [pascal/orchestration.py L752](../../pascal/orchestration.py#L752)
2. **Compute ready tasks**. Dependencies must be completed. Priority orders eligible tasks. Reads may overlap. The write path excludes competing active work in this scheduling pass. [pascal/orchestration.py L766](../../pascal/orchestration.py#L766)
3. **Dispatch assignments**. Workers enter the execution infrastructure. Agent-specific grants still apply. A failed prerequisite prevents a normal join. [pascal/orchestration.py L822](../../pascal/orchestration.py#L822)
4. **Process completion**. Aggregate outcomes, repump the graph and expose progress or blocked state through inspect. No separate agent message broker is required. [pascal/orchestration.py L113](../../pascal/orchestration.py#L113)


## Assignment checklist

[INFERRED] For an unavailable task inspect the following in order. Start with current project and agent identity. Confirm enabled version and role. Inspect allowed tools, then explicit project grants and the specific delegation. Check objective ownership, prerequisite completion and the live approval state. Finally compare tools-only or configured model selection against the assignment. This sequence separates an invalid plan, a blocked dependency, a denied operation and an interpretation failure. [pascal/agents.py L348](../../pascal/agents.py#L348) [pascal/orchestration.py L297](../../pascal/orchestration.py#L297) [pascal/agent_runtime.py L37](../../pascal/agent_runtime.py#L37) [pascal/agent_runtime.py L311](../../pascal/agent_runtime.py#L311).

---

[Handbook](README.md) · [Previous](07-PROJECTS-AND-ISOLATION.md) · [Next](09-AI-PROVIDER-ARCHITECTURE.md)
