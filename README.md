# Personal Skill Hub / 跨设备 Skill 管理中心

> Owner: `SUMUXINS` · Version: `0.1.0` · Source of truth: **GitHub 私有仓库**

本仓库是一个可复制、可审计的 Mac + Windows + Codex Skill 库，并附带 ChatGPT 端的私有技能插件。**仓库同步不代表 ChatGPT 或 Codex 自动部署，必须分别执行对应安装/更新步骤。**

做小红书 KOS 视频时，可以从 [剪辑工作流](docs/kos-editing.md) 找粗剪、剪映包装、素材库和数字人分镜的入口。

## 0. 这套系统实际能做什么

- Mac、Windows：从同一私有仓库取得固定版本的 `web-search`，安装到当前用户的 `$HOME/.agents/skills/web-search`（Codex 全局用户级 Skill）。
- 上游版本：`manifest.json` 固定 GitHub commit 和 `SKILL.md` SHA-256；手动审核后才能升级。
- ChatGPT：使用一个可上传/保存的 **skills-only 插件**提供联网检索流程。ChatGPT 使用它所具备的搜索能力，不会在网页端执行 `belt`。
- 安全：安装前校验 SHA-256，已有同名 Skill 会备份；不在仓库里保存 `belt` 登录凭据或密钥。

## 1. 先准备基础软件（每台电脑一次）

| 软件 | Mac | Windows |
|---|---|---|
| Git | `git --version` 检查；未安装时装 Xcode Command Line Tools 或 Git | 安装 Git for Windows |
| Python 3.9+ | `python3 --version` | `py -3 --version` |
| GitHub CLI (`gh`) | `brew install gh` | `winget install --id GitHub.cli -e` |
| belt CLI | `brew install inference-sh/tap/belt` | `irm https://cli.inference.sh/install.ps1 \| iex`（在 PowerShell 运行，竖线不需反斜杠） |

每台电脑都要 `gh auth login`（访问私有仓库）与 `belt login`（Tavily/Exa 服务）。**两者是不同的登录步骤**。`belt` 可能涉及 inference.sh 账号用量或计费，具体以服务提供方页面为准。

## 2. 首次建立 GitHub 私有仓库（选一台电脑完成）

先解压本项目 ZIP。不要把外层 ZIP 文件作为一个大文件提交到 GitHub；应提交解压后的项目文件。

### Mac (Terminal)

```bash
cd /path/to/personal-skill-hub
gh auth login
git init -b main
git add .
git commit -m "Initialize personal skill hub with web-search"
gh repo create SUMUXINS/personal-skill-hub --private --source=. --remote=origin --push
```

### Windows (PowerShell)

```powershell
cd C:\path\to\personal-skill-hub
gh auth login
git init -b main
git add .
git commit -m "Initialize personal skill hub with web-search"
gh repo create SUMUXINS/personal-skill-hub --private --source=. --remote=origin --push
```

如果 `gh repo create` 报仓库已存在，请不要重建：先检查 `gh repo view SUMUXINS/personal-skill-hub` 和当前 Git remote，再决定是否推送到已有仓库。

## 3. 第一台电脑：部署 Codex Skill

### Mac

```bash
cd /path/to/personal-skill-hub
python3 scripts/hub.py verify
bash scripts/install-mac.sh
brew install inference-sh/tap/belt
belt login
python3 scripts/hub.py doctor
```

### Windows PowerShell

```powershell
cd C:\path\to\personal-skill-hub
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install-windows.ps1
irm https://cli.inference.sh/install.ps1 | iex
belt login
py -3 scripts/hub.py doctor
```

Windows 示例中的 `-ExecutionPolicy Bypass` 仅对这次启动的 PowerShell 进程有效，不会永久更改用户或系统级执行策略。请先检查脚本内容再执行。

**Codex 安装路径**：

- Mac：`~/.agents/skills/web-search/SKILL.md`
- Windows：`%USERPROFILE%\.agents\skills\web-search\SKILL.md`

Codex 中输入 `$web-search`。如果未出现，重启 Codex 或检查 Skill 选择器。

### belt 联网能力测试

在可联网、已授权的电脑上执行：

```bash
belt app run tavily/search-assistant --input '{"query":"official Codex skills documentation"}'
```

PowerShell 如遇引号转义问题，可以改为输入 JSON 文件：

```powershell
'{"query":"official Codex skills documentation"}' | Set-Content -Encoding ascii query.json
belt app run tavily/search-assistant --input query.json
```

如你的 `belt` 版本要求把 `--input` 的参数直接写为 JSON 字符串，请改用：

```powershell
belt app run tavily/search-assistant --input '{"query":"official Codex skills documentation"}'
```

先检查 `belt app run --help` 再调整命令，避免把返回错误当作安装失败。

## 4. 第二台电脑：克隆 + 安装

### Mac

```bash
gh auth login
git clone git@github.com:SUMUXINS/personal-skill-hub.git
cd personal-skill-hub
bash scripts/install-mac.sh
belt login
```

如果没有设置 SSH key，改用：

```bash
gh repo clone SUMUXINS/personal-skill-hub
```

### Windows PowerShell

```powershell
gh auth login
gh repo clone SUMUXINS/personal-skill-hub
cd personal-skill-hub
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install-windows.ps1
belt login
```

前提是两台电脑都已安装 `belt`。`gh` 获取私有仓库需要 GitHub 权限，`belt` 使用自己的登录凭据。

## 5. ChatGPT 部署

此项目提供 `chatgpt-plugin/personal-skill-hub/` 源码，使用：

```bash
python3 scripts/build-plugin.py
```

输出 `dist/personal-skill-hub-chatgpt.zip`，可用于 ChatGPT 的 Plugin Creator 或插件上传入口（取决于账号/工作区权限）。这里的插件**只有 `web-research` 工作流指引**，不会给 ChatGPT 提供 Tavily/Exa 工具、`belt` 命令或新的网页访问权限。

同一 ChatGPT 账号在不同设备使用相同已安装插件时，通常不需要在每台电脑上重新安装；具体以账号和工作区可用性为准。修改 GitHub 源码**不会自动更新已安装插件**；需要重新打包并发布新版本。

### 为什么不直接把上游 `web-search` 给 ChatGPT？

上游 SKILL.md 依赖 `Bash(belt *)`，ChatGPT 网页端通常不能运行你个人电脑的 CLI。将其直接复制过去会造成“看得到技能但无法执行”的问题。本仓库保留原版供 Codex 使用，同时为 ChatGPT 包装适配宿主搜索工具的 `web-research` 技能。未来如果要真正统一 Tavily/Exa 供应商，需要另外部署一个带鉴权的**远程 MCP 搜索服务**并在插件中声明，且单独管理凭据。

## 6. 后续日常更新

每台电脑（先更新仓库，再重新安装）：

**Mac**

```bash
cd /path/to/personal-skill-hub
git pull --ff-only
bash scripts/install-mac.sh
```

**Windows**

```powershell
cd C:\path\to\personal-skill-hub
git pull --ff-only
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install-windows.ps1
```

如需检查第三方上游更新（**不会自动覆盖**）：

```bash
python3 scripts/refresh_vendor.py
```

审核上游改动后，再运行：

```bash
python3 scripts/refresh_vendor.py --apply
python3 scripts/hub.py verify
# git diff 查看第三方 Skill 发生的变化，审查后 git add/commit/push
```

注意 `--apply` 会生成 `.backup` 本地副本，已经被 `.gitignore` 排除。需要手动审核第三方 Skill，尤其是命令执行、URL、身份认证与数据外传部分。

## 7. 目录结构

```text
personal-skill-hub/
├── README.md
├── manifest.json                     # 固定上游版本和 SHA-256
├── vendor/
│   └── inference-sh/web-search/
│       └── SKILL.md                  # 上游原版，不自行修改
├── scripts/
│   ├── hub.py                        # install / doctor / verify
│   ├── install-mac.sh
│   ├── install-windows.ps1
│   ├── sync-mac.sh                    # git pull + verify + reinstall
│   ├── sync-windows.ps1
│   ├── refresh_vendor.py             # 手动检查 / 升级
│   └── build-plugin.py               # 生成 ChatGPT 插件包
├── chatgpt-plugin/
│   └── personal-skill-hub/
│       ├── plugin.json
│       └── skills/web-research/
│           └── SKILL.md
└── .github/workflows/verify.yml      # CI 校验
```

## 8. 故障排查

- `SKILL.md checksum mismatch`：源文件被修改或损坏。检查 `git diff`，不要强制覆盖；如需自行改造，建立新技能，而不是无痕改动第三方源文件。
- `web-search` 不出现：执行 `python scripts/hub.py doctor`，确认目标路径；再重启 Codex。
- `belt: command not found`：CLI 未安装或 PATH 未刷新；安装并重开终端。
- `belt` 返回 401：`belt login`；403/429/5xx 需继续检查账号权限、额度、网络和服务状态。
- GitHub 403：检查 `gh auth status`、私有仓库权限与当前登录账号。
- `gh repo create` 失败：不要重复覆盖已存在的私有仓库，先检查仓库是否已创建。
- ChatGPT 网页能看到插件但无 Tavily：设计如此；当前插件为技能指引，不是 Tavily MCP 工具。

## 9. 安全约束

- GitHub 私有仓库也不能放密码、cookies、tokens、SSH 私钥、`belt` 或 `gh` 的登录配置。
- 安装脚本**不自动执行**第三方 SKILL.md 内的命令；它只复制已验证的文件。
- `belt` 运行联网搜索时，查询内容会发送给外部服务。不要提交公司内部文档、客户信息或未授权数据。
- CI 不运行搜索请求，不需要配置 GitHub Secrets。
- 不对 ChatGPT 账号或本机凭据进行自动迁移。

## 外部来源

- [Codex Skill 官方说明](https://learn.chatgpt.com/docs/build-skills)
- [ChatGPT Plugin 官方说明](https://developers.openai.com/plugins/concepts/plugins)
- [inference-sh/skills](https://github.com/inference-sh/skills)
- [belt CLI 安装说明](https://github.com/inference-sh/skills/blob/main/cli-install.md)
