# Roundtable Debate Workflow

## Overview

`roundtable-debate` runs a three-round, six-seat debate using local perspective skills.

- 6 selected participants debate
- Codex acts as controller, anonymizer, scorer, and final judge
- debate rounds are anonymous as `Agent A-F`
- identities are revealed only after the final verdict

## Execution Order

1. Detect a roundtable request
2. Scan the current repo and build a compressed dossier
3. Extract topic + keywords + optional hints
4. Run `scripts/select_roster.py`
5. Spawn 6 participant agents in parallel
6. Run Round 1
7. Anonymize and shuffle to `Agent A-F`
8. Run Round 2
9. Route personalized critique summaries
10. Run Round 3
11. Score all trajectories
12. Produce final verdict and reveal mapping

## Context Dossier

The controller always scans the repo first.

Required commands:

```powershell
rg --files
git status --short
git diff --stat
git diff --cached --stat
git log --oneline -5
```

The dossier must include:

- task definition
- repo summary
- current change summary
- key files summary
- known tensions or unresolved conflicts
- command evidence
- fact table for later citation

If the repo is too large:

- always prioritize diff-touched files
- always include README / AGENTS / primary config
- include files matching topic keywords
- include at least one entrypoint, one core doc, and one test cluster
- summarize the rest at directory level

## Round 1 Prompt Contract

Each participant gets:

- user question
- compressed dossier
- seat assignment
- selected skill name they must use

Round 1 rules:

- no reading peer answers
- no optimizing for consensus
- no web search
- local repo context allowed

Required output schema:

```yaml
position: "<one-line stance>"
core_answer: "<main answer>"
key_assumptions:
  - "<assumption 1>"
  - "<assumption 2>"
weaknesses:
  - "<weakness 1>"
  - "<weakness 2>"
confidence: "low | medium | high"
quoteable_take: "<short memorable take>"
```

## Round 2 Prompt Contract

Controller anonymizes all Round 1 answers into `Agent A-F`, randomizes order once, and freezes the mapping for the rest of the debate.

Round 2 rules:

- participants review the other 5 anonymous answers
- fact conflicts may use web search, web fetch, Bash, or related skills
- all factual corrections must cite sources or command evidence

Required output schema:

```yaml
top_critiques:
  - target: "Agent X"
    critique: "<most important critique>"
agreements:
  - target: "Agent Y"
    point: "<agreement>"
fact_conflicts:
  - claim: "<conflicting claim>"
    verification: "<what was checked>"
    result: "confirmed | contradicted | uncertain"
    evidence:
      - "<url or command evidence>"
who_moved_the_question_forward:
  - "Agent Z"
```

## Round 3 Prompt Contract

Each participant receives only the anonymous critiques aimed at them.

Allowed decisions:

- `DEFEND`
- `REVISE`
- `PARTIAL_REVISE`

Required output schema:

```yaml
decision: "DEFEND | REVISE | PARTIAL_REVISE"
updated_answer: "<current best answer>"
what_changed:
  - "<change>"
what_i_still_reject:
  - "<rejected critique>"
evidence_used:
  - "<url or command evidence>"
```

## Final Verdict Rubric

Codex scores:

- Round 1 answer quality
- fit to the question
- use of repo context
- Round 2 critique sharpness
- whether factual checking was real
- Round 3 revision quality
- whether the agent bandwagoned without basis
- whether a strong minority view should be preserved

## Final Output Order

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

`Selected Roster` shows seat types only.  
`Identity Reveal` is the first place where `Agent A-F` are mapped back to real skills.

## Failure Policy

- timeout: retry once with the same prompt
- second timeout: retry once with a smaller dossier
- third failure: mark `ABSENT`
- if a seat fails before Round 1, one same-bucket substitute is allowed
- if 4+ participants remain, continue reduced panel
- if only 2-3 remain, continue and mark verdict as degraded
- if fewer than 2 remain, degrade to controller-only answer
- if all fail, controller answers alone and logs the failures
- if web verification fails, keep the status as `uncertain`
