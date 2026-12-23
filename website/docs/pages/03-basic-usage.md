---
title: "Basic Usage"
description: "Voice commands, recording, submit, mute, and agent switching"
---

# Basic Usage

## Launching an Agent

Start an agent with voice support:

```bash
dictare agent freddie
```

This launches the default coding agent (Claude Code) in a transparent dictare-enabled session. The wrapped agent owns the terminal completely; Dictare state is shown in the tray and can be requested as a system notification. The name "freddie" is your session name — pick whatever you like.

To use a different coding agent, specify the profile:

```bash
dictare agent freddie --profile claude    # Claude Code (default)
dictare agent freddie --profile codex     # OpenAI Codex
dictare agent freddie --profile gemini    # Google Gemini CLI
dictare agent freddie --profile aider     # Aider
dictare agent freddie --profile pi        # Pi, if you add the profile in config
```

### Options

```bash
dictare agent freddie --verbose           # Show debug output (-v)
dictare agent freddie --continue          # Continue previous session
dictare agent freddie --live-dangerously  # Skip all agent permission prompts (YOLO mode)
dictare agent freddie --server http://127.0.0.1:8770/openvip
dictare agent freddie -- claude --model opus  # Explicit command override
```

The `--live-dangerously` flag is a convenience for agent profiles that define `live_dangerously_args`. It maps to `--dangerously-skip-permissions` for Claude Code, `--dangerously-bypass-approvals-and-sandbox` for Codex, and `--yolo` for Gemini.

## Hotkey Actions

| Action | What it does |
|--------|-------------|
| Single tap | Enable/disable microphone |
| Double-tap | Submit the current input (like pressing Enter) |
| Right Alt + hotkey | Toggle output mode (agents/keyboard) |

## Recording

When the microphone is enabled, speak naturally. Dictare uses Voice Activity Detection (VAD) to detect speech boundaries automatically.

Recording stops when:

- Silence exceeds the threshold (default: 850ms)
- Maximum duration is reached (default: 60s)

The transcription is delivered to the current voice target. If you speak for longer than 60 seconds, dictare simply sends what you've said so far and keeps listening — you can speak continuously without interruption.

## Submitting

As you speak, transcriptions are injected into the coding agent as if typed on the keyboard — the text accumulates in the agent's input. When you're happy with what you've said, **double-tap the hotkey** to submit (equivalent to pressing Enter).

You can also press Enter directly if the agent's terminal has focus, but double-tap is the recommended workflow — it works regardless of which window is focused.

## Voice Commands

Dictare recognizes voice commands embedded in your speech. This lets you control everything hands-free — submit code, mute the mic, or switch agents while away from the keyboard, walking around, without using your hands.

All trigger words are fully configurable, but the defaults have been chosen empirically to minimize false triggers during normal speech.

### Submit

Say **"OK send"** or **"OK submit"** at the end of your dictation to submit the input without touching the keyboard.

### Mute / Unmute

Say **"OK mute"** or **"mate, hold on"** to mute the microphone, **"OK listen"** or **"buddy, listen up"** to unmute. The tray icon and status endpoint update to show the muted state.

### Agent Switching

In a multi-agent setup, say **"agent john"** or **"agent ringo"** to switch which agent receives your voice input. The name matches the session name you used when launching the agent.

## State Feedback

When running via `dictare agent`, the agent terminal stays a clean passthrough with no Dictare status bar. Use these surfaces for state:

- **Tray icon** — active/off/loading/disconnected state, output mode, current agent, and settings.
- **`dictare status`** — engine health, connected agents, STT model, and state.
- **`Ctrl+]` inside an agent session** — system notification with agent name, voice state, current voice target, and working directory. Configure with `client.info_key`; set it to an empty string to disable.

## Web Dashboard

Dictare includes a web-based settings dashboard at:

```
http://localhost:8770/ui
```

Use it to adjust audio, STT, TTS, hotkey, and pipeline settings without editing config files manually.

## Output Modes

Dictare supports two output modes:

- **agents** (default) — delivers transcriptions to connected agents via the OpenVIP protocol
- **keyboard** — types transcriptions directly as keyboard input (for non-OpenVIP-enabled applications)

Toggle between modes with Right Alt + hotkey, or set it in config:

```toml
[output]
mode = "agents"    # or "keyboard"
```

## Audio Feedback

Dictare plays subtle audio cues for events like recording start/stop, transcription received, and submit. Sounds are focus-gated by default: they stay silent when your agent's terminal is focused (so they don't interrupt your flow) and play when the terminal is in the background, so you know what's happening without looking.

Volume is configurable per event in `config.toml`:

```toml
[audio.sounds.start]
enabled = true
volume = 0.3
focus_gated = false
```
