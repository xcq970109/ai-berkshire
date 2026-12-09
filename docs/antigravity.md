# 在 Google Antigravity 中使用 AI Berkshire

本仓库已原生适配 **Google Antigravity**（云端环境 / Antigravity IDE / Antigravity App / `agy` CLI），并与原有的 Claude Code（`skills/`）和 Codex（`codex-skills/`）保持三端同源兼容。

## 目录结构

| 路径 | 作用 |
| :--- | :--- |
| `GEMINI.md` | Antigravity 自动加载的核心投研纪律、报告命名规范与原生工具/子代理约定 |
| `AGENTS.md` | 仓库布局、三端兼容与同步规范（Antigravity 与 Codex 共用） |
| `.agents/skills/*/SKILL.md` | 23 个由 `skills/*.md` 自动同步的投研 Skill + 1 个写作润色叠加层 `investment-memo-craft` |
| `.agents/environment.json` | 云端 Antigravity 新会话自动执行的环境安装脚本 |
| `.agents/hooks.json` | 生命周期钩子：默认开启 `SessionStart` 注入准确日期基准与漂移提醒；内置可选 `git-push-guard` |
| `scripts/sync-agy-skills.py` | 从 `skills/*.md` 重新生成 `.agents/skills/`（支持 `--check` 校验） |
| `scripts/install-agy-skills.sh` | 可选：将本仓库 Skill 安装到 `~/.gemini/config/skills/` 供其他仓库全局调用 |
| `requirements-tools.txt` | 本地可选辅助工具依赖（静态站构建与公众号归档） |

## 快速开始

### 1. 云端 Antigravity

新建云端会话连接本仓库即可，无需手动配置：

- `.agents/environment.json` 会自动安装 Python 与 `apps/financial-academy` 依赖。
- `GEMINI.md`、`AGENTS.md`、`.agents/skills/` 与 `.agents/hooks.json` 会自动被 Antigravity 发现并加载。

### 2. 本地克隆使用（macOS / Linux / Windows）

在本仓库目录内打开 Antigravity IDE / App，或在该目录运行 `agy`，Antigravity 会**自动发现 `.agents/skills/`、`GEMINI.md` 与 `AGENTS.md`**，无需复制文件。

- **只运行核心投研工作流**（`financial_rigor.py`、`report_audit.py`、`terminal_value.py`、`twstock_data.py`、`evals/`）：**零第三方依赖**，本机安装 Python 3.9+ 即可直接使用。
- **如需本地运行辅助工具**（`tools/build_site.py`、`tools/wechat_archive.py`），建议使用隔离虚拟环境安装（**不要**在本地执行云端专用的 `.agents/environment.json`）：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-tools.txt
```

- **如需在其他目录也能全局调用这些 Skill（可选）**：

```bash
./scripts/install-agy-skills.sh
```

## 维护与同步

修改 `skills/*.md` 后，请运行同步脚本保持三端一致：

```bash
python3 scripts/sync-agy-skills.py
python3 scripts/sync-codex-skills.py
```

只检查是否过期（不改写文件）：

```bash
python3 scripts/sync-agy-skills.py --check
python3 scripts/sync-codex-skills.py --check
```

## 生命周期钩子说明（`.agents/hooks.json`）

- **`session-date-and-drift`（默认启用）**：每次开启新会话时自动注入系统当前日期作为投研数据截止基准，并在 `.agents/skills/` 相对 `skills/*.md` 过期时提示同步。
- **`git-push-guard`（默认关闭）**：若希望在每次 `git push` 前自动检查 Skill 同步状态与研究报告索引是否过期，将 `.agents/hooks.json` 中 `git-push-guard.enabled` 改为 `true` 即可。
