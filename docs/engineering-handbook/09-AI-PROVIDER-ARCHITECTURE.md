# 09 AI Provider Architecture

[Handbook](README.md) · [Previous](08-AGENTS-AND-ORCHESTRATION.md) · [Next](10-KNOWLEDGE-MEMORY-AND-RAG.md)

[SOURCE VERIFIED] The built-in CATALOG has OpenRouter, Groq, Gemini, Cerebras, OpenAI, Anthropic, Ollama, LM Studio, Local and Compatible. Provider records describe API bases and model hints. Extension adapters can add declarative choices. Only the Local set is treated as local. A compatible endpoint deserves explicit destination review. [pascal/providers.py L17](../../pascal/providers.py#L17) [pascal/providers.py L119](../../pascal/providers.py#L119) [pascal/providers.py L143](../../pascal/providers.py#L143) [pascal/providers.py L93](../../pascal/providers.py#L93).

### Credentials and wire formats

Setup validates a model identifier, separates a credential reference from the service secret and uses scoped keyring lookup. Discovery uses provider-specific authentication. Anthropic uses messages with its version header. Gemini selects a model URL and generateContent. Compatible text APIs use chat completions. Timeouts, invalid authentication, rate limits and malformed replies need distinct handling. [pascal/assistant.py L16](../../pascal/assistant.py#L16) [pascal/providers.py L322](../../pascal/providers.py#L322) [pascal/providers.py L368](../../pascal/providers.py#L368) [pascal/providers.py L179](../../pascal/providers.py#L179) [pascal/assistant.py L78](../../pascal/assistant.py#L78).

### Capabilities are specific to the caller

Discovery interprets advertised methods, modalities, parameters and pricing. Missing data is not proof of free usage or a known context window. Text chat extracts text. AI Engineering has a separate exchange supporting selected streaming and structured/tool-call experiments. Parsing a tool call grants no execution capability. Usage fields depend on provider output. No universal billing ledger, image execution guarantee or context sizing contract follows from a feature label. Embeddings use a separate profile. Agent interpretation tries configured models under assignment constraints. [pascal/providers.py L261](../../pascal/providers.py#L261) [pascal/ai_lab.py L351](../../pascal/ai_lab.py#L351) [pascal/ai_lab.py L387](../../pascal/ai_lab.py#L387) [pascal/agent_runtime.py L423](../../pascal/agent_runtime.py#L423) [pascal/embeddings.py L32](../../pascal/embeddings.py#L32).

[UNVERIFIED] Current external credentials, prices, model availability and provider parity were not tested. Treat a previous successful connection as evidence for that request alone.

### Maintenance exercise

[INFERRED] For a new compatible model first test describe against a saved public metadata shape. For another protocol map endpoint validation, discovery headers, complete, experiment handling and credential deletion together. Exercise rate limiting and an empty text response with fixtures before any consented live call.

**Tests to read**  [tests/ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [tests/ai_project_smoke.py](../../tests/ai_project_smoke.py), [tests/test_operations.py](../../tests/test_operations.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


### Exact model metadata rules

[pascal/providers.py L261-L315](../../pascal/providers.py#L261-L315)

```python
def describe(kind, row):
    name = model_id(row.get("id") or row.get("name", "").removeprefix("models/"))
    features = set()
    methods = row.get("supportedGenerationMethods", [])
    modes = row.get("architecture", {}).get("input_modalities", [])
    params = row.get("supported_parameters") or []
    if (
        "generateContent" in methods
        or "text" in row.get("architecture", {}).get("output_modalities", [])
        or kind == "Anthropic"
    ):
        features.add("Text")
    if "embedContent" in methods or "embedding" in name.lower():
        features.add("Embeddings")
    if "image" in modes:
        features.add("Vision")
    for symbol, label in (
        ("tools", "Tools"),
        ("reasoning", "Reasoning"),
        ("structured_outputs", "Structured output"),
        ("stream", "Streaming"),
    ):
        if symbol in params:
            features.add(label)
    context = (
        row.get("context_length")
        or row.get("inputTokenLimit")
        or row.get("max_input_tokens")
    )
    if type(context) == int and context > 0:
        features.add(f"{context:,} context")
    price = "Unknown / verify account"
    if kind == "OpenRouter":
        rates = row.get("pricing", {})
        try:
            x, y = (float(rates[k]) for k in ("prompt", "completion"))
            if x == y == 0:
                price = "Free with limits / listed text tokens only"
            elif min(x, y) >= 0:
                price = (
                    f"Paid · USD {x * 1e6:g} in / {y * 1e6:g} out per million tokens"
                )
        except (KeyError, TypeError, ValueError):
            pass
    return dict(
        id=name,
        features=sorted(features),
        price=price,
        chat=not (
            methods
            and "generateContent" not in methods
            or "Embeddings" in features
            and "Text" not in features
        ),
    )
```


## Walkthrough 9 · Assistant text request

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/ai-request-lifecycle.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Desktop: Send an AI message
    Desktop->>Assistant: Select a configured model
    Assistant->>Provider: Submit provider-specific JSON
    Provider->>Assistant: Parse the reply
```

1. **Send an AI message**. The ai branch receives text and operator mode. Session and selected profile determine local context. [pascal/desktop.py L404](../../pascal/desktop.py#L404)
2. **Select a configured model**. Look up settings and protected credential material. Missing configuration fails before sending. [pascal/assistant.py L43](../../pascal/assistant.py#L43)
3. **Submit provider-specific JSON**. Construct the protocol body and headers. Apply transport constraints and network policy. External providers receive the submitted content. [pascal/providers.py L194](../../pascal/providers.py#L194)
4. **Parse the reply**. Reject unsupported response shapes. Convert the assistant reply to display data. A proposed action takes a separate ai_run route. Provider settings persist independently of a chat response. [pascal/assistant.py L162](../../pascal/assistant.py#L162)

---

[Handbook](README.md) · [Previous](08-AGENTS-AND-ORCHESTRATION.md) · [Next](10-KNOWLEDGE-MEMORY-AND-RAG.md)
