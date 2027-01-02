# Deployment

How this toolkit reaches the three places it needs to be. Verified against the Claude Code docs (2026-12-24).

## The three goals

1. My own machines (Mac + Windows).
2. One collaborator.
3. **Cloud / web sessions** (claude.ai/code) that only have a GitHub repo checked out — no access to my local machine or `~/.claude`.

## The key fact

A plugin marketplace is **per-machine**: `/plugin marketplace add` writes to `~/.claude/plugins/known_marketplaces.json`, which does **not** sync across machines and is **not** visible to a cloud session.

What a cloud session loads is the repo's committed **`.claude/skills/<name>/SKILL.md`** — auto-discovered on every surface (CLI, desktop, cloud) with **no install and no network call**. That, not the marketplace, is what puts skills into cloud sessions.

So the toolkit ships two ways:

| Goal | Mechanism |
|---|---|
| My machines | `/plugin marketplace add lars-hh/lars-cc-skills` + `/plugin install` (once per machine) |
| A collaborator | Same — they add the public marketplace once |
| Cloud sessions | Committed `.claude/skills/` in the target repo, put there by `scripts/sync-skills.sh` |

## Per-machine (marketplace)

```bash
/plugin marketplace add lars-hh/lars-cc-skills
/plugin install spike@lars-cc-skills
```

Repeat once on each machine; a plugin installed at user scope is there in every repo on it. A **new** skill has to be installed once per machine, updates then arrive by themselves (next section). A collaborator does the same against the public repo — that is all they need.

## Automatic updates

Merging to `main` is the release. Two parts bring it to a machine, both in the user `settings.json` (every Claude profile has its own):

1. **Terminal sessions:** `"autoUpdate": true` on the marketplace under `extraKnownMarketplaces`. Third-party marketplaces are off by default. If `DISABLE_AUTOUPDATER=1` is set, `FORCE_AUTOUPDATE_PLUGINS=1` is needed as well; it applies to every marketplace with auto-update on.
2. **SDK sessions (T3 Code, `claude -p`):** they never run that update, so a `SessionStart` hook runs `scripts/update-plugins.sh` from the marketplace clone, at most every 30 minutes. It returns at once and works in the background:

```json
{
  "type": "command",
  "command": "bash \"$HOME/.claude/plugins/marketplaces/lars-cc-skills/scripts/update-plugins.sh\""
}
```

A new version loads in the next session; an open one keeps its version until `/reload-plugins`. The last run is logged in `~/.claude/plugins/.lars-cc-skills-update.log`; if it failed, the next session says so. A skill removed from this repo has to be uninstalled on each machine, otherwise every run reports a failure.

**Has a release arrived?** `version` of the plugin in `plugins/installed_plugins.json` of the profile is the first 12 characters of the commit on `main`, and the folder `plugins/cache/lars-cc-skills/<plugin>/<version>/` holds its files. A machine whose `settings.json` lacks the hook above stays at its old version in SDK sessions; `scripts/update-plugins.sh` can be run there by hand (with `CLAUDE_CONFIG_DIR` set for a profile other than `~/.claude`).

**Taking a release back:** revert its commit on `main` with a pull request. The machines then fetch the old state the same way, again at most every 30 minutes. A skill the release added has to be uninstalled on each machine, one it removed installed again. Not tried yet.

## Codex

Codex reads `~/.codex/skills/` (one folder per profile). Link the skill to the marketplace clone, never copy it; it then moves along with every update:

```bash
ln -s ~/.claude/plugins/marketplaces/lars-cc-skills/skills/compass ~/.codex/skills/compass
```

By default Codex shows the model only the names of the skills, not their descriptions, and then picks by name (seen 2026-12-27, codex-cli 0.179.0: `catch-up` instead of `captain`). Switch that off in `config.toml` of each profile:

```toml
[features]
omit_skill_descriptions = false
```

Linking works for `captain` too, since 0.5.0: Codex does not fill in `CLAUDE_SKILL_DIR`, and the skill says what to put there instead.

## Per-repo (for cloud sessions)

A copy does not follow the automatic updates above. `compass` is kept up to date by Renovate (next section); any other skill stays at its version until it is synced again:

```bash
scripts/sync-skills.sh /path/to/repo         # copy all skills into .claude/skills/
scripts/sync-skills.sh /path/to/repo spike   # or a named subset
```

Then commit `.claude/skills/` in that repo. Every cloud session on that repo now has the skills, with nothing to install.

`taches-toolkit` is a command/agent bundle, not a plain skill — it travels via the marketplace, not `.claude/skills/`.

## Copies of compass: Renovate

Some repos carry a copy of `compass`. Each pins a tag of this repo, and Renovate opens a PR on Monday morning when there is a newer one:

1. A change under `skills/compass/` on `main` gets the next tag `compass-vN` (`.github/workflows/tag-compass.yml`). Changes to other skills cause no PRs.
2. `.claude/vendir.yml` in the repo names the source and the tag, `vendir.lock.yml` next to it records the commit. If the copy is under `.agents/`, both files are there.
3. `.github/renovate.json` extends the preset [`renovate/compass.json`](../renovate/compass.json). In repos where a push to `main` deploys, it adds `[skip ci]` to the commit and PR title, so merging the PR starts no deploy.

The Renovate app has to be installed for the repo. Never edit such a copy by hand: `vendir sync` replaces the whole folder. By hand it is `cd .claude && vendir sync` after changing the tag.

## Keeping it alive

Two habits, not a heavy process:

- **Propagate:** after changing a skill other than `compass`, re-run `sync-skills.sh` for the repos that use it, and commit their `.claude/skills/`.
- **Learn:** when real use surfaces something, append one dated line to `docs/skill-learnings.md`. That file travels with the repo to every clone and cloud session.

## Why cloud sessions need the copy

An Anthropic-hosted cloud session does not add the marketplaces a repo declares under `extraKnownMarketplaces` ([docs](https://code.claude.com/docs/en/cloud-environments), checked 2026-12-24). Committed `.claude/skills/` stays the way there.
