"use strict";
// Each topic has a stable workspace destination. Text is shipped inside the desktop bundle.
const helpTopics = [
  [
    "Getting started",
    "Welcome to PASCAL",
    "Command Center",
    "PASCAL brings projects, local tools and supervised automation into one workstation.",
    "Extract the whole portable ZIP into a new writable folder. Open PASCAL Workstation.exe inside PASCAL.|Choose your experience and interface, or use defaults. Continue without an AI account.|Use the left tree or Ctrl+K to find a workspace. File lets you revisit first-launch setup.",
    "The Command Center shows local system information and recent activity. If launch fails, check that _internal is beside the executable.",
  ],
  [
    "Getting started",
    "Try a tool without AI",
    "Cryptography",
    "Make a checksum to recognize the same text later.",
    "Open Hash generator from Command Center.|Enter PASCAL and keep SHA-256. Select Run tool.|Change one letter and run it again.",
    "The first digest starts with 541c11e447ad. The second will differ. The calculator, scripts and many project tools also work offline.",
  ],
  [
    "Getting started",
    "Connect AI and get a key",
    "AI Provider Setup Center",
    "A key authorizes usage on your account. PASCAL never pays the provider.",
    "Choose OpenRouter, Groq or another service. Use Get an API key to open the official dashboard and sign in there.|Create a key and paste it only into the masked key field. Test the connection.|For Ollama or LM Studio, start the server with a chat model instead. Test the connection without a cloud key.",
    "A model list should appear. Check pricing and data terms before sending anything. Cancel discards a pasted key.",
  ],
  [
    "Getting started",
    "Select a model",
    "AI Provider Setup Center",
    "Models have different limits and prices, even at one provider.",
    "Choose a text model from Available models. Check the price and capabilities shown.|Choose Save & use for chat. Open AI Assistant and send a short, non-sensitive question.|Assign a separate workflow model if desired. An alternate provider never automatically receives a failed message.",
    "The default is displayed in Connections. If no model is listed, check the account, the server address or a known chat ID in the official dashboard.",
  ],
  [
    "Getting started",
    "Navigate the Command Center",
    "Command Center",
    "The left tree organizes tools. Tabs keep workspaces open.",
    "Use Home for the Command Center and project list. Settings changes the interface and experience without closing your work. Open Development for engineering tools.|Press Ctrl+K and enter IP calculator. Press Enter to open it.|Use the terminal button for the PASCAL command line. To leave it, close the terminal pane.",
    "The current workspace appears in the tab strip. Native shell commands act with your account permissions.",
  ],
  [
    "Development",
    "Create or open a project",
    "Projects",
    "A project gives a local folder a persistent identity and its own settings.",
    "Choose Projects. Enter a name and local directory, then choose Create project. Register existing work only in a folder you control.|Open the project and check its name before accessing files or credentials.|Use Global mode to leave the project.",
    "Project tools now work within the selected folder. A moved or replaced root requires review. Back up files before editing.",
  ],
  [
    "AI and agents",
    "What an agent does",
    "Agent Manager",
    "An agent has instructions and explicitly assigned tools. It may use a model if you configure one.",
    "Choose a built-in role or create a custom agent. Give it a short description, a task and a small tool list.|Keep Tools only for local evidence, or select the connected provider and model. Save the configuration.|Grant only the required tools in this project. Use a limited test first.",
    "A saved agent still needs grants. Model access and edits require separate permission and review. Removing access can stop pending tasks.",
  ],
  [
    "Security",
    "Read an approval",
    "Permissions",
    "An approval permits one displayed action with the displayed arguments.",
    "Check the project, requester, operation and target. Expand inputs or the file diff.|Approve only if every detail is expected. Reject unexpected requests. An expired request needs new review.|Review the execution ledger after an interruption before trying again.",
    "Rejecting prevents that action. Cancelling later may leave external effects. Never approve a prompt you do not understand.",
  ],
  [
    "Automation",
    "Connect workflow nodes",
    "Automation Studio",
    "Build a small graph with a visible result.",
    "Choose Templates and open Format and verify. Select format on the canvas.|Check Run after to make a node wait. Use $start for the result of a connected node named start. Drag a node to move it.|Validate, save and run with hello as input. Confirm the version and expand the last step in Monitor.",
    "Expect HELLO. To run steps in parallel, clear dependencies on independent branches. A condition returns yes or no. Choose the matching branch on the next node.",
  ],
  [
    "AI and agents",
    "Manage connections and costs",
    "AI Providers",
    "A saved connection belongs to the current project or Global mode.",
    "Select a service to view the last list and any reported limits. Test again to refresh it.|Paste a replacement key and save. Disable a connection to stop using it.|Remove the key here and revoke it in the provider dashboard when it is no longer needed.",
    "Free quotas and trial credits can expire. Pricing may exclude additional features. Confirm charges in your account.",
  ],
  [
    "AI and agents",
    "Delegate several tasks",
    "Agent Monitor",
    "Use an objective to coordinate different specialists.",
    "Check the agents and grants in Agent Manager. Open Agent Monitor and create a plan.|Review tasks and dependencies. Use Manual to initiate individual steps or Supervised for ready tasks.|Inspect each result and review conflicting findings before deciding.",
    "An unavailable assignment means the agent, version, project or permissions changed. Never grant unrelated tools to resolve it.",
  ],
  [
    "Development",
    "Open, edit and run code",
    "Development Workbench",
    "Start with a disposable copy of your project.",
    "Open the project from Projects. Use the workbench file tree to select a text file.|Edit the text, check the difference and review the save request.|Select a supported build or test recipe. Confirm the directory, source and toolchain before running.",
    "Inspect output and diagnostics. If a tool is missing, install the required runtime first. Running project code can change files.",
  ],
  [
    "Development",
    "Git and GitHub",
    "Git",
    "Check local work before changing branches or contacting a remote.",
    "Open Git and select the project repository. Run a status inspection.|Review changes before a commit. Use Development Workbench for supported GitHub operations with a project credential.|Check the repository and destination at every network review.",
    "An unavailable Git executable or missing repository requires setup. A remote association alone does not grant account access.",
  ],
  [
    "Development",
    "Testing and debugging",
    "Project checks",
    "Use a small test case with known output.",
    "Open a project and select a supported syntax check or assertion suite.|Inspect failed checks before editing code. Use Development Workbench for supported debug sessions.|Stop a debug session before switching projects.",
    "A syntax pass does not prove behavior. Verify test counts, failures and the selected runtime.",
  ],
  [
    "Development",
    "API and database tools",
    "API Development",
    "Start with read-only requests against a test environment.",
    "Choose the method and exact endpoint. Keep tokens in the project vault.|Inspect the response status. Open Databases to query a disposable database.|Check the target and preview carefully before any write.",
    "Failure to receive a response does not prove a write failed. Inspect server or database state first.",
  ],
  [
    "System and infrastructure",
    "System management",
    "System Information",
    "Read local information before changing the machine.",
    "Open System Information and review system details.|Use Processes for running tasks and Diagnostics to check installed components.",
    "Missing optional programs affect their dependent tools. Do not install anything solely to use unrelated local utilities.",
  ],
  [
    "System and infrastructure",
    "Network Laboratory",
    "Network Laboratory",
    "Observe local interfaces and troubleshoot connectivity.",
    "Choose a local interface or an authorized target.|Start with interface inventory. Review the address and permissions before a network operation.",
    "A timeout can reflect routing or firewall policy. Inspect only networks you are allowed to manage.",
  ],
  [
    "System and infrastructure",
    "Understand vulnerability findings",
    "Security Laboratory",
    "A finding is evidence to investigate. Severity helps prioritize review.",
    "Select authorized project files and run a defensive assessment.|Inspect the finding, affected component and evidence. Verify the installed version before choosing a fix.|Back up, apply a supported update and reassess.",
    "Missing evidence or a clean scan cannot establish that a system is secure. Keep reports private.",
  ],
  [
    "System and infrastructure",
    "Check infrastructure",
    "Infrastructure Workspace",
    "Profiles identify the exact resource and credentials for an inspection.",
    "Choose a profile and start with an inspection. Review the report and target.|Prepare a plan for a change, read the proposed impact and verify the resource again.|Apply only after explicit review. Inspect again to confirm.",
    "If the plan or profile changed, prepare a fresh plan. Do not replay an uncertain change.",
  ],
  [
    "Security",
    "Enroll a remote machine",
    "Machine Manager",
    "Workers receive only specifically authorized operations.",
    "Install the matching worker package on a trusted computer. Follow WORKER-SETUP.md to configure the controller and invitation.|Verify identities at both ends and grant only the required inspection and project mappings.|Use Remote Worker Monitor to review activity and revoke stale access.",
    "A disconnected worker may still have completed a request. Verify its outcome before repeating it.",
  ],
  [
    "Security",
    "Keep credentials isolated",
    "Projects",
    "Project and Global credentials have separate scopes.",
    "Check the active project. Store a bearer token with the exact HTTPS origin under Studio, Variables & Secrets.|Use the saved reference on an API node. Never type keys into variables, prompts, code or exports.|Forget the reference and revoke the token at the service when finished.",
    "Missing grants or a different origin prevent reuse. Protect your data folder and its backups.",
  ],
  [
    "Automation",
    "Generate a reviewed draft",
    "Automation Studio",
    "A model can propose nodes from your description and configured assignments.",
    "Choose a workflow model and grant only the tools you need. Open Workflow Home.|Describe a task such as uppercase my input and calculate its SHA-256 hash. Review the outbound request.|Check every generated node and its inputs. Save and run only after validation.",
    "An unsupported assignment is rejected. Shorten the request or start with a template. Never include credentials.",
  ],
  [
    "Automation",
    "Schedules and event triggers",
    "Automation Studio",
    "A trigger uses a specific saved local version.",
    "Choose Schedules and select an interval of at least 60 seconds. Alternatively choose Event Triggers and an existing project file.|Keep PASCAL open. Check History for the new run and Monitor for approval requests.|Remove a trigger when no longer needed. Create a new one for a different version.",
    "File checks use size and modification time. Rapid changes can merge. Missed occurrences are not replayed.",
  ],
  [
    "Automation",
    "Debug and recover a workflow",
    "Automation Studio",
    "Check status before resubmitting.",
    "Select Step through for a saved local version. Start each ready step and inspect its inputs and output.|Use Monitor to pause new work or cancel. Review execution IDs and task attempts.|For Durable, check the original port and reconcile an unknown submission from History. Inspect failed steps before retrying.",
    "A lost response does not mean failure. Never start another external change until the first outcome is verified.",
  ],
  [
    "Troubleshooting",
    "Key rejected or model unavailable",
    "AI Provider Setup Center",
    "Connection tests read a model list. Some services limit generation separately.",
    "For HTTP 401 or 403 verify the service, project and active key. Replace revoked keys.|For 404 check the URL and exact model ID. For 429 wait for a quota reset.|Check billing before choosing a paid alternative. For local servers confirm the port and loaded model.",
    "A successful listing cannot guarantee access to every returned model. Manual IDs remain unverified.",
  ],
  [
    "Troubleshooting",
    "Execution failed or interrupted",
    "Execution History",
    "A stopped process can leave files or remote changes behind.",
    "Open the run and its children. Check the last confirmed result and pending approvals.|Verify the external resource. Reconcile uncertain effects only with evidence.|Use retry only after checking it is safe. For a blocked step fix its prerequisite first.",
    "If permission was revoked, request fresh review. Keep the execution ID for follow-up.",
  ],
  [
    "Troubleshooting",
    "Remote machine offline",
    "Remote Worker Monitor",
    "An online worker needs a trusted controller and compatible tool grants.",
    "Check the controller address and machine identity in Machine Manager.|Verify the worker is running and can reach the controller. Check project mapping and grants.|If trust changed, revoke and enroll again through the normal setup flow.",
    "Never disable certificate validation. Check the last confirmed operation before submitting again.",
  ],
];
function contextHelp(name) {
  const i = helpTopics.findIndex((t) => t[2] === name);
  return i < 0 || name === "Command Center"
    ? ""
    : btn("Help", "context-help", 'data-name="' + i + '"');
}
function showHelp(i) {
  pages.delete("Getting Started Center");
  openPage("Getting Started Center");
  guidePage(activePage, Number(i));
}
function guidePage(p, index = 0) {
  setPage(
    p,
    heading("Getting Started Center", "PASCAL · Phase 11 · Offline handbook and guided tour") +
      panel(
        "Find an answer",
        "search",
        '<div class="pad">' +
          label("Search the handbook", inp("search")) +
          '<div class="st-guide"><nav></nav><div data-topic></div></div></div>',
      ),
  );
  const list = $("nav", p),
    body = $("[data-topic]", p);
  function select(i) {
    index = i;
    const [group, title, page, why, steps, expected] = helpTopics[i];
    body.innerHTML = `<p class="muted">${esc(group)} ${i < 9 ? " · Tour " + (i + 1) + " of 9" : ""}</p><h2>${esc(title)}</h2><p>${esc(why)}</p><ol>${steps
      .split("|")
      .map((x) => "<li>" + esc(x) + "</li>")
      .join(
        "",
      )}</ol><div class="notice">${esc(expected)}</div><div class="actions">${goBtn(page, "Open " + esc(page))}${i > 0 ? "<button data-prev>Back</button>" : ""}${i < 8 ? '<button data-next class="primary">Next topic</button>' : goBtn("Command Center", "Finish tour")}</div>`;
    bind(body, "[data-prev]", () => select(i - 1));
    bind(body, "[data-next]", () => select(i + 1));
    $$("button", list).forEach((b) => b.classList.toggle("primary", +b.dataset.index === index));
  }
  function filter(value) {
    const groups = [...new Set(helpTopics.map((t) => t[0]))];
    list.innerHTML = groups
      .map((g) => {
        const html = helpTopics
          .map((t, i) =>
            t[0] === g && t.join(" ").toLowerCase().includes(value.toLowerCase())
              ? `<button data-index="${i}">${esc(t[1])}</button>`
              : "",
          )
          .join("");
        return html ? "<h3>" + esc(g) + "</h3>" + html : "";
      })
      .join("");
    $$("button", list).forEach((b) => (b.onclick = () => select(+b.dataset.index)));
    const first = $("button", list);
    if (first) select(value ? +first.dataset.index : index);
    else body.textContent = "No matching topic. Try a shorter term.";
  }
  $("[name=search]", p).oninput = (e) => filter(e.target.value);
  filter("");
}
