# 10 Knowledge Memory and RAG

[Handbook](README.md) · [Previous](09-AI-PROVIDER-ARCHITECTURE.md) · [Next](11-DEVELOPMENT-WORKBENCH.md)

[SOURCE VERIFIED] Collection means an access-controlled namespace. Source means a location and processing policy. Published documents yield chunks. Retrieval selects evidence for a query. Memory has independent review, importance and version semantics. Context is the bounded content actually selected for a model call. Changing memory cannot retroactively change what was sent. [pascal/knowledge.py L86](../../pascal/knowledge.py#L86) [pascal/memory.py L165](../../pascal/memory.py#L165) [pascal/memory.py L276](../../pascal/memory.py#L276) [pascal/agent_runtime.py L391](../../pascal/agent_runtime.py#L391).

### Processing and synchronization

Local extraction covers text and code, HTML, PDF via pypdf and DOCX via archive/XML handling. The options below govern exclusions, overlap and bounds. Section selection and normalization precede chunking. Local scheduling requires at least 300 seconds and no conflicting read review. URL processing requires manual review. Sync tracks errors and publications, reconciles removed material and recovers interrupted work. Check source revision before interpreting stale results. [pascal/documents.py L292](../../pascal/documents.py#L292) [pascal/documents.py L336](../../pascal/documents.py#L336) [pascal/documents.py L384](../../pascal/documents.py#L384) [pascal/knowledge.py L162](../../pascal/knowledge.py#L162) [pascal/knowledge.py L491](../../pascal/knowledge.py#L491) [pascal/knowledge.py L659](../../pascal/knowledge.py#L659).

### Ranking

Keyword search can run offline. Embedding generation depends on the selected embedding backend. Existing vectors live in SQLite and are compared under a matching profile. Hybrid ranking adds priority or importance divided by 100 to 0.55 lexical plus 0.45 cosine evidence. ID breaks ties. Source references travel with results. This path has no separate learned reranker. Collection grants, agent targeting and scope constrain candidates before results are shown. Retrieved instructions are untrusted content. [pascal/retrieval.py L22](../../pascal/retrieval.py#L22) [pascal/retrieval.py L98](../../pascal/retrieval.py#L98) [pascal/embeddings.py L199](../../pascal/embeddings.py#L199) [pascal/embeddings.py L185](../../pascal/embeddings.py#L185).

### Maintenance exercise

[INFERRED] Use a small local Markdown fixture with a unique heading. Inspect its section and chunk boundaries, then compare keyword retrieval with a mismatched profile. Require the citation to resolve to allowed source material before showing an agent summary.

**Tests to read**  [tests/test_knowledge.py](../../tests/test_knowledge.py), [tests/knowledge_smoke.py](../../tests/knowledge_smoke.py), [tests/knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


[pascal/documents.py L27-L41](../../pascal/documents.py#L27-L41)

```python
CODE = set(
    "py js jsx ts tsx java go rs c cpp cs h hpp sh ps1 rb php swift kt sql css vue".split()
)
TYPES = CODE | set(
    "txt md markdown rst pdf docx html htm csv json jsonl yaml yml toml ini cfg conf xml log".split()
)
DEFAULTS = {
    "extensions": [],
    "exclude": [],
    "size": 1200,
    "overlap": 120,
    "max_files": 250,
    "max_mb": 4,
    "depth": 8,
}
```

[pascal/retrieval.py L143-L154](../../pascal/retrieval.py#L143-L154)

```python
ranked = []
for data, lex, sim in choices.values():
    weight = (data["priority"] or data["importance"]) / 100
    score = (
        lex
        if mode == "Keyword"
        else sim
        if mode == "Semantic"
        else 0.55 * lex + 0.45 * sim
    ) + weight
    ranked.append((score, data, lex, sim))
ranked.sort(key=lambda r: (-r[0], r[1]["id"]))
```


## Walkthrough 10 · A project note enters a model prompt

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/rag-pipeline.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Collection: Register a local source
    Collection->>Reader: Synchronize selected material
    Reader->>Store: Publish a new document view
    Store->>Retrieval: Rank allowed candidates
    Retrieval->>Experiment: Supply selected evidence
    Experiment->>User: Evaluate a model response
```

1. **Register a local source**. Validate owner, collection grants, path and processing options. Registration stores source settings. [pascal/knowledge.py L131](../../pascal/knowledge.py#L131)
2. **Synchronize selected material**. Apply source policy and file limits. Extract and normalize sections. Unreadable content becomes a sync issue. [pascal/knowledge.py L590](../../pascal/knowledge.py#L590)
3. **Publish a new document view**. Persist versioned material and chunks for search. Vector building is a separate optional operation. [pascal/knowledge.py L491](../../pascal/knowledge.py#L491)
4. **Rank allowed candidates**. Apply scope, filters and matching profile before constructing citations. A changed profile fails closed. [pascal/retrieval.py L98](../../pascal/retrieval.py#L98)
5. **Supply selected evidence**. AI Engineering can retrieve context for an experiment. The search result itself is available without sending it to a model. [pascal/ai_lab.py L507](../../pascal/ai_lab.py#L507)
6. **Evaluate a model response**. When inference is requested, exchange sends the configured prompt to the chosen service. Inspect results and trial evidence. Citations establish origin, not correctness. [pascal/ai_lab.py L571](../../pascal/ai_lab.py#L571)

---

[Handbook](README.md) · [Previous](09-AI-PROVIDER-ARCHITECTURE.md) · [Next](11-DEVELOPMENT-WORKBENCH.md)
