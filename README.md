# T3 Workflow Skill (`t3-workflow-setup`)

把经过实测调试的 **T3（TriBody-Agents）本地多 Agent 协作工作流** 打包成标准可复用 Skill，方便直接分享给他人，在本地快速搭建 **Gemini（中枢） + Codex（执行） + Claude（高门槛顾问） + 可选 Muse** 的三体协作环境。

## 给你的 Agent 一句话安装

把下面这句话发给 Codex / Gemini / Antigravity（支持 Agent Skills 的客户端）：

```text
请读取本仓库里的 skills/t3-workflow-setup/SKILL.md，按步骤帮我在本机搭建并验证 T3（TriBody-Agents）本地多 Agent 协作工作流。
```

或使用 `npx skills add` 一键安装：

```bash
npx skills add jiaotang043-coder/t3-workflow-skill --skill t3-workflow-setup
```

## 包含内容

```text
t3-workflow-skill/
├── README.md
├── LICENSE
├── .gitignore
├── push-to-github.ps1
└── skills/
    └── t3-workflow-setup/
        ├── SKILL.md                       # 核心引导与运行协议
        ├── references/
        │   ├── architecture.md            # Windows 本地桥接与模块架构
        │   ├── modes-and-gates.md         # 三种协作模式、Claude 三关口与四方复盘模式
        │   └── troubleshooting.md         # 代理、模型回退、额度校准与端口排障
        └── scripts/
            └── verify_t3_local.py         # 零依赖本地环境与接口巡检脚本
```

## 核心特性（基于本地实测沉淀）

- **零 API Key 暴露**：启动器主动剥离 `GEMINI_API_KEY` / `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` 等环境变量，全部复用已登录订阅账号（Antigravity CLI + 本地 Codex CLI）。
- **三种交互模式**：`Gemini 对话`、`双人出稿`（Gemini 简报 -> Codex 成稿 -> Gemini 独立验收）、`三方出稿`（增加 Claude `<= 3 KB` 匿名化文风评审）。
- **防榨干与防静默降级**：内置 Claude 5 小时三关口额度保护，以及 `Failed to resolve model flag` 日志拦截，避免静默回退到默认模型。
- **双源并发额度校准**：同时读取 Antigravity (`agy usage --json`) 与 Codex (`codex app-server --listen stdio://` -> `account/rateLimits/read`) 的实时窗口余量。
- **Windows 本地代理自适应与安全边界**：仅对 `agy` 子进程注入本机回环代理，HTTP 控制接口限制 `127.0.0.1:8765` + `Origin` + `X-TriBody: local`，交接日志自动脱敏。
- **强制发散与反向提意见铁律（防单点隧道视野）**：内置四方盲评、原题核对与三方互下硬约束（开场必报未来 72h 节点窗口、必提 ≥2 个跳出原题的组合方案、必反向挑战至少 1 个隐含假设、散会前强制唱反调），避免多 Agent 集体闷头修局部。
- **双轨并行与 Chrome DevTools MCP 接通网页版 Muse**：支持主执行器忙碌时并行推进独立第二任务（独立目录 + 独立 Muse 旁聊）；提供便携 Node.js + `chrome-devtools-mcp` 直连专用独立 Chrome（`127.0.0.1:9223`）的免弹窗接入方案。

## 本地前置依赖

1. [TriBody-Agents](https://github.com/AFangTeam/TriBody-Agents)（Python 3.10+，零第三方依赖）
2. Antigravity CLI (`agy`) 并完成 Google 订阅登录
3. 本地 Codex CLI (`codex`) 并完成登录

## 隐私与开源声明

本 Skill 仅包含通用工作流协议、架构文档与只读验证脚本，不包含任何个人任务日志、聊天记录、本地绝对路径或凭据。基于 MIT License 开源。
