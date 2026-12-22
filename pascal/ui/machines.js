"use strict";
const machinesRPC = (action, data = {}) => api("machines", { ...data, action });
const machineButton = (action, text, id = "", primary = false) =>
  '<button type="button" data-machine="' +
  esc(action) +
  '" data-id="' +
  esc(id) +
  '" ' +
  (primary ? 'class="primary"' : "") +
  ">" +
  esc(text) +
  "</button>";
async function machinePage(p, name) {
  const manager = name === "Machine Manager";
  const title = heading(
    name,
    scopeLabel() +
      " · " +
      (manager
        ? "Worker identities, enrollment and access"
        : "Reviewed operations and sampled worker health"),
  );
  setPage(p, title + "<p>Reading worker registry…</p>");
  try {
    const h = await machinesRPC("home");
    const global = !state.project;
    const b = machineButton,
      actions = kbActions,
      block = kbBlock;
    const links = actions(
      goBtn(manager ? "Remote Worker Monitor" : "Machine Manager") +
        goBtn("Execution History") +
        goBtn("Permissions") +
        b("refreshPage", "Refresh"),
    );
    const until = (t) => stampOf(t);
    const controller = () =>
      panel(
        "Controller",
        "network",
        block(
          global
            ? facts([
                ["Listener", h.listening ? h.address.join(":") : "Stopped in this window"],
                ["TLS name", h.controller?.host || "Unset"],
                ["Identity", h.controller?.identity || "Unconfigured"],
                ["Certificate expiry", h.controller ? until(h.controller.expires) : "—"],
              ]) +
                actions(
                  h.listening
                    ? b("stop", "Stop listener") + b("invite", "Generate invitation…", "", true)
                    : b("start", "Start listener…", "", true),
                ) +
                "<p>Use a trusted channel to transfer invitations. Obtain the Windows worker ZIP or Linux source archive beside the portable PASCAL ZIP. No service starts automatically.</p>"
            : "<p>Only workers granted access to this project appear here. Manage enrollment and assign projects in Global mode.</p>" +
                facts([
                  ["Project ID", state.project.id],
                  ["Network", state.project.profile.network ? "Enabled" : "Disabled"],
                ]),
        ),
      );
    const enrollment = () =>
      panel(
        "Enrollment",
        "keys",
        h.pending
          .map((r) =>
            block(
              facts([
                ["Worker", r.name || "Waiting for worker"],
                ["Request", r.id],
                ["State", r.state],
                ["Expires", until(r.expires)],
                ["Public key SHA-256", r.public || "—"],
                ["Rotation", r.rotate || "New identity"],
              ]) +
                actions(
                  (r.state === "pending"
                    ? b("approve", "Verify identity…", r.id, true) + b("reject", "Reject", r.id)
                    : "") + b("withdraw", "Revoke invitation", r.id),
                ),
            ),
          )
          .join("") || block("No pending requests."),
      );
    const health = (m) =>
      facts([
        ["Status", m.status],
        ["Last contact", kbDate(m.seen)],
        [
          "Platform",
          [m.caps.os, m.caps.os_version, m.caps.architecture].filter(Boolean).join(" ") ||
            "Unknown",
        ],
        ["Worker version", m.caps.version || "—"],
        ["CPU / memory", m.seen ? m.caps.cpu + "% / " + m.caps.memory + "%" : "—"],
        ["Free disk", m.seen ? m.caps.disk_mb + " MiB" : "—"],
        ["Available to you", m.usable.join(", ") || "No operations"],
        ["Running / queued", m.seen ? m.caps.active + " / " + m.caps.queued : "—"],
      ]);
    const card = (m) =>
      block(
        "<strong>" +
          esc(m.label) +
          "</strong> · " +
          esc(m.role) +
          " · " +
          esc(m.id) +
          health(m) +
          actions(
            b("show", "Inspect", m.id) +
              b("logs", "Activity", m.id) +
              (m.mode === "revoked"
                ? global
                  ? b("remove", "Remove", m.id)
                  : ""
                : (manager ? b("grant", "Permissions…", m.id) : "") +
                  (global && manager
                    ? b("configure", "Configure…", m.id) +
                      b("refresh", "Refresh capabilities", m.id) +
                      (m.mode === "enabled"
                        ? b("disconnect", "Disconnect", m.id) + b("disable", "Disable", m.id)
                        : b("connect", "Reconnect", m.id)) +
                      b("rotate", "Rotate…", m.id) +
                      b("revoke", "Revoke trust…", m.id)
                    : "") +
                  (m.usable.length ? b("run", "Run remotely…", m.id, true) : "")),
          ),
      );
    const workers = () =>
      panel(
        "Registered workers",
        "monitor",
        "<div data-machine-list>" +
          (h.machines.map(card).join("") || block("No registered workers in this scope.")) +
          "</div>",
      );
    const groups = () =>
      panel(
        "Groups",
        "folder",
        block(
          b("group", "New group…") +
            "<p>Group policy caps individual grants. Adding a machine never grants new tools.</p>",
        ) +
          h.groups
            .map((g) =>
              block(
                "<strong>" +
                  esc(g.name) +
                  "</strong> · " +
                  esc(g.ceiling.join(", ") || "No tools") +
                  actions(b("group", "Edit group…", g.id) + b("members", "Inspect members", g.id)),
              ),
            )
            .join(""),
      );
    function executions(rows) {
      return (
        rows
          .map((r) =>
            block(
              "<strong>" +
                esc(r.operation) +
                "</strong> · " +
                esc(h.machines.find((x) => x.id === r.machine)?.label || r.machine) +
                facts([
                  ["Execution", r.run],
                  ["Worker", r.phase + (r.cancel ? " · cancel requested" : "")],
                  ["Controller", r.state],
                  ["Progress", r.total ? r.progress + " / " + r.total + " " + r.unit : "—"],
                  ["Agent or user", r.principal],
                  ["Updated", kbDate(r.updated)],
                ]) +
                actions(
                  b("evidence", "Inspect execution", r.run) +
                    (!["completed", "failed", "cancelled", "rejected"].includes(r.phase)
                      ? b("cancel", "Request cancellation", r.run)
                      : "") +
                    (r.state === "recovery_required"
                      ? goBtn("Execution History", "Reconcile…")
                      : ""),
                ),
            ),
          )
          .join("") || block("No remote executions in this scope.")
      );
    }
    function layout(data) {
      Object.assign(h, data);
      setPage(
        p,
        title +
          links +
          (manager
            ? '<div class="workgrid">' +
              controller() +
              (global ? enrollment() : workers()) +
              "</div>" +
              (global ? workers() + groups() : "")
            : '<p class="note-line">Last reported samples can be stale. An unavailable worker may still be running a task.</p><div class="workgrid">' +
              workers() +
              panel(
                "Remote executions",
                "clock",
                "<div data-remote-runs>" + executions(h.runs) + "</div>",
              ) +
              "</div>"),
      );
    }
    layout(h);
    async function reload() {
      const v = await machinesRPC("home");
      if (p === activePage) layout(v);
    }
    async function change(op, id) {
      const m = h.machines.find((x) => x.id === id),
        g = h.groups.find((x) => x.id === id);
      const fields = (selected = []) =>
        actions(
          h.operations.map((t) => kbCheck("operations", t, selected.includes(t), t)).join(""),
        );
      if (op === "refreshPage") return reload();
      if (op === "start")
        return kbForm(
          "Start controller",
          label(
            "TLS hostname or IPv4",
            inp("host", h.controller?.host || "127.0.0.1", "text", true),
            "Loopback is for local testing. Choose the controller's reachable address for another machine.",
          ) +
            label("Port", inp("port", h.controller?.port || 8843, "number", true)) +
            label("Optional local bind address", inp("bind")),
          "Start listener",
          async (v) => {
            await machinesRPC(op, v);
            await reload();
          },
        );
      if (op === "invite" || op === "rotate") {
        const invitation = await machinesRPC("invite", { rotate: id });
        await reload();
        const dialog = modal(
          "Single-use invitation",
          "<p>Expires " +
            esc(until(invitation.expires)) +
            ". Transfer this JSON privately to the worker enrollment prompt. Do not paste it into a command line.</p>" +
            area("invitation", JSON.stringify(invitation), 7) +
            actions(b("select", "Select invitation")),
        );
        const text = $("textarea", dialog);
        text.readOnly = true;
        $("button", dialog).onclick = () => text.select();
        $("#dialog").addEventListener(
          "close",
          () => {
            text.value = "";
            text.textContent = "";
          },
          { once: true },
        );
        return;
      }
      if (op === "approve") {
        const r = h.pending.find((v) => v.id === id);
        return kbForm(
          "Verify worker identity",
          facts([
            ["Machine", r.name],
            ["Fingerprint", r.public],
          ]) +
            label(
              "Paste the full public key fingerprint reported by the worker",
              inp("fingerprint", "", "text", true),
              "Confirm this on the worker through a trusted channel. Rotation clears existing grants.",
            ),
          "Approve worker",
          async (v) => {
            await machinesRPC(op, { id, ...v });
            await reload();
          },
        );
      }
      if (op === "group")
        return kbForm(
          "Group policy",
          label("Name", inp("name", g?.name, "text", true)) + fields(g?.ceiling),
          "Save group",
          async (v, f) => {
            await machinesRPC(op, { id, name: v.name, operations: f.getAll("operations") });
            await reload();
          },
        );
      if (op === "members")
        return modal(
          g.name,
          resultView(
            h.machines
              .filter((x) => x.group_id === id)
              .map((x) => ({ name: x.label, reported: x.caps.tools, permitted: x.usable })),
          ),
        );
      if (op === "configure")
        return kbForm(
          "Worker configuration",
          label("Display name", inp("name", m.label, "text", true)) +
            label("Role", sel("role", h.roles, m.role)) +
            label("Group", kbSelect("group", h.groups, m.group_id, "No group")) +
            label(
              "Heartbeat interval in seconds",
              inp("heartbeat", m.heartbeat, "number"),
              "1 to 60. This is a sample interval.",
            ),
          "Save configuration",
          async (v) => {
            await machinesRPC(op, { id, ...v });
            await reload();
          },
        );
      if (op === "grant") {
        const projects = global ? (await api("project_list")).filter((a) => !a.archived) : [];
        const principals = [
          { id: "operator", name: "Operator" },
          ...(await agentRPC("list")).agents.map((a) => ({
            id: a.id,
            name: a.config.name + " · " + a.id,
          })),
        ];
        const f = kbForm(
          "Machine permissions",
          facts([
            ["Machine", m.label],
            ["Current scope", scopeLabel()],
          ]) +
            (global ? label("Scope", kbSelect("project", projects, "", "Global")) : "") +
            label("Principal", kbSelect("principal", principals)) +
            "<div data-grants></div><p>Replace only this principal’s grants. The worker must also authorize each operation locally. File checksums require a mapped project.</p>",
          "Save permissions",
          async (v, data) => {
            await machinesRPC(op, {
              id,
              project: v.project,
              principal: v.principal,
              operations: data.getAll("operations"),
            });
            await reload();
          },
        );
        function display() {
          const pid = f.elements.project?.value || state.project?.id || "";
          $("[data-grants]", f).innerHTML = fields(
            m.grants
              .filter((x) => x.principal === f.elements.principal.value && x.project === pid)
              .map((x) => x.operation),
          );
        }
        f.elements.principal.onchange = display;
        if (global) f.elements.project.onchange = display;
        return display();
      }
      if (op === "run") {
        const box = modal(
          "Remote operation",
          "<form>" +
            facts([
              ["Worker", m.label],
              ["Machine ID", id],
              ["Workspace", scopeLabel()],
            ]) +
            label("Registered tool", sel("operation", m.usable)) +
            label(
              "Resource",
              inp("resource"),
              "Leave blank for system information. Use a relative file, a short non-sensitive label or 1–30 seconds.",
            ) +
            label(
              "Optional workflow",
              inp("workflow"),
              "Use a matching single-step literal workflow only.",
            ) +
            actions('<button class="primary">Request review</button>') +
            "</form>",
        );
        const form = $("form", box);
        form.onsubmit = async (event) => {
          event.preventDefault();
          const args = { ...dataOf(form), machine: id };
          openPage("Remote Worker Monitor");
          try {
            const result = await api("run", { id: "remote.run", args });
            if (current === "Remote Worker Monitor") modal("Worker result", resultView(result));
          } catch (err) {
            modal("Remote operation", errorBox(err));
          }
        };
        return;
      }
      if (["show", "logs", "evidence"].includes(op))
        return modal(
          op === "logs" ? "Machine activity" : "Execution and machine details",
          resultView(await machinesRPC(op === "evidence" ? "run" : op, { id })),
        );
      if (
        [
          "revoke",
          "remove",
          "disable",
          "stop",
          "cancel",
          "reject",
          "withdraw",
          "disconnect",
        ].includes(op) &&
        !(await ask(
          "Confirm " + op,
          "Apply " +
            op +
            " to " +
            (m?.label || id || "this listener") +
            "? Already delivered work may continue. Worker files remain unchanged.",
        ))
      )
        return;
      await machinesRPC(op, { id });
      await reload();
    }
    p.onclick = async (event) => {
      const button = event.target.closest("[data-machine]");
      if (!button) return;
      button.disabled = true;
      try {
        await change(button.dataset.machine, button.dataset.id);
      } catch (err) {
        modal("Machine Manager", errorBox(err));
      } finally {
        button.disabled = false;
      }
    };
    if (!manager) {
      const refresh = async () => {
        if (activePage !== p) return;
        if (!$("#dialog").open && !p.matches(":focus-within")) {
          try {
            await reload();
          } catch (err) {
            status(err.message);
          }
        }
        setTimeout(refresh, 2000);
      };
      setTimeout(refresh, 2000);
    }
  } catch (err) {
    setPage(p, title + errorBox(err));
  }
}
