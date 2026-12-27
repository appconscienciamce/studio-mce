# Releasing the engine for the Studio MCE plugin

The plugin installs a **pinned** engine archive from a GitHub Release of this public repository. Pinned today: `engine-v1.1.1` (plugin 0.2.0), set by MCE after its security review on 2026-12-27. A pin that is not a real tag and sha256 makes the plugin refuse to install.

## One-time setup: enable the workflows

The workflow files live in `tools/github-workflows/` because the account that opened the PR could not push files under `.github/workflows/` (GitHub requires the `workflow` scope). Someone with that permission copies them once:

- `tools/github-workflows/engine-release.yml` to `.github/workflows/engine-release.yml` (builds and publishes the release on tags `engine-v*`).
- The job in `tools/github-workflows/ci-plugin-job.yml` into `.github/workflows/ci.yml` (runs `tests/plugin` on every PR).

## Steps

1. Make sure `entrega/editor-mce-actual/` is what you want to ship and the checks are green. Do not release before PD-01 (written license from the engine's author) is signed if the release would be handed to students.
2. Optional, locally: `python tools/build-engine-archive.py --tag engine-v0.1.0 --out dist` and note the sha256 it prints.
3. Create and push the tag (this is the only trigger):
   `git tag engine-v0.1.0 <commit>` then `git push origin engine-v0.1.0`.
4. The `engine-release` workflow builds the archive twice (must be byte-identical), and attaches `studio-engine-v0.1.0.tar.gz` and its `.sha256` to a GitHub Release.
5. Compare the sha256 on the release with the local one from step 2. If they differ (a different zlib build can compress differently), the release asset is the reference: pin the release's value.
6. Edit `plugin/studio-mce/engine-pin.json`:
   ```json
   { "repo": "appconscienciamce/studio-mce", "tag": "engine-v0.1.0",
     "asset": "studio-engine-v0.1.0.tar.gz", "sha256": "<64 hex from the release>" }
   ```
   The asset name is always `studio-engine-` plus the tag without `engine-`.
7. Bump `version` in `plugin/studio-mce/.claude-plugin/plugin.json` (users stay on a version until it changes), open a PR, merge.
8. People update with `/plugin marketplace update consciencia-mce` and `claude plugin update studio-mce@consciencia-mce`, then `/studio-mce:actualizar`.

## What is in the archive

Only `entrega/editor-mce-actual/` (prefix `editor-mce-actual/`), without `capcut/`, `tests/`, `docs/`, `LEEME.md`, `INSTALAR-SERVIDOR.md`, `transcripcion.py`, `.bak` files, caches and dotfiles. The build script also refuses `docs-para-lauri`, `simulador` and `descargador-mce`. The list lives in `tools/build-engine-archive.py` and is tested in `tests/plugin/`.
