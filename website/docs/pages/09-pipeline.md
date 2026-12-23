---
title: "Pipeline"
description: "Filters, executors, voice triggers, and confidence thresholds"
---

# Pipeline

Dictare processes transcriptions through a pipeline of filters and executors before delivering text to agents. The pipeline enables voice commands like "OK send", "OK mute", and "agent claude" to be intercepted and acted upon.

## Architecture

The pipeline has two stages:

1. **Filters** — analyze and modify transcriptions, extract commands
2. **Executors** — execute the actions detected by filters

Filters and executors are constructed explicitly by the engine. Misconfigured pipeline sections fail at startup instead of being silently skipped.

## Filters

### Submit Filter

Detects submit triggers at the end of a transcription and sends the input to the agent.

```toml
[pipeline.submit_filter]
enabled = true
confidence_threshold = 0.85
max_scan_words = 15
decay_rate = 0.95

[pipeline.submit_filter.triggers]
"*" = [
    ["ok|okay", "send|submit"],
]
```

When you say "OK send" or "OK submit" at the end of your dictation, the filter strips the trigger phrase and submits the remaining text.

The `confidence_threshold` (0.0 to 1.0) controls how strictly the trigger must match. Lower values are more lenient, higher values reduce false positives.

### Mute Filter

Detects mute/unmute commands to control the microphone.

```toml
[pipeline.mute_filter]
enabled = true
confidence_threshold = 0.85
max_scan_words = 10
decay_rate = 0.95

[pipeline.mute_filter.mute_triggers]
"*" = [
    ["ok|okay|mate|buddy", "mute|stop"],
    ["ok|okay|mate|buddy", "hold", "on"],
]

[pipeline.mute_filter.listen_triggers]
"*" = [
    ["ok|okay|mate|buddy", "listen"],
    ["ok|okay|mate|buddy", "listen", "up"],
]
```

Say "OK mute" to silence the microphone, "OK listen" to resume.

### Agent Filter

Detects agent switching commands in multi-agent setups.

```toml
[pipeline.agent_filter]
enabled = true
triggers = ["agent"]
match_threshold = 0.5
```

Say "agent angus" or "agent slash" to switch which connected session receives input. The `match_threshold` controls fuzzy matching tolerance for agent names.

## Executors

Executors are the action handlers that run after filters extract commands:

| Executor | Triggered by | Action |
|----------|-------------|--------|
| `InputExecutor` | Submit filter | Delivers text + submit keystroke to agent |
| `MuteExecutor` | Mute filter | Toggles microphone state |
| `AgentSwitchExecutor` | Agent filter | Switches active agent |

## Pattern Matching

Filters share a common text matching module (`pipeline/filters/_text.py`) that handles:

- Case-insensitive matching
- Fuzzy matching with configurable thresholds
- Trigger phrase extraction and stripping
- Language-scoped triggers with `"*"` as the language-agnostic fallback
- Position-weighted matching (submit triggers closer to the end score higher)

## How It Works

1. You speak: "Add a test for the login function OK send"
2. STT transcribes the audio
3. **Submit filter** detects "OK send" at the end
4. Filter strips "OK send", passes "Add a test for the login function" forward
5. **InputExecutor** delivers the text to the active agent and presses Enter

## Customizing Triggers

You can customize the trigger phrases to match your speaking style:

```toml
[pipeline.submit_filter.triggers]
"*" = [
    ["ok|okay", "send|submit"],
    ["please", "send"],
]

[pipeline.mute_filter.mute_triggers]
"*" = [["ok|okay", "quiet|mute"]]

[pipeline.mute_filter.listen_triggers]
"*" = [["ok|okay", "resume|listen"]]
```

## Disabling Filters

To disable a filter, set `enabled = false`:

```toml
[pipeline.submit_filter]
enabled = false
```
