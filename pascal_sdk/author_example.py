"""Run as python -m pascal_sdk.author_example from an installed SDK."""

from pathlib import Path

from pascal_sdk import Plugin, canonical


def example():
    return (
        Plugin(
            "release-helper",
            "Release helper",
            "Automation",
            "Example developer",
            config={"prefix": "release/"},
            description="Generate consistent release branch names.",
        )
        .node(
            "branch",
            "Release branch",
            [{"op": "slug"}, {"op": "prefix", "setting": "prefix"}],
        )
        .on("execute", "Branch name generated.")
        .panel("Release helper", "Enter a release title.", "branch", "Development")
    )


if __name__ == "__main__":
    plugin = example()
    assert plugin.run("branch", "Patch One") == "release/patch-one"
    with Path("release-helper.pascal.json").open("xb") as f:
        f.write(canonical(plugin.build()))
    print("Wrote release-helper.pascal.json")
