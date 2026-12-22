# 24 Website and Deployment

[Handbook](README.md) · [Previous](23-BUILD-PACKAGING-AND-RELEASE.md) · [Next](25-ENGINEERING-DECISION-REGISTER.md)

[SOURCE VERIFIED] This checkout has a static Python-built portal. The generator composes HTML from pages, guides and release metadata. site.css supplies workstation styling. site.js handles interaction, platform tabs, hash navigation and copying. Assets and downloads are file copies. No PASCAL database, desktop session or account is required for an ordinary download. [website/build.py L72](../../website/build.py#L72) [website/pages.py](../../website/pages.py) [website/guides.py](../../website/guides.py) [website/site.css](../../website/site.css) [website/site.js](../../website/site.js).

### Edit and preview

Change only the source asset, guide or generator in a development copy. Build after verifying release pins. The generator replaces website/dist after checks. Preview over loopback, run the local verifier, then inspect broken links, keyboard navigation, narrow screens and file hashes. Check Classic screenshots against the intended interface. An unreferenced asset can survive a careless copy to publish. Compare the entire staged tree and review deletions separately. [website/build.py L343](../../website/build.py#L343) [website/tools/verify.py](../../website/tools/verify.py) [website/tools/capture.py](../../website/tools/capture.py).

### Hosting and rollback

[DOCUMENTED] The recorded Pages source was main at the root of the separate publication checkout, HTTPS enabled. The stable address recorded was [the public workstation site](https://shariffakbar735-lab.github.io/pascal-website/). The later Classic image update changed 14 PNGs. See [website/DEPLOYMENT.md](../../website/DEPLOYMENT.md). No editable Actions workflow was found in the inventory. The Pages build record is distinct from a tested desktop CI pipeline.

[INFERRED] Review the release and generated tree, commit only the approved output in website/publish, push only with publication authority and check the deployed revision before troubleshooting cache. Revert with a reviewed new commit containing known-good files. Avoid rewriting history. No publication was performed here.

### GitHub download distinction

[SOURCE VERIFIED] website/release.json has null repository and tag. The site can host direct downloads without a GitHub Releases asset. The guide asks the user to verify a published owner, repository, tag and filenames first. github_check replaces the external download with a fixture. [website/pages.py L23](../../website/pages.py#L23) [website/tools/github_check.py L58](../../website/tools/github_check.py#L58).


[INFERRED] Adapted from the portal’s conditional GitHub CLI sequence. It changes local sign-in state and downloads files. Stop if the release cannot be independently established. Use the direct website files in that case. The public website repository is not evidence of a desktop source release.

```powershell
gh --version
gh auth login --hostname github.com --web
gh repo list shariffakbar735-lab --visibility public --limit 100
$repo = Read-Host 'Verified owner/repository'
gh release list --repo $repo
$tag = Read-Host 'Verified release tag'
gh release view $tag --repo $repo
if ($LASTEXITCODE) { throw 'Release unavailable' }
$dest = Join-Path $env:TEMP ('pascal-download-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $dest
gh release download $tag --repo $repo --pattern 'PASCAL-Windows-x64.zip' --dir $dest
if ($LASTEXITCODE) { throw 'Download failed' }
Get-FileHash -Algorithm SHA256 (Join-Path $dest 'PASCAL-Windows-x64.zip')
```

[INFERRED] This adaptation chooses a fresh destination. For setup use the distinct setup filename in both final commands. Compare with the approved hash before launching. A release listing alone is insufficient.


## Walkthrough 18 · Serve a public download

[INFERRED] Reconstructed path through the local builder and documented hosting arrangement. [Diagram source](diagrams/website-download.mmd)

```mermaid
sequenceDiagram
    autonumber
    Maintainer->>Builder: Build from release metadata
    Builder->>Site: Copy artifacts and emit links
    Site->>Pages: Publish the reviewed tree
    Visitor->>Pages: Select a Windows package
    Pages->>Visitor: Receive bytes and verify
```

1. **Build from release metadata**. Check platform status, filenames and each digest before replacing output. [website/build.py L343](../../website/build.py#L343)
2. **Copy artifacts and emit links**. Generate downloads and checksums beside static pages. Inconsistent inputs raise an error. [website/build.py L367](../../website/build.py#L367)
3. **Publish the reviewed tree**. The recorded deployment serves the publication branch. Only authorized publication changes the public bytes. [website/DEPLOYMENT.md L13](../../website/DEPLOYMENT.md#L13)
4. **Select a Windows package**. Static links distinguish installer, portable and worker. Unsupported desktop platforms do not have enabled package entries. [website/build.py L224](../../website/build.py#L224)
5. **Receive bytes and verify**. A successful request proves delivery only. Compare the trusted checksum, check policy and run installer or extract ZIP separately. No server-side profile is created. [website/release.json](../../website/release.json)


## Tutorial, styling and responsive maintenance

[SOURCE VERIFIED] The Guide dataclass and order of GUIDES drive guide metadata and the directory. howto renders the tutorial and anchor navigation. Static slug.html links resolve relative to the site directory. CSS uses local Geist and Mono faces with a separate token set. Top and left highlights with bottom and right shade produce a raised border. Inset swaps that order. Width overrides include 1200, 1030, 850, 565 and 380 pixels plus reduced motion. See [website/build.py L165](../../website/build.py#L165), [website/build.py L116](../../website/build.py#L116), [website/site.css L353](../../website/site.css#L353) and [website/site.css L1018](../../website/site.css#L1018).

[INFERRED] To add a guide copy the structure of a neighbouring Guide instance into a new safe slug, fill every field, supply a matching approved image and alt text where referenced, render the directory, follow the new relative links from both desktop and small-screen menus, verify image dimensions and confirm screenshot data contains no profile details. For a link change update the manifest and source artifact together. Do not hand-edit generated pages.


[website/guides.py L6-L16](../../website/guides.py#L6-L16)

```python
@dataclass
class Guide:
    title: str
    summary: str
    location: str
    task: str
    needs: str
    steps: list
    result: str
    problems: str
    permissions: str
```

[website/site.css L17-L40](../../website/site.css#L17-L40)

```css
:root {
  /* Same surface colours and edge directions as PASCAL Classic. */
  --desk: #d4d2cc;
  --face: #e5e3dc;
  --paper: #fafaf7;
  --ink: #20242a;
  --navy: #233c6a;
  --accent: #344f82;
  --blue: #253f76;
  --body: #393d43;
  --muted: #50555c;
  --line: #b2b3af;
  --edge: #8d918f;
  --tint: #dbdad4;
  --wash: #e4eaf2;
  --hi: #fff;
  --shade: #747873;
  --raised: var(--hi) var(--shade) var(--shade) var(--hi);
  --inset: var(--shade) var(--hi) var(--hi) var(--shade);
  --bevel: inset -1px -1px #b8bab5;
  --groove: inset 1px 1px #b8bab5;
  --width: 1300px;
  --header: 62px;
}
```

---

[Handbook](README.md) · [Previous](23-BUILD-PACKAGING-AND-RELEASE.md) · [Next](25-ENGINEERING-DECISION-REGISTER.md)
