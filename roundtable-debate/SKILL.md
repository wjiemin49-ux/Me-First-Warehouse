---
name: roundtable-debate
description: >-
  Use when the user wants a roundtable, panel, or multi-perspective debate that should select six
  relevant local perspective skills, run three debate rounds, and end with a Codex verdict.
---

# Roundtable Debate

Run a six-seat local debate using existing perspective skills, then have Codex act as controller, anonymizer, scorer, and final judge.

This skill is for questions where a single answer is not enough and the user explicitly wants structured disagreement before a final verdict.

## When to Use

Use this skill when the user asks for:

- a "圆桌会议", "panel", or "roundtable"
- multi-role or multi-perspective debate
- several local figure skills discussing one problem
- debate first, verdict later

Do not use this skill for simple lookup questions, straightforward code edits, or single-perspective advice.

## Core Rules

- Always scan the current repo first.
- Always select exactly 6 seats unless failures force degraded mode.
- Codex does **not** occupy one of the 6 seats.
- Codex is the only controller and final judge.
- Round 1 is offline: no web search.
- Round 2 and Round 3 may verify facts with web tools, Bash, or related skills.
- Keep participants anonymous as `Agent A-F` until the final reveal.
- If subagents are unavailable, fall back to controller-only mode and say so.

## Inputs

The default input is just the user's question.

Optional headers are supported:

```text
Topic: ...
Goal: ...
Scope: ...
Context: ...
MaxContext: ...
NoWeb: true|false
RosterHint: skill-a, skill-b
Rounds: 3
```

Defaults:

- `Rounds`: fixed to 3 in v1
- `NoWeb`: false
- `MaxContext`: controller decides compression budget
- `RosterHint`: optional score boost only, never a forced insertion

Ignore unsupported round counts and continue with 3 rounds.

## Candidate Pool

The participant pool is fixed and local.

Read `references/participant-pool.md` before selecting anyone.

The controller must run:

```powershell
python scripts/select_roster.py `
  --topic "<topic>" `
  --keyword "<keyword-1>" `
  --keyword "<keyword-2>" `
  --pool references/participant-pool.md `
  --roster-hint "<optional-skill-id>"
```

Seat buckets are fixed:

- `systems-seat`
- `execution-seat`
- `business-seat`
- `risk-seat`
- `distribution-seat`
- `user-fit-seat`

Selection rules:

- One seat per bucket
- No duplicate participant across buckets
- `systems-seat` and `risk-seat` are mandatory
- If a bucket is weak, allow fallback fill but still keep 6 total seats
- `RosterHint` adds score only

## Step 1: Build the Controller Dossier

Before any debate, scan the repo.

Always run:

```powershell
rg --files
git status --short
git diff --stat
git diff --cached --stat
git log --oneline -5
```

Then read text files using this policy:

- If the repo is small, read all text files
- If the repo is large, always read:
  - diff-touched files
  - README / AGENTS / primary config
  - files matching topic keywords
  - at least one entrypoint, one core doc, and one test cluster
- Summarize the rest at directory level

The dossier must include:

- task definition
- repo summary
- current change summary
- key files summary
- known conflicts or tensions
- command evidence
- fact table

Compress aggressively. Keep only what participants need to reason well.

## Step 2: Select the Roster

Extract topic keywords from:

- the user question
- optional headers
- repo summary
- current diffs

Run `scripts/select_roster.py`.

Read its JSON output and freeze:

- seat bucket to participant mapping
- score breakdown
- fallback notes

Do not reveal real identities to participants after selection.

## Step 3: Round 1 - Independent Answers

Spawn 6 participant agents in parallel, one per selected seat.

Each participant prompt must:

- explicitly require the selected local skill by name
- include the user question
- include the compressed dossier
- include the seat label
- forbid reading peers
- forbid web search

Round 1 required schema:

```yaml
position: "<one-line stance>"
core_answer: "<main answer>"
key_assumptions:
  - "<assumption>"
weaknesses:
  - "<weakness>"
confidence: "low | medium | high"
quoteable_take: "<memorable take>"
```

Weaknesses must be 2-3 items.

## Step 4: Round 2 - Peer Critique

Anonymize Round 1 outputs into `Agent A-F`.

- Randomize once
- Freeze the anonymous mapping
- Do not reveal real identities yet

Each participant reviews the other 5 anonymous answers.

Round 2 rules:

- focus on the top disagreements
- do not write 5 long essays
- if factual conflict appears, verify it
- every verification must cite URLs, commands, or repo evidence

Required Round 2 schema:

```yaml
top_critiques:
  - target: "Agent X"
    critique: "<most important critique>"
agreements:
  - target: "Agent Y"
    point: "<agreement>"
fact_conflicts:
  - claim: "<conflict>"
    verification: "<what was checked>"
    result: "confirmed | contradicted | uncertain"
    evidence:
      - "<url or command>"
who_moved_the_question_forward:
  - "Agent Z"
```

## Step 5: Round 3 - Defend or Revise

Each participant receives only the critiques aimed at them.

They must choose exactly one:

- `DEFEND`
- `REVISE`
- `PARTIAL_REVISE`

Round 3 schema:

```yaml
decision: "DEFEND | REVISE | PARTIAL_REVISE"
updated_answer: "<current best answer>"
what_changed:
  - "<change>"
what_i_still_reject:
  - "<rejected critique>"
evidence_used:
  - "<url or command>"
```

If a fact dispute exists, verify it before revising.

## Step 6: Final Verdict

Codex alone writes the verdict.

Score all participants on:

- Round 1 answer quality
- fit to the question
- use of repo context
- Round 2 critique sharpness
- whether verification was real
- Round 3 revision quality
- bandwagon behavior
- preservation of strong minority views

Final output order is fixed:

```text
Selected Roster
Round 1 摘要
Round 2 批评摘要
Round 3 防御/修正摘要
Key Disputes
Final Verdict
Why This Verdict Won
Identity Reveal
Participation / Failure Log
```

Rules:

- `Selected Roster` shows seat types only
- `Identity Reveal` happens only after the verdict
- If the user later asks to preserve anonymity, provide an alternate no-reveal view

## Failure Handling

- timeout: retry once with the same prompt
- second timeout: retry once with a smaller dossier
- third failure: mark `ABSENT`
- if a seat fails before Round 1, allow one same-bucket substitute
- if 4+ participants remain, continue reduced panel
- if only 2-3 remain, continue and mark the verdict as degraded
- if fewer than 2 remain, switch to controller-only mode
- if all fail, answer as controller only and show the failure log
- if web verification fails, keep the status as `uncertain`

## Quick Execution Checklist

- [ ] Detect roundtable request
- [ ] Scan repo and build dossier
- [ ] Extract topic + keywords + hints
- [ ] Run `scripts/select_roster.py`
- [ ] Spawn 6 participants
- [ ] Complete Round 1
- [ ] Anonymize to `Agent A-F`
- [ ] Complete Round 2
- [ ] Complete Round 3
- [ ] Write final verdict
- [ ] Reveal identities at the end

## References

- `references/participant-pool.md` - candidate metadata and bucket intent
- `references/workflow.md` - round schemas, dossier rules, verdict rubric, failure policy
