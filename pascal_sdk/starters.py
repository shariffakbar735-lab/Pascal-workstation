"""Working examples used in the SDK and the offline repository."""

from . import Plugin


def starters():
    def create(identifier, name, category, description, **extras):
        return Plugin(
            identifier,
            name,
            category,
            "PASCAL",
            description=description,
            documentation=description,
            changelog="Initial SDK v1 release.",
            **extras,
        )

    return {
        "Basic": create(
            "clean-lines",
            "Clean lines",
            "General",
            "Trim input and remove duplicate lines.",
        )
        .tool("clean", "Remove duplicates", steps=[{"op": "trim"}, {"op": "unique"}])
        .on("enable", "Ready to clean lines.")
        .on("execute", "Cleaned a document.")
        .build(),
        "Custom tool": create(
            "release-label",
            "Release label",
            "General",
            "Turn a title into a configurable release label.",
            config={"prefix": "release-"},
        )
        .tool(
            "label",
            "Make label",
            steps=[{"op": "slug"}, {"op": "prefix", "setting": "prefix"}],
            remember=True,
        )
        .build(),
        "Custom agent": create(
            "list-editor",
            "List editor",
            "AI",
            "Grant the list tool in Agent Manager before assigning work.",
        )
        .tool(
            "sort",
            "Sort unique lines",
            steps=[{"op": "unique"}, {"op": "sort"}],
            agent=True,
        )
        .agent(
            "List editor",
            "Clean duplicate entries and sort the supplied lines.",
            ["sort"],
        )
        .build(),
        "Provider": create(
            "openrouter-adapter",
            "OpenRouter text adapter",
            "AI",
            "Demonstrates an OpenAI-compatible catalog and chat adapter. Supply a separate key in Provider Setup Center.",
        )
        .provider("https://openrouter.ai/api/v1")
        .build(),
        "Workflow node": create(
            "branch-name",
            "Branch name",
            "Automation",
            "Create a feature branch name from Studio input. The hourly timer is optional.",
        )
        .node(
            "branch",
            "Make branch name",
            [{"op": "slug"}, {"op": "prefix", "value": "feature/"}],
        )
        .trigger("Hourly", 3600)
        .build(),
        "API integration": create(
            "github-status",
            "GitHub service status",
            "General",
            "Read the public GitHub service status JSON.",
        )
        .tool(
            "status",
            "Read GitHub status",
            "api.get",
            url="https://www.githubstatus.com/api/v2/status.json",
        )
        .build(),
        "Development tool": create(
            "json-normalizer",
            "JSON normalizer",
            "Development",
            "Sort object keys and compact a JSON document.",
        )
        .tool("normalize", "Normalize JSON", steps=[{"op": "json"}])
        .panel(
            "Normalize JSON",
            "Paste JSON into the tool to compare payloads.",
            "normalize",
            "Development",
        )
        .build(),
        "Network diagnostic": create(
            "subnet-info",
            "Subnet calculator",
            "Network",
            "Inspect an IPv4 or IPv6 network locally.",
        )
        .tool("calculate", "Calculate subnet", "lab.subnet")
        .build(),
        "Security tool": create(
            "digest-note",
            "Digest note",
            "Security",
            "Calculate a SHA-256 digest of supplied text.",
        )
        .tool(
            "fingerprint",
            "Digest text",
            steps=[{"op": "sha256"}, {"op": "prefix", "value": "sha256:"}],
        )
        .build(),
        "Workspace panel": create(
            "document-stats",
            "Document statistics",
            "Interface",
            "Count lines of a text document.",
        )
        .tool("lines", "Count lines", steps=[{"op": "lines"}])
        .panel("Line count", "Count lines without opening a file.", "lines")
        .build(),
        "Knowledge connector": create(
            "library-search",
            "Library search",
            "General",
            "Search only the knowledge visible in this scope.",
        )
        .tool("search", "Search library", "knowledge.search")
        .panel(
            "Library search",
            "Use an authorized knowledge collection.",
            "search",
            "Knowledge",
        )
        .build(),
        "Infrastructure": create(
            "host-summary",
            "Host summary",
            "Infrastructure",
            "Inspect the local workstation through the system service.",
        )
        .tool("host", "Read system information", "system.info")
        .panel("Host summary", "Inspect the current machine.", "host", "Containers")
        .build(),
    }
