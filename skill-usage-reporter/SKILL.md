---
name: skill-usage-reporter
description: Query the local skill usage tracker for top skills, daily counts, per-skill breakdowns, runtime status, and doctor output. Use when the user asks how often a skill was used, which skills are used most, or whether the tracker is healthy.
---

# Skill Usage Reporter

Use the local tracker at:

`D:\me\脚本\tools\skill_usage_tracker\main.py`

## When to Use

- The user asks which skills are used most
- The user asks how many times a specific skill was invoked
- The user asks for daily or runtime-level usage stats
- The user asks whether the tracker is healthy

## Commands

Top skills:

```powershell
python D:\me\脚本\tools\skill_usage_tracker\main.py report top --json
```

Daily counts:

```powershell
python D:\me\脚本\tools\skill_usage_tracker\main.py report daily --json
```

One skill:

```powershell
python D:\me\脚本\tools\skill_usage_tracker\main.py report skill <skill-name> --json
```

Runtime status:

```powershell
python D:\me\脚本\tools\skill_usage_tracker\main.py report runtime --json
```

Health check:

```powershell
python D:\me\脚本\tools\skill_usage_tracker\main.py doctor --json
```

## Rules

- Do not estimate counts from memory or prompt text.
- Always query the tracker database through the CLI.
- If a runtime is marked unsupported, say that explicitly instead of implying zero usage.
- Prefer `--json` and summarize the result for the user.

## Default Workflow

1. Confirm the requested deliverable, inputs, and constraints from the user request.
2. Check that the files, tools, permissions, and dependencies referenced by this skill are available.
3. Use the most direct supported workflow instead of guessing around missing context.
4. Return a concrete result, path, command, or next step, and explain any limitations.

## Failure Handling

- If a required file, tool, token, permission, or network precondition is missing, say exactly what is missing and what the user needs to provide or enable.
- If the preferred path is unavailable, fall back to the closest supported workflow and explain the tradeoff.
- If the result is partial or low confidence, label it clearly instead of presenting it as complete.

## Checkpoints

- Pause for user confirmation before destructive, sensitive, high-cost, multi-target, or irreversible actions.
- For low-risk read-only or single-target work, proceed directly and summarize what was done.
