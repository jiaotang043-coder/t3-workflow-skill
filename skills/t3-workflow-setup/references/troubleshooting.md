# T3 Local Troubleshooting Guide

## 1. Python or Codex Not Found on Windows

**Symptom**: `TriBody.cmd` prints `No Python runtime found` or `未找到本机 Codex`.

**Cause**: `TriBody.cmd` queries `Get-AppxPackage -Name OpenAI.Codex` and `OpenAI.CodexPrimaryRuntime*`. If Codex was installed outside Microsoft Store / Appx, or Python is a standalone install, auto-discovery may return empty.

**Fix**:

- Set `TRIBODY_PYTHON` to a valid Python 3.10+ executable (avoid Windows Store `WindowsApps` empty stubs).
- Set `TRIBODY_CODEX` to the absolute path of `codex.exe`.

## 2. Antigravity Model Silently Falls Back or Fails Resolution

**Symptom**: Error `型号未被确认，已拒绝使用可能来自默认模型的回答`.

**Cause**: `agy` could not load the remote model catalog and logged `Failed to resolve model flag`.

**Fix**:

1. Verify network and local proxy settings.
2. Run `agy login --status` and `agy models` directly in PowerShell.
3. Run `TriBody.cmd connect` (menu option `3`) to re-discover exact model IDs into `data/config.json`.

## 3. Windows Proxy Blocks Antigravity CLI

**Symptom**: `连接 Google 时网络中断或超时` even though the browser works.

**Cause**: CLI child processes do not always inherit Windows WinINET proxy settings.

**Fix**:

- `agy_link.agy_env()` automatically reads `HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings` when `ProxyEnable == 1` and `ProxyServer` is `127.0.0.1:<port>` or `localhost:<port>`, then sets `HTTPS_PROXY` and `NO_PROXY=localhost,127.0.0.1,::1`.
- If you use a non-loopback proxy or custom port, export `HTTPS_PROXY` explicitly before starting `TriBody.cmd`.

## 4. Port 8765 Already in Use

**Symptom**: `8765 端口已被占用，未关闭其他程序`.

**Fix**:

- Run `TriBody.cmd stop` (menu option `6`) to send the graceful stop signal (`data/local-stop.flag`).
- Wait for active jobs to finish before stopping. If another app owns port `8765`, inspect with `netstat -ano | findstr 8765`.

## 5. Quota Calibration Only Updates 1 or 2 Roles

**Symptom**: `仅更新了 N 个角色，其他来源暂不可用`.

**Checks**:

- **Gemini / Claude missing**: Confirm `agy login --status` and `agy usage --json` succeed.
- **Codex missing**: Confirm `TRIBODY_CODEX` points to a real `codex.exe` that supports `codex app-server --listen stdio://` and `account/rateLimits/read`.

## 6. Privacy Audit Before Sharing or Pushing to GitHub

Never commit `data/`, `Tasks/`, `.env*`, or personal project logs. Before any push:

```bash
python3 scripts/privacy_audit.py
```

Ensure `data/exchanges/`, `data/call-status/`, `data/T3-WebView/`, `data/dialog-context.json`, and `Tasks/*.md` are excluded by `.gitignore`.

## 7. Connecting Web-Based Muse via `chrome-devtools-mcp` on Windows

**Symptom**: `chrome-devtools` MCP cannot connect to Chrome (`Could not find DevToolsActivePort` or 60s timeout), or repeatedly asks for approval across restarts.

**Fix**:

- **No system Node.js**: Install portable Node.js LTS + `chrome-devtools-mcp` into a stable local folder (e.g., `~/.local/node` and `~/.local/chrome-devtools-mcp`) and reference their absolute paths in `~/.gemini/config/mcp_config.json`.
- **Using daily Chrome (Chrome 144+)**: Open `chrome://inspect/#remote-debugging`, check *Allow remote debugging*, keep Chrome in foreground on first connect, and click *Allow* once per MCP session (`--autoConnect --channel=stable`).
- **Zero-popup dedicated AI Chrome**: Launch an isolated profile bound strictly to loopback (`chrome.exe --remote-debugging-address=127.0.0.1 --remote-debugging-port=9223 --user-data-dir="%USERPROFILE%\.local\chrome-ai-profile"`), log in to Muse once, and switch `mcp_config.json` to `--browserUrl=http://127.0.0.1:9223`. Never expose remote debugging on `0.0.0.0`.
- **Always use a dedicated side-chat**: Click *New Side Chat* (`新旁聊`) per task so parallel tracks never interrupt each other's active Muse thread.
