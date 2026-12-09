# AI Berkshire — Antigravity 项目指令

> 本文件由 Antigravity 自动加载（与根目录 [`AGENTS.md`](AGENTS.md) 配合生效），承载 AI Berkshire 价值投资研究框架的核心投研纪律、报告规范与 Antigravity 原生执行约定。仅供学习与研究，不构成投资建议。

## 项目概述

AI Berkshire 是面向长期价值投资者的 AI 研究框架与工具集，基于**巴菲特、芒格、段永平、李录**四大师分析框架。
本仓库支持三端同源协作：

- `skills/*.md`：权威 Skill 源（Claude Code）
- `codex-skills/*/SKILL.md`：Codex 技能包（由 `scripts/sync-codex-skills.py` 生成）
- `.agents/skills/*/SKILL.md`：Antigravity 技能包（由 `scripts/sync-agy-skills.py` 生成）
- `tools/*.py`：精确财务验算、报告审计、台股/A股取数与索引工具
- `reports/`：投资研究报告输出目录

## 投研分析核心原则（最高优先级）

- **客观、客观、客观**：所有投研分析必须基于一手事实与可复核数据，严禁主观臆断。
- **严格区分事实与观点**：事实用数据与来源支撑；观点、推算与估值假设必须明确标注「观点」「推测」或「估计」。
- **不预设立场**：不预设看多或看空，先摆数据、再推逻辑、最后得结论；结论必须从证据中自然推出。
- **去主观口吻**：避免使用「我认为」「我觉得」「显然」等主观表述，改用「数据显示」「证据表明」「根据 XX 来源」。
- **强制正反两面**：每个核心判断都必须附带实质性反方论据（「但另一方面…」），让读者自行权衡。
- **诚实标注不确定性**：数据不足或无法核实时明确说明「不确定」或「数据缺口」，绝不编造数字或用训练记忆冒充最新数据。

## 报告语言、风格与质量闸门

- **语言与风格**：所有报告默认使用**中文**；直接、犀利、不说废话，不打太极，给出明确结论与关键假设边界。
- **日期基准**：研究开始前确认当天真实系统日期（`date`），以此作为「最新」股价、市值和财报的基准，并在报告头部写明**数据截止日期**。
- **双源交叉验证**：关键财务与市场数据至少来自两个独立来源（详见 `financial-data` Skill），两源偏差 > 1% 必须标注并核查口径（复权/增发/回购/币种/汇率）。
- **精确工具验算（禁止心算）**：
  - 市值、PE/ROE、跨源校验、三情景估值统一调用 `python3 tools/financial_rigor.py ...`
  - 终值与折现率敏感性校验调用 `python3 tools/terminal_value.py ...`
  - 台股行情/月营收/估值调用 `python3 tools/twstock_data.py ...`
  - 报告落盘后运行 `python3 tools/report_audit.py extract` 与 `verdict` 完成审计，未通过审计仅视为草稿。
- **评分与点评**：评分使用 `★` 符号（`★1-5`，不含半星），适当穿插巴菲特/芒格/段永平/李录的针对性点评。

## 报告目录结构与命名规范

公司相关报告按**公司名**建子目录放入 `reports/{公司名}/`，行业/主题/组合/多公司报告放 `reports/` 根目录：

| Skill | 文件命名格式 | 示例 |
| :--- | :--- | :--- |
| `investment-team` | `{公司名}/` 目录含 4 个视角 + `最终报告.md` | `reports/拼多多/最终报告.md` |
| `investment-research` / `-lite` | `{公司名}-research-{YYYYMMDD}.md` | `reports/腾讯/腾讯-research-20260408.md` |
| `investment-checklist` | `{公司名}-checklist-{YYYYMMDD}.md` | `reports/腾讯/腾讯-checklist-20260408.md` |
| `industry-research` | `{行业名}-industry-{YYYYMMDD}.md`（根目录） | `reports/核电-industry-20260409.md` |
| `industry-funnel` | `{行业名}-funnel-{YYYYMMDD}.md`（根目录） | `reports/AI算力-funnel-20260509.md` |
| `private-company-research` | `{公司名}-private-{YYYYMMDD}.md` | `reports/字节跳动/字节跳动-private-20260408.md` |
| `earnings-review` | `{公司名}-earnings-{期间}.md` | `reports/腾讯/腾讯-earnings-2025Q4.md` |
| `earnings-team` | `{公司名}/` 含 4 视角 + 底稿 + 公众号定稿 | `reports/腾讯/腾讯-earnings-2025Q4.md` |
| `thesis-tracker` | `{公司名}-thesis.md`（长期维护） | `reports/腾讯/腾讯-thesis.md` |
| `portfolio-review` | `portfolio-latest.md`（根目录，持续更新） | `reports/portfolio-latest.md` |
| `management-deep-dive` | `{公司名}-management-{YYYYMMDD}.md` | `reports/腾讯/腾讯-management-20260409.md` |

## Antigravity 原生执行约定

- **工具映射**：
  - 联网检索与公开财报读取优先使用 `google_search` 与 `google:browse`；需要交互或 JS 渲染的 IR 页面/港交所披露易/巨潮网页可使用 `browser` 子代理。
  - 本地脚本运行、文件读写使用 `run_command`、`view_file`、`write_to_file`、`replace_file_content`。
- **多 Agent 并行研究（关键）**：
  - 执行 `investment-team`、`earnings-team`、`news-pulse`、`private-company-research` 等并行多视角任务时，使用 `invoke_subagent` 在单次调用中并行启动多个 **`TypeName="self"`** 子代理，并通过 `send_message` / `manage_subagents` 汇总。
  - **严禁将需要联网检索或调用本地计算工具的子任务派发给 `research` 子代理**（Antigravity 的 `research` 子代理运行在无网络的只读沙箱中）。
- **忽略 Claude 专属权限文件检查**：不要因为缺少 `.claude/settings.local.json` 而中断研究；直接验证当前会话的 `google_search` / 工具可用性即可。
- **工具路径**：优先在仓库根目录以相对路径运行 `python3 tools/...`；云端环境已预建 `~/ai-berkshire` 软链接以兼容旧路径写法。

## 索引、同步与 Git 纪律

- **仓库与目标分支（重要）**：本仓库 `xcq970109/ai-berkshire` 是个人 Fork，**所有 PR、合并与推送的目标仓库和目标分支必须指向 `xcq970109/ai-berkshire` 的 `main`**，严禁默认指向原上游 `xbtlin/ai-berkshire`：
  - 使用 `gh` 创建 PR 时必须显式指定：`gh pr create --repo xcq970109/ai-berkshire --base main --head <当前分支>`。
  - 提供网页端建 PR 链接时使用显式对比地址：`https://github.com/xcq970109/ai-berkshire/compare/main...xcq970109:ai-berkshire:<分支名>?expand=1`。
- **修改 `skills/*.md` 后**：运行 `python3 scripts/sync-agy-skills.py` 和 `python3 scripts/sync-codex-skills.py` 保持多端同步（验证用 `--check`）。
- **推送报告前必做**：运行 `python3 tools/reports_index.py` 刷新 `reports/README.md`、`reports/index.json` 和 `README.md`；推送前先 `git pull --rebase origin main`；不要提交中间草稿（如 `data_collection.md`）。
- 新建**专题目录或筛选池目录**需登记进 `reports/_index/config.json`，否则会被识别为公司目录。
- 报告完成后主动询问用户是否提交并推送到 GitHub。

## 研究偏好（暂从 `ai_CLAUDE.md` 迁移，待后续按个人需求微调）

- **关注方向**：长期价值投资、重仓集中持有，重点关注中国互联网、消费与 AI 产业链。
- **沟通习惯**：直接指出错误、不要委婉或强行辩护；用户质疑判断时应基于证据认真重估；不要机械复述已完成的 diff；宁可做深做准，不要为了速度牺牲严谨性。
