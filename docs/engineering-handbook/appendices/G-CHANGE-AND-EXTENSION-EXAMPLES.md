# G Change and Extension Examples

[Handbook](../README.md) · [Previous](../appendices/F-HISTORICAL-TEST-RESULTS.md) · [Next](../appendices/H-SYMBOLS.md)

[INFERRED] These are teaching examples for a separate development copy. Nothing below was applied to the product. Use the isolated environment from chapter 21. Start with a harmless read-only action before attempting any storage change.

## Add a button to an existing workspace

In a workspace renderer that receives a container, create the following controls once after rendering. Pass that container to attachStudyButton. No new bridge endpoint is needed. The public text is fixed so you can compare with the CLI. Real user input should come from a labelled field and must still pass backend validation. See [pascal/ui/app.js L129](../../../pascal/ui/app.js#L129) and [pascal/toolkit.py L185](../../../pascal/toolkit.py#L185).


```javascript
function attachStudyButton(container) {
  const button = document.createElement('button')
  const output = document.createElement('output')
  button.type = 'button'
  button.textContent = 'Hash sample'
  output.setAttribute('aria-live', 'polite')
  button.addEventListener('click', async () => {
    button.disabled = true
    const epoch = state.epoch
    try {
      const value = await api('run', {
        id: 'hash.text', args: { algorithm: 'sha256', text: 'PASCAL' }
      })
      if (container.isConnected && epoch === state.epoch) output.textContent = value
    } catch (error) {
      if (container.isConnected && epoch === state.epoch) output.textContent = error.message
    } finally {
      button.disabled = false
    }
  })
  container.append(button, output)
}
```


[INFERRED] Trace the click to submit_run, then run_result. Verify keyboard activation, the busy state, a bad algorithm, a project switch during execution and identical text from the CLI. A second click should schedule exactly one new run. Check the form in both interfaces.

## Add a harmless tool

Use an existing imported handler module in a scratch copy so both clients register it. Verify that the ID is unused. Follow [pascal/engine.py L98](../../../pascal/engine.py#L98), [pascal/permissions.py L263](../../../pascal/permissions.py#L263) and [pascal/toolkit.py L176](../../../pascal/toolkit.py#L176). A local teaching example can count Unicode code points. It is intentionally unavailable for automation by default.


```python
from pascal.engine import field, tool

@tool("study.length", "Character count", "Study",
      "Count Unicode code points in text.",
      [field("text", "Text", "area", required=True)], output="object")
def study_length(text):
    return {"characters": len(text)}
```

```powershell
python -m pascal tools describe study.length
python -m pascal run study.length --text Atlas
```


[INFERRED] Expect five characters. Check unknown fields, empty values, non-string input, emoji and combining marks. Add a test using the same initialized profile fixture as [tests/test_execution_contract.py](../../../tests/test_execution_contract.py). Verify the returned value, lifecycle terminal state and scope. A new group is not automatically a dedicated navigation route. Locate the target page in [pascal/ui/workspaces.js](../../../pascal/ui/workspaces.js) and open the contributed tool through [pascal/ui/app.js L434](../../../pascal/ui/app.js#L434) or reuse the sample button with the new ID and JSON.stringify on the object. Decide explicitly whether project admission is appropriate. Never add a broad permission exception to expose a button.

## Extend without touching core dispatch

1. Author a declarative transform using the SDK examples in appendix B. Compare its pipeline with [pascal_sdk/examples/clean-lines.pascal.json](../../../pascal_sdk/examples/clean-lines.pascal.json). Validate unsigned, signed, expired-grant and disabled states separately.
2. For a provider add a fixture for discovery, refusal and unsupported response shapes before editing [pascal/providers.py L261](../../../pascal/providers.py#L261). Keep endpoint validation and keyring separation intact. Test assistant and experiment code paths independently.
3. For a new database field identify its owner, add an additive migration inside [pascal/store.py L39](../../../pascal/store.py#L39), guard future versions and provide defaults for older rows. Compare a fresh database to an upgraded one. Test two writers and forced failure in a throwaway database. Preserve old releases separately.
4. For a new operation check the shared registry, permissions, result type, progress, cancellation, retry eligibility, reporting and documentation. Keep external effects outside automatic retry until reconciliation is demonstrated.

---

[Handbook](../README.md) · [Previous](../appendices/F-HISTORICAL-TEST-RESULTS.md) · [Next](../appendices/H-SYMBOLS.md)
