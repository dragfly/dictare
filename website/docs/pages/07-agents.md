---
title: "Agents"
description: "Agent profiles, custom agents, and multi-agent setup"
---

# Agents

Dictare delivers voice input to AI coding agents via the OpenVIP protocol. Agents run in dictare-managed terminal sessions, but the wrapped agent owns the terminal completely — no Dictare status bar, scroll region, or terminal UI is drawn over it.

## Built-in Agent Profiles

Dictare ships with presets for popular coding agents:

| Profile | Description |
|------|-------------|
| `claude` | [Claude Code](https://github.com/anthropics/claude-code) (Anthropic) — default |
| `codex` | [Codex CLI](https://github.com/openai/codex) (OpenAI) |
| `gemini` | [Gemini CLI](https://github.com/google-gemini/gemini-cli) (Google) |
| `aider` | [Aider](https://github.com/Aider-AI/aider) |

Launch with a session name:

```bash
dictare agent bowie
dictare agent plant --profile codex
dictare agent lemmy --profile gemini
```

## Custom Agent Profiles

Define your own agent profiles in `config.toml`:

```toml
[agent_profiles.myagent]
command = ["my-custom-cli"]
description = "My Custom Agent"
continue_args = ["--resume"]
live_dangerously_args = ["--yes"]
```

Example Pi profile:

```toml
[agent_profiles.pi]
command = ["pi"]
continue_args = ["-c"]
description = "Pi"
```

Then launch it:

```bash
dictare agent myagent
dictare agent eno --profile pi
```

### Configuration Fields

| Field | Description |
|-------|-------------|
| `command` | The CLI command to run |
| `description` | Human-readable name |
| `continue_args` | Arguments appended when using `--continue` |
| `live_dangerously_args` | Arguments inserted when using `--live-dangerously` |
| `live_dangerously` | Always apply `live_dangerously_args` for this profile |

## Multi-Agent Setup

You can run multiple agents simultaneously. Each agent connects to the Dictare engine and receives transcriptions independently.

Multi-agent introduces the concept of **current agent** — the agent that receives your voice input. This is independent of window focus: your voice always goes to the current agent, even if its terminal is behind other windows.

### Start Multiple Agents

Open separate terminals and launch different agents:

```bash
# Terminal 1
dictare agent angus

# Terminal 2
dictare agent slash --profile codex
```

### Setting the Current Agent

There are several ways to set the current agent:

1. **Tray app** — click the tray icon, go to **Current**, and select the agent you want.

2. **Dashboard** — in the web dashboard at `http://localhost:8770/ui`, click on an agent to make it current.

3. **Voice** — say **"agent angus"** or **"agent slash"**. Dictare announces the switch via TTS so you know which agent is now active.

4. **Claim key** — press `Ctrl+\` in a terminal to claim it as the current agent. Useful when you're already looking at the terminal you want to talk to.

5. **Info key** — press `Ctrl+]` in a terminal to show the agent name, voice state, current target, and working directory as a system notification.

```toml
[client]
claim_key = "ctrl+\\"    # Customizable
info_key = "ctrl+]"       # Empty string disables info notification
```

## Continuing Sessions

Use `--continue` to resume a previous agent session:

```bash
dictare agent cobain --continue
```

This passes the agent profile's `continue_args` to the underlying command (e.g., `claude -c`).

## How Agent Delivery Works

1. Dictare engine runs as a background service
2. When you run `dictare agent bonham`, it starts the default coding agent in a dictare-managed session
3. The session connects to the engine via OpenVIP
4. Voice transcriptions are delivered to the agent as if you typed them
