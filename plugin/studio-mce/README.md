# Studio MCE plugin for Claude Code

> **Internal testing only.** This plugin is for the Consciencia MCE team. It is not announced, not submitted to any public marketplace and not ready for students: distribution is blocked until the engine's author signs a written license (decision PD-01). Do not share it.

It installs and runs the Studio MCE video engine **on your own computer** (Windows 10+ or macOS) from your own Claude Code, explaining each step and asking permission every time. There is no Docker and no hosted server. [MCE Business](https://business.conscienciamce.com) is where you log in, see Studio and pair your computer.

## Install

Requires Claude Code with plugin support. In a Claude Code session:

```text
/plugin marketplace add appconscienciamce/studio-mce#entrega-completa
/plugin install studio-mce@consciencia-mce
```

(Once this branch is merged to `main`, drop the `#entrega-completa` part.) Then run `/studio-mce:instalar`.

From a terminal instead: `claude plugin marketplace add appconscienciamce/studio-mce#entrega-completa` and `claude plugin install studio-mce@consciencia-mce`.

## Commands

| Command | What it does |
|---|---|
| `/studio-mce:instalar` | Checks the computer, downloads the pinned engine, verifies its sha256, runs the installer |
| `/studio-mce:iniciar` | Starts the engine in the background on `127.0.0.1:8800` |
| `/studio-mce:emparejar` | Pairs this computer with Business using the code from Studio > "Tu computadora" |
| `/studio-mce:estado` | Installed, running, version, paired |
| `/studio-mce:detener` | Stops the engine this plugin started |
| `/studio-mce:actualizar` | Moves to the engine version pinned by a newer plugin version |
| `/studio-mce:desinstalar` | Stops, unpairs and (after confirmation) removes the engine folder |

You can also just say "quiero editar un reel con Studio MCE" and the `studio-mce` skill takes over.

## What you need

Python 3.12 (installed by you, for your user only, from python.org), about 10 GB free, 8 GB of RAM or more. ffmpeg and the voice models are downloaded by the engine's own installer with pinned versions and hashes. Use Chrome, Edge or Firefox (Safari is not supported); allow Chrome's "local network" prompt when Business asks.

## How it stays safe

- No hooks, no background automation, no admin rights: every command goes through Claude Code's normal permission prompts.
- The engine comes only from a GitHub Release of this repository, pinned in `engine-pin.json` by exact tag and sha256. The hash is checked **before** anything is extracted. While the pin says `PENDING-RELEASE`, the plugin refuses to install.
- The device token created when you pair is stored by the engine in its own config. The plugin never prints, reads or asks for it. Never paste it anywhere.
- The engine listens only on `127.0.0.1` and accepts browser calls only from Business.

## Privacy

Your videos and finished files stay on your computer. Only text (transcripts, requests) and downsized photos that the AI needs are sent to MCE Business. Details: `entrega/editor-mce-actual/docs/LOCAL_MODE.md` in this repository.

## Uninstall

1. `/studio-mce:desinstalar` (stops the engine, unpairs, deletes the engine folder after you confirm).
2. In Business > Studio > "Tu computadora", revoke this computer.
3. `claude plugin uninstall studio-mce@consciencia-mce`.

## For maintainers

Releases and pinning: see `docs/PLUGIN_RELEASE.md`. Checks: `python -m unittest discover -s tests/plugin -v` and `claude plugin validate .` (repo root) plus `claude plugin validate ./plugin/studio-mce`.
