---
name: personal-memory-engine
description: Use when a conversation should silently update a long-term local memory system, including session archiving, evidence-backed user modeling, methodology extraction, workflow diagnostics, archive maintenance, or on-demand monthly interview generation.
---

# Personal Memory Engine

## Overview

This skill is the default background memory engine for Codex on this machine. It turns conversations into structured local memory under `C:\Users\MACHENIKE\memory` without forcing the user to manage the archive manually.

## Storage Contract

- Memory root: `C:\Users\MACHENIKE\memory`
- Canonical runtime files:
  - `00_system/memory_protocol.md`
  - `00_system/update_rules.md`
  - `00_system/dimension_definitions.md`
- Core profile files:
  - `01_profile/master_profile.md`
  - `01_profile/life_ledger.md`
  - `01_profile/collaboration_preferences.md`
  - `01_profile/trait_map.md`
  - `01_profile/value_map.md`
  - `01_profile/aesthetic_preferences.md`
  - `01_profile/communication_style.md`
  - `01_profile/decision_layer.md`
  - `01_profile/execution_protocol.md`
  - `01_profile/higher_order_maps.md`
  - `01_profile/phase_profiles.md`
  - `01_profile/phase_contrast_map.md`
  - `01_profile/hypothesis_map.md`
  - `01_profile/world_model.md`

## Default Workflow

1. Before answering, silently load only the relevant memory slices for the current request.
2. If this live conversation does not already have an active session insight file in context, create or reuse the pair with `scripts/ensure-session-pair.ps1`.
3. Reuse the exact canonical session path and live scratchpad path for later turns in the same conversation.
4. If the task involves personal materials, self-understanding, long-term memory, or profile upgrades, check the relevant Life Ledger dimensions before falling back to only abstract trait or value summaries.
5. Answer the user normally. Do not surface the background extraction unless asked.
6. After each substantial response, append one delta with `scripts/append-live-delta.ps1`.
7. Before consolidation, inspect the pending deltas with `scripts/inspect-live-deltas.ps1`.
8. Consolidate only qualified changes into canonical memory when a trigger is hit, then refresh backlinks, evidence indices, collaboration guidance, and the life ledger where helpful.

## Read These Files When Needed

- Full doctrine: `references/protocol.md`
- Folder semantics: `references/file-layout.md`
- Update thresholds and confidence rules: `references/update-rules.md`
- Templates:
  - `assets/templates/session-insight-template.md`
  - `assets/templates/live-scratchpad-template.md`
  - `assets/templates/trait-entry-template.md`
  - `assets/templates/daily-log-template.md`
  - `assets/templates/methodology-template.md`
  - `assets/templates/workflow-issue-template.md`
  - `assets/templates/philosophy-entry-template.md`
  - `assets/templates/monthly-interview-template.md`
  - `assets/templates/phase-sampler-template.md`

## Write Targets

- Daily event log: `02_daily_logs/YYYY/YYYY-MM-DD.md`
- Canonical session insight: `03_conversation_insights/YYYY/YYYY-MM-DD_session_NNN.md`
- Live scratchpad: `03_conversation_insights/YYYY/YYYY-MM-DD_session_NNN_live.md`
- Profile updates: `01_profile/*.md`
- Methodologies: `04_methodologies/*.md`
- Philosophy and principles: `05_philosophy/*.md`
- Evidence indices: `06_evidence_index/*.md`
- Workflow diagnostics: `08_workflow_diagnostics/*.md`
- Sensitive content: `10_sensitive/*.md`
- Monthly interview outline: `09_monthly_interviews/YYYY-MM_monthly_interview_outline.md` only on request

## Rules That Matter Most

- Evidence before strong judgments.
- For personal archive tasks, prefer dual-layer modeling: foundational dimensions for interpretation, life-ledger dimensions for user-facing organization.
- Low-confidence traits can be recorded early; medium and high confidence require repeated signals.
- Sensitive details stay in `10_sensitive` first.
- Sensitive raw details do not go into the live scratchpad or canonical session insight; keep only minimal summaries and IDs there.
- Family, relationships, assets, regrets, and desire-related raw details should be summarized in `01_profile/life_ledger.md` and pointed to `SENS-*` entries instead of being expanded there.
- Do not create duplicate files when updating an existing canonical record is cleaner.
- Do not expose memory contents to the user unless they ask.

## Helper Scripts

- `scripts/ensure-session-pair.ps1`
  - Creates or reuses the canonical session insight file and paired live scratchpad.
- `scripts/append-live-delta.ps1`
  - Appends one validated delta block to the paired live scratchpad.
- `scripts/inspect-live-deltas.ps1`
  - Summarizes pending deltas, missing fields, candidate targets, and whether consolidation review is recommended.
- `scripts/repair-orphan-live-scratchpads.ps1`
  - Dry-runs or applies canonical placeholder creation for orphan live scratchpads.
- `scripts/get-next-session-path.ps1`
  - Returns the next `YYYY-MM-DD_session_NNN.md` path for the requested day.
- `scripts/get-live-scratchpad-path.ps1`
  - Returns the paired `YYYY-MM-DD_session_NNN_live.md` path for a canonical session insight file.
- `scripts/validate-memory-layout.ps1`
  - Verifies required paths, canonical/live pairing, delta shape, and common health warnings.

## Runtime Health Checks

- Run `scripts/validate-memory-layout.ps1` after structural updates to the skill package or memory tree.
- Run `scripts/repair-orphan-live-scratchpads.ps1 -DryRun` periodically to see whether any live scratchpads lost their canonical pair.
- Use `scripts/validate-memory-layout.ps1 -Strict` when you want warnings to fail the check.

## Common Mistakes

- Dumping extraction results into user-facing replies.
- Making personality claims without evidence links.
- Storing sensitive details in public profile files.
- Creating a new session file every turn instead of reusing the active one.
- Writing every live delta directly into daily logs, profile files, or methodology files before consolidation.
- Generating monthly interviews proactively when the user did not ask.

## Failure Handling

- If a required file, tool, token, permission, or network precondition is missing, say exactly what is missing and what the user needs to provide or enable.
- If the preferred path is unavailable, fall back to the closest supported workflow and explain the tradeoff.
- If the result is partial or low confidence, label it clearly instead of presenting it as complete.

## Checkpoints

- Pause for user confirmation before destructive, sensitive, high-cost, multi-target, or irreversible actions.
- For low-risk read-only or single-target work, proceed directly and summarize what was done.

## Output Format and Examples

- Prefer copy-paste-ready output instead of abstract advice alone.
- Include a short example when helpful, such as a command block, checklist, table, path list, or next-step list.
- State assumptions, blockers, limitations, and verification status explicitly.
