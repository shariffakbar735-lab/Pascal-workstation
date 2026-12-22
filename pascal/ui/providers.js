"use strict";
const providerRPC = (action, data = {}) => api("providers", { action, ...data });
function providerPage(p) {
  let info,
    kind = state.provider?.kind || "OpenRouter",
    snapshot,
    connected = false;
  p.leave = () => {
    const key = $('input[name="key"]', p);
    if (key) key.value = "";
  };
  const q = (s) => $(s, p),
    fieldValue = (name) => q('[name="' + name + '"]').value;
  function button(id, text, primary = false) {
    return `<button type="button" data-provider="${id}" class="${primary ? "primary" : ""}">${esc(text)}</button>`;
  }
  const hook = (name, fn) => bind(p, '[data-provider="' + name + '"]', fn);
  async function reload(message = "") {
    info = await providerRPC("list");
    state.provider = info.preferences.provider || null;
    for (const n of [
      "AI Assistant",
      "Tool Operator",
      "AI Providers",
      "AI Provider Setup Center",
      "Model Configuration",
      "Third-party Integrations",
    ])
      if (n !== p.dataset.page) pages.delete(n);
    draw(message);
  }
  function draw(message = "") {
    if (!info.catalog[kind]) kind = "OpenRouter";
    const [base, keys, docs, suggest, description] = info.catalog[kind],
      cfg = info.connections[kind],
      local = ["Ollama", "LM Studio", "Local"].includes(kind),
      custom = ["Local", "Compatible"].includes(kind);
    snapshot = cfg || { models: [] };
    connected = !!cfg?.enabled;
    const active = info.preferences.provider;
    const fmt = (x) => (x ? x.kind + " / " + x.model : "None");
    const connections = Object.values(info.connections);
    setPage(
      p,
      heading(
        "AI Provider Setup Center",
        "AI is optional. PASCAL does not supply API credits or pay your provider. Settings apply to " +
          scopeLabel() +
          ".",
      ) +
        '<div class="workgrid"><div>' +
        panel(
          "Connect an AI service",
          "keys",
          `<div class="pad">
     ${label("1. Choose provider", sel("kind", Object.keys(info.catalog), kind))}
     <p>${esc(description)}</p>
     ${kind.startsWith("Plugin/") ? "<p><b>Plugin endpoint</b> " + esc(base) + "</p>" : ""}
     <p><b>2. ${local ? "Start the model server" : "Get your key"}</b></p>
     ${local ? "" : "<p>An API key is a private password for an app. Create it in your own account. Anyone with the key may be able to spend your credit.</p>"}
     <div class="actions">${keys ? button("keys", "Get an API key…") : ""}${docs ? button("docs", "Official guide…") : ""}</div>
     <p class="muted">${esc(keys || docs || "Use your provider’s own instructions.")}</p>
     ${custom ? label("Server base URL", inp("endpoint", cfg?.endpoint || base), local ? "Trusted loopback server only." : "Enter the provider’s public HTTPS base URL including /v1, without a key.") : ""}
     ${local ? "" : label("3. Paste API key", inp("key", "", "password"), cfg ? "Leave blank to keep your key. Paste a new key to replace it." : "Only the operating system credential store saves the key.")}
     <div class="actions">${button("test", "Test connection & find models", true)}${button("cancel", "Cancel")}</div><p role="status" data-test>${esc(message)}</p>
     </div>`,
        ) +
        panel(
          "Choose a model",
          "ai",
          `<div class="pad">
     <div data-models></div>
     ${label("Model identifier", inp("model", cfg?.model || suggest), "Pick a listed chat model or type a model ID from the official dashboard.")}
     <div data-capabilities></div>
     <p><label><input type="checkbox" name="manual"> Use a manual model ID. ${custom ? "Save without a catalogue check." : "Availability may be unverified."}</label></p>
     <div class="actions">${button("connect", "Save & use for chat", true)}</div></div>`,
        ) +
        "</div><div>" +
        panel(
          "Connections · " + scopeLabel(),
          "ai",
          `<div class="pad">
     ${facts([
       ["Default chat", fmt(active)],
       [
         "Workflow drafts",
         info.preferences.workflow ? fmt(info.preferences.workflow) : "Uses chat default",
       ],
       ["Fallback", fmt(info.preferences.fallback)],
     ])}
     <p class="muted">Text chat and reviewed analysis use the selected model. Listing a model does not guarantee access to generation. Test again after a key or quota change.</p>
     ${connections.map((x, i) => `<p><button data-account="${i}">${esc(x.kind)}</button> ${x.enabled ? (x.checked ? "Connected at last check" : "Enabled · unverified") : "Disabled"} · ${esc(x.model)}</p>`).join("") || "<p>No services connected.</p>"}
     ${
       cfg
         ? `<b>Manage ${esc(kind)}</b><div class="actions">${button("toggle", connected ? "Disable" : "Enable")}${button("remove", "Remove key & connection")}</div>
     ${connected ? `<p>Use the selected model for</p><div class="actions">${button("provider", "Default chat")}${button("workflow", "Workflow drafts")}${button("fallback", "Offer as fallback")}</div>` : ""}`
         : ""
     }
     <p>Switching providers may change costs. Fallback always requires your choice and a fresh request.</p>
     <div class="actions">${goBtn("Agent Manager", "Assign model to agent…")}${goBtn("AI Assistant", "Open chat")}</div>
     </div>`,
        ) +
        panel(
          "Usage and limits",
          "list",
          `<div class="pad"><div data-usage></div>
     <p>Free models may have queues and limits. A free tier has a quota. Trial credits can expire. Paid requests can incur charges even when a task fails. Check current rates before sending data.</p>
     <p>Features come from the model list where reported. Unknown features are unverified. This workstation uses text responses for chat and workflow drafts.</p></div>`,
        ) +
        "</div></div>",
    );
    q('[name="kind"]').onchange = (e) => {
      kind = e.target.value;
      draw();
    };
    $$("[data-account]", p).forEach(
      (b) =>
        (b.onclick = () => {
          kind = connections[+b.dataset.account].kind;
          draw();
        }),
    );
    function show() {
      const models = snapshot.models || [];
      const chosen = q('[name="model"]');
      q("[data-models]").innerHTML = models.length
        ? label(
            "Available models",
            sel("available", ["Choose a model", ...models.map((m) => m.id)], chosen.value),
            models.length + " returned. Choose a text model.",
          )
        : '<p class="muted">Test the connection to load available models.</p>';
      function features() {
        const row = models.find((m) => m.id === chosen.value);
        q("[data-capabilities]").innerHTML =
          `<b>${esc(row?.price || "Price unknown / check account")}</b><p>${esc(row?.features?.join(" · ") || "Capabilities unverified")}</p>${row?.chat === false ? "<p>Not available for chat. Choose a text generation model.</p>" : ""}`;
      }
      if (models.length)
        q('[name="available"]').onchange = (e) => {
          chosen.value = e.target.selectedIndex ? e.target.value : "";
          features();
        };
      chosen.oninput = features;
      features();
      const entries = Object.entries({ ...snapshot.usage, ...snapshot.limits });
      q("[data-usage]").innerHTML =
        (snapshot.checked
          ? "<p>Last test · " + esc(stampOf(snapshot.checked)) + "</p>"
          : "") + (entries.length ? facts(entries) : "No usage or rate information reported.");
    }
    show();
    hook("docs", () => api("provider_guide", { kind }));
    hook("keys", () => api("provider_guide", { kind, keys: true }));
    hook("cancel", () => draw("Unsaved changes discarded."));
    for (const a of ["test", "connect"])
      hook(a, async (e) => {
        const out = q("[data-test]"),
          b = e.currentTarget;
        b.disabled = true;
        out.textContent = "Checking " + kind + "…";
        try {
          const details = {
            kind,
            endpoint: custom ? fieldValue("endpoint") : base,
            key: local ? "" : fieldValue("key").trim(),
            model: fieldValue("model"),
            manual: q('[name="manual"]').checked,
          };
          const response = await providerRPC(a, details);
          if (!out.isConnected) return;
          if (a === "connect") {
            await reload("Saved for " + scopeLabel() + ".");
            return;
          }
          snapshot = response;
          if (!snapshot.models.some((m) => m.id === details.model && m.chat))
            q('[name="model"]').value = "";
          show();
          out.textContent = "Connection succeeded. Choose a chat model below.";
        } catch (err) {
          out.textContent = err.message;
        } finally {
          b.disabled = false;
        }
      });
    hook("toggle", async () => {
      await providerRPC(connected ? "disable" : "enable", { kind });
      await reload();
    });
    hook("remove", async () => {
      if (
        await ask(
          "Remove " + kind,
          "Delete this connection and saved key here? Revoke the key separately at the provider.",
          "Remove",
        )
      ) {
        await providerRPC("remove", { kind });
        await reload("Removed.");
      }
    });
    for (const a of ["provider", "workflow", "fallback"])
      hook(a, async () => {
        await providerRPC(a, { kind, model: fieldValue("model") });
        await reload("Preference saved.");
      });
  }
  reload().catch((e) => setPage(p, errorBox(e)));
}
async function offerFallback(out) {
  const info = await providerRPC("list"),
    cfg = info.preferences.fallback;
  if (
    !cfg ||
    !info.connections[cfg.kind]?.enabled ||
    cfg.credential !== info.connections[cfg.kind].credential ||
    (cfg.kind === state.provider?.kind && cfg.model === state.provider?.model)
  )
    return;
  out.insertAdjacentHTML(
    "beforeend",
    `<div class="pad"><p>The previous request failed. Switching to ${esc(cfg.kind + " / " + cfg.model)} may incur charges. Nothing will be resent.</p><button data-use-fallback>Switch chat model</button></div>`,
  );
  bind(out, "[data-use-fallback]", async () => {
    await providerRPC("provider", { kind: cfg.kind, model: cfg.model });
    state.provider = cfg;
    redraw();
  });
}
