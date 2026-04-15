# Memory File Layout

## Root

`C:\Users\MACHENIKE\memory`

```text
memory/
  00_system/
  01_profile/
  02_daily_logs/
  03_conversation_insights/
  04_methodologies/
  05_philosophy/
  06_evidence_index/
  07_assets/
  08_workflow_diagnostics/
  09_monthly_interviews/
  10_sensitive/
```

## Folder Semantics

### 00_system

Runtime rules that should be cheap to load at the start of a conversation.

- `memory_protocol.md`
- `update_rules.md`
- `dimension_definitions.md`

### 01_profile

Canonical user model files. Prefer updating these instead of creating duplicate summaries elsewhere.

- `master_profile.md`
- `life_ledger.md`
- `collaboration_preferences.md`
- `trait_map.md`
- `value_map.md`
- `aesthetic_preferences.md`
- `communication_style.md`

`life_ledger.md` is the top-level 13-dimension人生账本索引. It should summarize current reads, evidence refs, sensitive refs, confidence, phase scope, open gaps, and next sampling prompts without repeating raw sensitive text.

### 02_daily_logs

Day-level rollups.

- Path pattern: `02_daily_logs/YYYY/YYYY-MM-DD.md`
- One file per day
- Summarizes major events, linked sessions, insights, methodologies, principles, and updates

### 03_conversation_insights

Conversation-level records.

- Path pattern: `03_conversation_insights/YYYY/YYYY-MM-DD_session_NNN.md`
- Optional paired live path: `03_conversation_insights/YYYY/YYYY-MM-DD_session_NNN_live.md`
- `NNN` is zero-padded
- One active file per live conversation unless continuity is lost
- The canonical file stores consolidated conversation memory
- The `_live.md` file stores pending deltas and may be absent for legacy sessions
- If a `_live.md` file exists, its paired canonical session file must also exist

### 04_methodologies

Reusable working methods grouped by theme.

- `workflow_patterns.md`
- `decision_patterns.md`
- `execution_patterns.md`
- `problem_solving_patterns.md`
- `writing_patterns.md`

### 05_philosophy

Abstracted principles and models that remain grounded in real evidence.

- `abstract_principles.md`
- `cognitive_models.md`
- `behavior_principles.md`
- `personal_thoughts_index.md`

### 06_evidence_index

Lookup tables for why specific profile claims exist.

- `trait_evidence_index.md`
- `preference_evidence_index.md`
- `value_evidence_index.md`

### 07_assets

Archived material buckets.

- `copywriting/`
- `prompts/`
- `scripts/`
- `plans/`
- `chat_extracts/`
- `decisions/`
- `ideas/`
- `checklists/`
- `reviews/`
- `code_snippets/`

### 08_workflow_diagnostics

Recurring process pain and upgrade history.

- `recurring_workflow_issues.md`
- `optimization_suggestions.md`
- `process_upgrade_history.md`

### 09_monthly_interviews

Only create files here when the user explicitly requests a monthly interview outline.

- Path pattern: `09_monthly_interviews/YYYY-MM_monthly_interview_outline.md`

### 10_sensitive

Protected information buckets.

- `finance_sensitive.md`
- `relationships_sensitive.md`
- `privacy_sensitive.md`
- `vulnerability_sensitive.md`

## Naming Defaults

- Session IDs: `SESSION-YYYYMMDD-NNN`
- Delta IDs: `DELTA-YYYYMMDD-NNN-XXX`
- Trait IDs: `TRAIT-...`
- Preference IDs: `PREF-...`
- Value IDs: `VALUE-...`
- Method IDs: `METHOD-...`
- Philosophy IDs: `PHIL-...`
- Asset IDs: `ASSET-...`
- Workflow IDs: `WFLOW-...`
- Sensitive IDs: `SENS-...`

Use stable IDs when cross-linking entries across files.
