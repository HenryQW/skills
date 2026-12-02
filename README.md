# 🛠️ Skills

Composable, agent-run workflows for taking repository work from first look to merge-ready pull request.

Use one skill for a focused job, or connect them as a guarded harness: each skill owns one stage, passes verified state forward, and stops when another skill should take over.

## 📦 Installation

```bash
npx skills add HenryQW/skills
```

`git-commit`, `git-pr`, and `update-from-main` now ship with [`@henryqw/pi-pr`](https://github.com/HenryQW/pi-harness/tree/main/extensions/pi-pr), not this repository. After version `9.1.0` is published, install the package:

```bash
pi install npm:@henryqw/pi-pr
```

Reload Pi and confirm `pi_git_commit` and `pi_git_pr` are available. Then remove only old standalone copies of these three skills. Reload Pi again and confirm the skills come from the installed package. Source removal does not remove installed copies. Preserve all other skills and configuration.

## ⚙️ Requirements

- GitHub workflows require authenticated `gh`.
- `op` requires the 1Password CLI 2.x signed in through the desktop app or a service account.
- `miniflux` requires Python 3 and an instance URL with configured API-key or Basic authentication.

## 🧭 How the harness works

Choose the smallest entry point that matches the work. Skills can run alone; the arrows below show their explicit handoffs when they run together.

### Ⓜ️🅰️❎ Automation

1. `issue-blueprint` turns a rough idea, feature, or bug into an issue graph.
1. Approve or revise the plan.
1. `shipyard` handles the rest while you sip coffee.
1. Review and approve the PR.

### Granular Routing

- One actionable issue: `issue-workbench #<issue>`
- A repository audit: `repo-surveyor`; add issue planning only when you want a handoff to `issue-blueprint`
- A basic GitHub pull request in Pi: the packaged `git-pr` skill in `@henryqw/pi-pr`; workflow-managed branch: `pr-launchpad`
- A pull request blocked by checks: `ci-repairbay`; selected review repair: `review-repairbay`; full review sweep: `pr-comment-sweep`

```mermaid
flowchart TD
  request["What needs doing?"] --> context{"Need project context?"}
  context -->|Yes| load["agent-memory load"]
  context -->|No| route{"Choose the smallest route"}
  load --> route
  route -->|Audit a repository| survey["repo-surveyor"]
  survey -->|Planning explicitly requested| blueprint["issue-blueprint"]
  route -->|Plan multiple issues| blueprint
  blueprint -->|Approved and published parent| shipyard["shipyard"]
  route -->|Implement one issue| workbench["issue-workbench"]
  shipyard -->|Launch frozen child wave| workbench
  workbench --> checkpoint["review-checkpoint"]
  checkpoint --> owner{"Who owns integration?"}
  owner -->|Standalone branch| launch["pr-launchpad"]
  owner -->|Shipyard child handoff| shipyard
  shipyard -->|Integrated exact head passes| launch
  route -->|Publish current branch| launch
  route -->|Repair an existing PR| health
  launch --> health
  health{"PR healthy?"} -->|CI failing| ci["ci-repairbay"]
  ci --> health
  health -->|Review feedback| repair["review-repairbay"]
  route -->|Sweep all PR feedback| sweep["pr-comment-sweep"]
  sweep --> health
  repair --> health
  health -->|Yes| done["Merge-ready"]
  done -->|Durable decisions or guidance| distill["agent-memory distill"]
```

When skills are nested, the outer workflow stays in charge. `shipyard` launches child work, ingests their handoffs, batches integration, and delegates PR repair without giving up ownership.

## 🤖 Meet the skills

### 🚀 Workflow skills

#### [🕒 `autonomous-run`](autonomous-run/)

Runs unattended work against observable acceptance checks and verifies published GitHub stacks for the handoff.

#### [🧯 `ci-repairbay`](ci-repairbay/)

Diagnoses failing GitHub Actions checks and applies the smallest scoped fix only when explicitly requested.

#### [🤝 `delegated-development`](delegated-development/)

Orchestrates bounded implementer/reviewer subagent pairs in isolated worktrees, producing a validated local handoff without publication authorization or one validated pull request per independent unit when explicitly authorized.

#### [🗺️ `issue-blueprint`](issue-blueprint/)

Builds a dependency-aware issue graph and publishes it only after approval of the exact plan.

#### [🔧 `issue-workbench`](issue-workbench/)

Implements one issue, runs a native subagent review, then publishes a PR or returns a verified `shipyard` handoff.

#### [🗣️ `pr-comment-sweep`](pr-comment-sweep/)

Sweeps PR feedback with full initial context, delta-only refetches, compact resume state, and safe batched resolution.

#### [🚀 `pr-launchpad`](pr-launchpad/)

Publishes the inspected branch, reusing HEAD-bound validation and one matching PR when safe.

#### [🔭 `repo-surveyor`](repo-surveyor/)

Produces a clear, read-only, evidence-backed HTML maintainability report and optionally hands findings to `issue-blueprint`.

#### [🛡️ `review-checkpoint`](review-checkpoint/)

Reviews one named local branch head through a native read-only subagent and returns pass or blockers.

#### [🩹 `review-repairbay`](review-repairbay/)

Fixes selected review feedback with focused validation or clears actionable threads when explicitly authorized.

#### [🚢 `shipyard`](shipyard/)

Runs an approved issue graph through subagent-reviewed child branches, frozen waves, one final parent review, and one repairable PR.

### 🧰 Supporting skills

#### [🌐 `agent-aeo`](agent-aeo/)

Adds or audits shared discovery, Markdown, and plain-text routes for public website content.

#### [🧠 `agent-memory`](agent-memory/)

Loads confirmed project context, preserves candidates across resumable work, and writes approved decisions and guidance directly to Obsidian; see the [setup guide](agent-memory/references/setup.md).

#### [🔎 `beanquery`](beanquery/)

Runs quick read-only BQL queries against existing Beancount ledgers.

#### [📖 `gh`](gh/)

Provides compact GitHub CLI 2.100.0 (2026-09-03) command references with inline options and details or examples loaded only when needed.

#### [📝 `living-docs`](living-docs/)

Keeps specifications, implementation briefs, and decisions current as a project changes. The `living-docs/` directory in this repository is the source for Magpie installations. Submit skill changes here.

#### [🍎 `macos-app`](macos-app/)

Guides native macOS app development, helper installation, signing, releases, and updates.

#### [📰 `miniflux`](miniflux/)

Covers the complete native Miniflux API with resource-specific references and a deterministic request helper that requires configured remote authentication.

#### [🖼️ `og-image`](og-image/)

Generates restrained branded Open Graph PNGs from existing identity and product assets.

#### [🔐 `op`](op/)

Covers safe 1Password CLI reads, edits, tags, vault moves, and verified bulk updates without writing secrets to disk.

#### [✏️ `pencil-to-figma-migration`](pencil-to-figma-migration/)

Migrates Pencil design sources and repository workflows to verified Figma files through Figwright.

#### [✂️ `skill-optimizer`](skill-optimizer/)

Finds evidenced waste in an existing skill, applies the smallest root-cause fix, and verifies representative behavior.

## 🔗 Repository links

- [pi-harness](https://github.com/HenryQW/pi-harness) — Pi extensions and the first-party [pi-extension-workbench skill](https://github.com/HenryQW/pi-harness/tree/main/.agents/skills/pi-extension-workbench).
- [skills](https://github.com/HenryQW/skills) — This repository's reusable agent workflows and supporting skills.

## 📄 License

Apache License 2.0.
See [LICENSE](LICENSE).
