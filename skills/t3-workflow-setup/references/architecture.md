# T3 Local Architecture Reference

T3 builds on top of `AFangTeam/TriBody-Agents` (Python 3.10+ zero-dependency backend, 3D orbital HUD, and Cockpit) with a Windows-ready local orchestration layer that bridges Antigravity CLI, local Codex CLI, optional Muse Code, and a WebView2 desktop shell.

## Core Modules

| File | Responsibility |
| --- | --- |
| `TriBody.cmd` | Windows launcher. Strips API key env vars, auto-locates `OpenAI.Codex` Appx `codex.exe` (`TRIBODY_CODEX`) and `OpenAI.CodexPrimaryRuntime` `python.exe` (fallback `TRIBODY_PYTHON`), sets `PYTHONUTF8=1`, and invokes `local_entry.py`. |
| `local_entry.py` | Local CLI and HTTP entry point (`127.0.0.1:8765`). Supports `serve`, `start`, `stop` (via `data/local-stop.flag`), `connect`, `check`, `calibrate`, `chat`, `status`, `accept`, `advisor`, `executor`, `preview`, `muse-login`, `muse-status`, `muse-stdin`, `muse`, and interactive `menu`. |
| `agy_link.py` | Bounded single-turn Antigravity CLI wrapper (`--settings '{"useG1Credits":false}'`, `--disable-slash-commands`, `--output-format json`, `--print-timeout 120s`). Reads Windows registry loopback proxy into child `HTTPS_PROXY`, retries transient network errors on metadata calls, and rejects replies if `Failed to resolve model flag` appears in logs. |
| `model_bridge.py` | Role adapter for Hub (Gemini), Executor (Codex `gpt-6.3-astra`), and Advisor (Claude). Enforces 3072-byte UTF-8 brief limit from `Tasks/`, enforces `LocalStore` sandboxed `codex.exe` command construction, and implements `discover`, `selfcheck`, `execute`, and `advise`. |
| `dialogue.py` | Interactive command runner behind `/api/command`. Serializes jobs with a threading lock, supports `chat` / `draft` / `team` modes, optional `continue` context carry-over (`data/dialog-context.json`), writes drafts to `Tasks/<task_id>.md`, and triggers independent Gemini acceptance. |
| `calibration.py` | Concurrent read-only quota calibrator. Queries Antigravity (`agy usage --json`) for Gemini and Claude/GPT shared pool, and queries Codex via JSON-RPC over `codex app-server --listen stdio://` (`account/rateLimits/read`), selecting the tightest remaining window. |
| `exchanges.py` | Extends `TriBodyApp` HTTP handler with loopback-only `/handoffs`, `/live`, `/api/handoffs`, `/api/live`, `/api/command`, `/api/calibrate`, and `/api/muse-note`. Enforces `Host`, `Origin`, `Sec-Fetch-Site`, and `X-TriBody: local` headers, and redacts API keys, tokens, emails, and home paths before saving to `data/exchanges/`. |
| `live_view.py` | Real-time call status and read-only evidence matcher. Records call timing in `data/call-status/`, matches Gemini/Claude replies against local Antigravity `conversation_summaries.db` metadata (no transcripts read), and verifies Codex draft files in `Tasks/`. |
| `muse_link.py` | Opt-in SHA-256 verified bridge for `data/muse-bin/muse.exe` (`verified.txt`). Strips all API keys, checks login via `usage --json`, and runs isolated text-only `exec` handoffs. |
| `desktop/T3.cs` | Minimal C# WinForms + WebView2 wrapper compiled into `T3.exe` (`/handoffs`) and `T3Live.exe` (`/live`). Auto-starts `TriBody.cmd start` if `127.0.0.1:8765` is down, disables DevTools/autofill, restricts navigation to loopback, and bridges desktop buttons (`Tasks` folder, project terminal, Muse auth). |

## Directory Layout

```text
TriBody-Agents/
├── TriBody.cmd
├── local_entry.py
├── agy_link.py
├── model_bridge.py
├── dialogue.py
├── calibration.py
├── exchanges.py
├── live_view.py
├── muse_link.py
├── desktop/            # T3.cs, T3.exe, T3Live.exe, WebView2 DLLs
├── web/                # index.html, handoffs.html, live.html, orbit.html, widget.html
├── tribody/            # Upstream TriBody Python package
├── scripts/            # setup/start/verify/privacy_audit scripts
├── templates/          # TASK_BRIEF.md, AGENTS_SNIPPET.template.md
├── Tasks/              # Local task briefs and generated <task_id>.md drafts (gitignored)
└── data/               # Runtime state, exchanges/, call-status/, T3-WebView/ (gitignored)
```

## Security and Isolation Guarantees

- **Loopback only**: Local command and calibration endpoints reject non-loopback requests and require `Origin: http://127.0.0.1:8765` (or `localhost:8765`) plus `X-TriBody: local`.
- **No credential forwarding**: API key environment variables are removed before spawning `agy`, `codex`, or `muse`.
- **No shell injection**: All child processes are invoked with explicit argument arrays (`subprocess.run([...])`) and `CREATE_NO_WINDOW`.
- **Redacted logs**: `exchanges.safe_text` masks bearer tokens, `sk-*`, `gh*_*`, `AIza*`, email addresses, and user home directories, capping stored messages at 4000 characters.
