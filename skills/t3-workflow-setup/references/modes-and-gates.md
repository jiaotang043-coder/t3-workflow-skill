# T3 Modes, Advisor Gates, and Workflow Boundaries

## Interactive Modes (`/handoffs`)

| Mode | Pipeline | Output Location | Best For |
| --- | --- | --- | --- |
| `chat` (Gemini 对话) | User -> Gemini -> User | `/handoffs` timeline | Quick Q&A, scoping, brainstorming without spending Codex/Claude quota |
| `draft` (双人出稿) | User -> Gemini brief (<= 380 chars) -> Codex draft (`gpt-6.3-astra`) -> Gemini acceptance (`通过` / `返工`) | `/handoffs` + `Tasks/<task_id>.md` | Routine Chinese/English copywriting, technical docs, structured deliverables |
| `team` (三方出稿) | User -> Gemini brief with anonymized A/B options -> Claude `visual_or_tone` review (<= 180 chars) -> Codex draft -> Gemini acceptance | `/handoffs` + `Tasks/<task_id>.md` | High-stakes hooks, tone decisions, scripts where style direction matters |

Notes:

- Check **接上一轮** (`continue: true`) to pass a bounded summary of the last completed task (`data/dialog-context.json`, max 3200 chars) as reference context only.
- Click **新对话** when switching topics so stale context is not carried forward.

## CLI Handoff Commands

For file-based tasks in `Tasks/`:

```cmd
TriBody.cmd preview brief.md
TriBody.cmd executor brief.md
TriBody.cmd advisor review.md visual_or_tone
TriBody.cmd advisor review.md major_plan_fork
TriBody.cmd advisor review.md rework_arbitration
TriBody.cmd accept T-XXXXXX notes.md
```

## Advisor Gate Policy (Claude Protection)

Claude shares its quota pool in Antigravity with Antigravity-hosted GPT. Enforce these guardrails:

1. **Allowed gates only**: `visual_or_tone`, `major_plan_fork`, `rework_arbitration`.
2. **Brief cap**: Plain UTF-8 text <= 3072 bytes (`<= 3 KB`), anonymized with at least two concrete options (A/B) and evaluation criteria.
3. **5-hour budget**: Default max 3 advisor calls per 5-hour window (max 2 when quota is unknown); pause automatic advisor routing when remaining quota drops below 30%.
4. **Critical override**: For high-stakes projects, explicitly pass `--priority critical` or `gate --override` so the override is logged in the 5-hour ledger.

## Optional 4-Party Review Pattern (With Muse)

When running media or creative production that includes Muse alongside Gemini, Codex, and Claude:

- **Original-prompt gate**: Pass the verbatim user prompt (`【主创原话】...【原话结束】`) before dispatching blind initial judgments so no agent is steered by a summary.
- **Pre-review 1**: Codex checks engineering/technical specs and audits what was missed (deadlines, formats, conversion paths); Muse checks visual framing, captions, and 360px small-screen legibility.
- **Pre-review 2**: Gemini reviews the full artifact (audio + video + pacing + facts) before escalating to final review.
- **Final review (weighted 3/3/2/2)**: Codex (3), Gemini (3), Claude (2), Muse (2). Require all 4 independent receipts, >= 3 approvals with >= 6/10 weight, external reviewers (Gemini + Claude) mean >= 85, gap <= 10, every sub-score >= 15/20, and zero unresolved blockers. Invoke Claude once on the final candidate via <= 3 KB text summary without disclosing other reviewers' scores. Require concrete timestamps/evidence for any Claude veto.

## Anti-Tunnel-Vision Mutual-Challenge Rules

To prevent multi-agent teams from over-optimizing a single local deliverable while missing larger timing windows or multi-item strategies:

- **Coordinator (Gemini)**:
  1. Open every planning meeting by reporting upcoming 72-hour to 7-day calendar/event windows before discussing single-item edits.
  2. Propose at least 2 higher-leverage alternative or batched/staggered combinations outside the narrow prompt.
  3. Explicitly challenge at least 1 implicit assumption in the brief or user request with opportunity-cost reasoning and a concrete counter-proposal.
  4. Require a devil's-advocate counter-example before closing any consensus.
- **Executor (Codex)**:
  1. Include 1 global-leverage proposal (timing, cadence, asset reuse, or cross-channel synergy) alongside local execution feedback.
  2. Check "what is missing" (missed windows, formats, or monetization/retention paths) in addition to correctness.
  3. Reject and request cadence re-planning whenever local single-item optimization conflicts with global ROI.
- **Researcher (Muse)**:
  1. Deliver at least 1 unasked blind-spot opportunity plus 1 counter-example that challenges the team's default assumption on every research pass.
  2. On time-sensitive events, report both peer publishing cadence/staggering evidence and failure/throttling counter-examples (never cherry-pick supporting examples only).

## Dual-Track Parallel Operation

- Because `/api/command` serializes interactive jobs with a single lock, run a second independent track (e.g., Hub leading Track 2 while Executor is busy on Track 1) in a separate task directory, a separate T3 task ID (`TriBodyStore.create_task`), ephemeral read-only `codex exec` calls, and a dedicated Muse side-chat (`新旁聊`).
- Use a dedicated git worktree runner (e.g., Orca) when two tracks must edit the same code repository concurrently.
