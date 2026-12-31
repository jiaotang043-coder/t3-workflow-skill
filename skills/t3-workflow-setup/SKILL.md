---
name: t3-workflow-setup
description: Set up, verify, and operate the T3 (TriBody-Agents) local multi-agent workflow with Gemini as Hub, Codex as Executor, Claude as gated Advisor, and optional Muse integration. Use when a user wants to install or configure T3 locally on Windows/macOS/Linux, bridge Antigravity CLI and local Codex CLI, calibrate multi-model quotas, launch the T3 Cockpit and Handoffs/Live views, or troubleshoot local T3 orchestration.
---

# t3-workflow-setup

Set up and operate the T3 (TriBody-Agents) local multi-agent orchestration workflow on a developer machine without exposing API keys or personal logs.

## When to Use

- Setting up a local T3 (TriBody-Agents) three-body collaboration workspace from scratch
- Configuring Windows local launchers (`TriBody.cmd`, `local_entry.py`, WebView2 desktop wrapper) on top of `AFangTeam/TriBody-Agents`
- Connecting Antigravity CLI (Gemini + Claude) and local Codex CLI (`gpt-6.3-astra` or `gpt-6.2-sol`) using existing subscription logins
- Running dual-provider quota calibration, interactive draft/team workflows, or live verification views
- Troubleshooting T3 local port, proxy, model resolution, or quota gate issues

## Role Division and Modes

T3 separates work across three core roles (plus optional Muse handoff) to protect scarce advisor quota:

- **Hub (Gemini)**: User-facing coordinator via Antigravity CLI. Defines goals, writes briefs, and performs independent acceptance review.
- **Executor (Codex)**: Local `codex exec` worker (Astra 6.3 for Codex Pro, or Sol 6.2 / Astra 6.3 for Codex Plus). Handles multi-file edits, drafting, data processing, and tests in a sandboxed workspace.
- **Advisor (Claude)**: High-threshold reviewer via Antigravity CLI. Only receives <= 3 KB anonymized text briefs for three gates: `visual_or_tone`, `major_plan_fork`, and `rework_arbitration`. Never assign routine coding, debugging, or raw repository reads.

Three built-in interactive modes in `/handoffs`:

- **chat (Gemini 对话)**: Direct Gemini response only; no handoff.
- **draft (双人出稿)**: Gemini writes a brief (<= 380 chars) -> Codex produces the draft in `Tasks/<task_id>.md` -> Gemini runs independent pass/rework acceptance.
- **team (三方出稿)**: Same as `draft`, plus an anonymized A/B brief sent to Claude for `visual_or_tone` review before Codex drafts.

For full architecture and module breakdown, read `references/architecture.md`. For gating rules and optional 4-party review, read `references/modes-and-gates.md`.

## Steps

### 1. Probe the Local Environment First

Run a read-only probe before writing any configuration. Never infer subscription tiers from file presence.

```bash
python3 -m tribody probe --json
```

On Windows, verify:

- Python 3.10+ (or Codex-bundled `OpenAI.CodexPrimaryRuntime` Python via `TRIBODY_PYTHON`)
- Antigravity CLI (`%LOCALAPPDATA%\agy\bin\agy.exe` or `agy` on PATH)
- Local Codex CLI (`codex` on PATH or `OpenAI.Codex` Appx `app\resources\codex.exe` via `TRIBODY_CODEX`)

### 2. Confirm Subscription Tiers Once

Ask the user once for any unknown tier:

- Gemini tier: Plus or Pro
- Codex tier: Plus or Pro (Pro automatically uses Astra 6.3; only Plus chooses between Sol 6.2 for quota saving or Astra 6.3 for contract/media checks)

Keep default approval boundaries for destructive changes, publishing, external messages, credentials, and billing.

### 3. Configure TriBody and Local Rules

Run the matching configure command (add `--enable-antigravity` only if the user opts in to auto-sync):

```bash
python3 -m tribody configure --codex-tier pro --gemini-tier plus
```

Verify the saved profile and run the isolated setup check:

```bash
python3 -m tribody status --json
python3 scripts/verify_setup.py
```

### 4. Authenticate Without API Keys

Strip `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, and `META_API_KEY` from the T3 launcher environment so every CLI uses its subscription OAuth session (`--settings '{"useG1Credits":false}'` for `agy`).

- Log in to Antigravity interactively: `TriBody.cmd connect` (or `agy login`), then refresh models.
- Confirm Codex local sign-in works via `codex app-server --listen stdio://` or `TriBody.cmd calibrate`.

### 5. Launch and Verify Local Services

Start the loopback-only local server (`127.0.0.1:8765`):

- Windows: `TriBody.cmd start` (or double-click `desktop\T3.exe` for the WebView2 UI)
- macOS / Linux: `bash scripts/start.sh`

Run the bundled verification script to confirm health, routes, and privacy boundaries:

```bash
python3 scripts/verify_t3_local.py
```

Check the verified local endpoints:

- Cockpit: `http://127.0.0.1:8765/`
- Handoffs & Command Desk: `http://127.0.0.1:8765/handoffs`
- Live Evidence View: `http://127.0.0.1:8765/live`
- 3D Orbit HUD: `http://127.0.0.1:8765/orbit`

### 6. Calibrate Quotas and Run a Smoke Test

1. Run `TriBody.cmd calibrate` (or click "校准额度" in `/handoffs`) to fetch live windows concurrently from Antigravity (`agy usage --json`) and Codex (`account/rateLimits/read`).
2. Run a dry-run preview before real execution: `TriBody.cmd preview brief.md`.
3. Optionally run `TriBody.cmd` menu option `7` for a live echo check of Gemini and Claude.

### 7. Optional: Connect Web-Based Muse via `chrome-devtools-mcp`

When using web-based Muse instead of `muse.exe` CLI (or running parallel Track 2 research without touching the user's primary browser tabs):

1. Install a portable Node.js LTS runtime and `chrome-devtools-mcp` locally (no system-wide admin install needed).
2. Either enable `chrome://inspect/#remote-debugging` in Chrome 144+ (`--autoConnect --channel=stable`) **or** launch a dedicated loopback-only Chrome profile (`--remote-debugging-address=127.0.0.1 --remote-debugging-port=9223 --user-data-dir=<isolated-profile>`) and point `mcp_config.json` to `--browserUrl=http://127.0.0.1:9223` for zero-popup reconnects.
3. Always open a dedicated Muse side-chat (`新旁聊`) per track so Track 2 research never collides with Track 1 threads.

### 8. Enforce Blind Judgment and Mutual-Challenge Rules

For multi-party planning, creative reviews, or scheduling meetings, follow the upgraded anti-tunnel-vision rules in `references/modes-and-gates.md`:

- Sync the verbatim user request before collecting independent blind initial judgments (never leak the coordinator's preference or other agents' scores first).
- Enforce mutual hard commands: Coordinator opens with the 72h–7d calendar/window check, >= 2 out-of-box alternative combinations, and >= 1 reverse-challenge to implicit assumptions; Executor audits "what was missed" alongside correctness; Researcher brings >= 1 unasked blind-spot opportunity plus >= 1 counter-example.
- Keep Claude reserved for a single <= 3 KB text-only final review once drafts are locked (skip Claude on unanimous non-controversial early meetings when weekly quota < 50%).

## Gotchas

- **Silent model fallback**: Antigravity CLI may fall back to a default model if its catalog fails to load. Always inspect the log for `Failed to resolve model flag` and abort instead of accepting an unverified reply.
- **Windows local proxy**: Subprocesses often miss the system proxy on Windows. Read `HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings` (`ProxyEnable=1`, loopback `ProxyServer`) and inject `HTTPS_PROXY` with `NO_PROXY=localhost,127.0.0.1,::1` for the `agy` child process only.
- **Quota protection**: Claude shares its Antigravity pool with Antigravity-hosted GPT. Enforce the 5-hour gate cap (default max 3 calls, 2 if quota is unknown, pause below 30%) and keep briefs <= 3072 bytes.
- **Single-job lock**: The `/api/command` runner processes one interactive job at a time. For concurrent multi-track verification or isolated git worktrees, keep a parallel runner (such as Orca) alongside T3.
- **Privacy before Git push**: Runtime state in `data/` (including `data/exchanges/`, `data/call-status/`, `data/T3-WebView/`) and `Tasks/` must stay gitignored. Always run `python3 scripts/privacy_audit.py` before pushing.

For detailed Windows fixes and error codes, read `references/troubleshooting.md`.
