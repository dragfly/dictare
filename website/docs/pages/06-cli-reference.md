---
title: "CLI Reference"
description: "All Dictare commands, options, and examples"
---

# CLI Reference

## dictare agent

Launch an AI coding agent with voice input.

```bash
dictare agent <name> [options]
```

| Option | Description |
|--------|-------------|
| `--profile`, `--type`, `-t` | Agent profile override |
| `--verbose`, `-v` | Enable debug output |
| `--server`, `-s` | Engine OpenVIP URL |
| `--continue`, `-C` | Resume previous agent session |
| `--live-dangerously` | Skip agent permission prompts (YOLO mode) |

```bash
dictare agent ozzy
dictare agent ozzy --continue
dictare agent gilmour --profile codex --verbose
dictare agent bowie -- claude --model opus
```

## dictare service

Manage the Dictare background service.

```bash
dictare service <action>
```

| Action | Description |
|--------|-------------|
| `install` | Install the system service |
| `uninstall` | Remove the system service |
| `start` | Start the service |
| `stop` | Stop the service |
| `restart` | Restart the service and wait for engine readiness |
| `status` | Show service status |
| `logs` | View service logs |

```bash
dictare service start
dictare service status
dictare service logs
```

## dictare upgrade

Install a new Dictare runtime, activate it atomically, and repair service integration.

```bash
dictare upgrade [options]
```

| Option | Description |
|--------|-------------|
| `--version` | Install a specific Dictare version |
| `--from-path` | Install from a local wheel, sdist, or path |
| `--extras` | Comma-separated extras override, for example `mlx` |
| `--reinstall` | Reinstall into an existing version directory |
| `--no-restart` | Leave services stopped after activation |

```bash
dictare upgrade
dictare upgrade --version 0.6.0rc1
dictare upgrade --reinstall --extras mlx
```

## dictare rollback

Switch back to the previous runtime.

```bash
dictare rollback
dictare rollback --no-restart
```

## dictare repair

Repair runtime-store shims, service files, and launcher integration.

```bash
dictare repair
dictare repair --no-start
dictare repair --force-bundle-migration
```

## dictare uninstall

Move Dictare runtime and service state aside while preserving config and user data by default.

```bash
dictare uninstall
dictare uninstall --wipe-config
```

Use this before a clean reinstall. Homebrew users can then remove and reinstall the Homebrew entry point:

```bash
brew uninstall dictare
brew install dictare
dictare setup
```

## dictare speak

Text-to-speech output.

```bash
dictare speak "Hello, world" [options]
```

| Option | Description |
|--------|-------------|
| `--list-engines` | List available TTS engines |
| `--list-voices` | List voices for the current engine |
| `--language` | Language code |
| `--speed` | Speech speed in words per minute |
| `--engine` | TTS engine override for this request |
| `--voice` | Speaker name |
| `--timeout` | Request timeout in seconds |
| `--quiet` | Suppress status messages |
| `--verbose` | Echo spoken text to stderr |

```bash
dictare speak "Build complete"
dictare speak "Test passed" --engine kokoro
echo "Deploy complete" | dictare speak --engine say
dictare speak stop
dictare speak --list-engines
dictare speak --list-voices
```

## dictare transcribe

Register as an OpenVIP agent and output transcriptions to stdout. This is pipe-friendly.

```bash
dictare transcribe [options]
```

| Option | Description |
|--------|-------------|
| `--auto-submit` | Print the first transcription immediately instead of waiting for submit |
| `--url`, `-u` | OpenVIP server URL |
| `--agent-id`, `-a` | Custom agent ID |
| `--verbose`, `-v` | Echo output to stderr |

```bash
dictare transcribe                # Transcription to stdout
dictare transcribe --auto-submit  # Print each transcription immediately
```

<div class="callout-card">
<h3 id="the-unix-pipe-dream">The Unix Pipe Dream<a class="anchor-link" href="#the-unix-pipe-dream">&para;</a></h3>
<p>This one's for you, <a href="https://simonwillison.net/">Simon</a>.</p>
<pre><code>dictare transcribe | llm | dictare speak</code></pre>
<p>Speak into the mic. Your words flow through <a href="https://llm.datasette.io/">llm</a>, and the answer comes back as speech. Voice in, voice out — three commands, zero code.</p>
</div>

## dictare status

Show engine health and connected agents.

```bash
dictare status [options]
```

| Option | Description |
|--------|-------------|
| `--json` | Output as JSON |

```bash
dictare status
dictare status --json
```

## dictare logs

View Dictare logs.

```bash
dictare logs [options]
```

| Option | Description |
|--------|-------------|
| `--follow`, `-f` | Follow log output (like `tail -f`) |
| `--last` | Show last N lines |
| `--name` | Filter by logger name |
| `--source` | Filter by source |
| `--raw` | Show raw log format |
| `--tts` | Show TTS-specific logs |

```bash
dictare logs -f
dictare logs --last 50
dictare logs --name pipeline
```

## dictare models

Manage STT and TTS models.

```bash
dictare models [action]
```

Lists available models, downloads new ones, or deletes cached models.

```bash
dictare models              # List available models
dictare models list         # List available models
dictare models pull <model> # Download a model
dictare models rm <model>   # Remove a cached model
dictare models rm all       # Remove all cached models
```

## dictare config

Read and edit configuration.

```bash
dictare config list
dictare config get stt.model
dictare config set stt.language it
dictare config edit
```

## dictare version

Show version and dependency information.

```bash
dictare version [options]
```

| Option | Description |
|--------|-------------|
| `--deps` | Show dependency versions |

```bash
dictare version
dictare version --deps
```

## dictare setup

Run the initial setup wizard. Guides you through audio device selection, STT model download, and hotkey configuration.

```bash
dictare setup
```

## dictare tray

Manage the system tray icon.

```bash
dictare tray start      # Start tray icon
dictare tray stop       # Stop tray icon
dictare tray status     # Show tray status
```

The tray icon shows engine status, lets you toggle listening, switch agents, and access settings. It is installed automatically by the Dictare installer.

## dictare dependencies

Check or resolve system dependencies.

```bash
dictare dependencies check
dictare dependencies resolve
```
