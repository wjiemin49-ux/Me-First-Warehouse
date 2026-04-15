# Update Rules

## Read Before Write

Before writing:

1. Read the current conversation.
2. Read only the memory slices relevant to the topic.
3. Check whether this is a continuation, reinforcement, contradiction, or new signal.

## Write Threshold

Write when at least one rule is met:

- emotionally strong
- highly reusable
- representative
- repeated across contexts
- decision-relevant
- collaboration-relevant
- methodology-worthy
- principle-worthy
- profile-worthy

## Extraction Order

When a conversation is dense, process in this order:

1. event archive
2. methodology
3. user profile
4. collaboration optimization
5. workflow diagnostics
6. asset archive
7. philosophy

## Session Continuity Rule

- On the first substantial turn of a live conversation, create or reuse the pair with `scripts/ensure-session-pair.ps1`.
- Prefer the explicit `-SessionPath` mode when continuity is already known.
- Keep both exact paths in working context and reuse them for later turns.
- If the conversation is resumed or compacted and the active path is no longer known, allocate a new session pair instead of guessing.

## Live Scratchpad Rule

- After each substantial response, append one concise delta with `scripts/append-live-delta.ps1` before updating canonical memory.
- Each delta should contain `delta_id`, `timestamp`, `trigger`, `change_type`, `summary`, `candidate_targets`, `sensitivity`, and `merge_status`.
- Live scratchpads are for in-flight changes only; do not turn them into transcript dumps.
- For finance, relationships, privacy, and vulnerability, store only redacted summaries plus `SENS-*` entry IDs in the live scratchpad.

## Consolidation Trigger Rule

- Consolidate pending deltas into canonical memory when any of these happens:
  - an explicit decision is locked
  - a stable preference or constraint changes
  - the topic shifts
  - a methodology candidate appears
  - sensitive content appears
  - three deltas are pending
- Before consolidation, inspect the paired live scratchpad with `scripts/inspect-live-deltas.ps1`.
- Three pending deltas trigger a consolidation review, not an automatic merge.
- When consolidation happens, update `last_consolidated_delta_id` and mark the merged deltas accordingly.

## Daily Log Rule

- Update the current day's daily log only during consolidation, when the conversation adds meaningful events, insights, or profile changes.
- Do not dump the whole conversation transcript.

## Confidence Upgrade Rule

### Low

- one signal
- early candidate
- weak or narrow evidence

### Medium

- repeated in more than one scenario
- evidence is directionally consistent

### High

- repeated across multiple scenarios or time periods
- collaboration impact is reliable
- evidence base is strong

## Evidence Rule

Every strong trait, preference, or value claim should carry:

- date
- scenario
- task
- quote or close paraphrase
- reasoning

## Sensitivity Rule

Send these categories to `10_sensitive` first:

- finance
- relationships
- privacy
- vulnerability

Elsewhere, store only:

- minimal summary
- `SENS-*` entry ID
- backlink to the sensitive file
- no raw sensitive text in live scratchpads or canonical session insights

## Duplicate Avoidance

- Prefer editing canonical files over making parallel summaries.
- Prefer appending under the right section over creating a new file.
- If two files would store the same fact, keep one canonical copy and one backlink.

## Monthly Interview Rule

- Do not generate monthly interview outlines proactively.
- Generate only on explicit request.
- Base the outline on the relevant month of stored memory.

## User-Facing Output Rule

- Never include extraction logs by default.
- Never paste stored profile data into normal replies unless the user asked.
- If the user asks to inspect memory, provide the relevant file path plus a concise summary.
