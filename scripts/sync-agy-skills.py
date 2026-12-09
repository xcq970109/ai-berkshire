#!/usr/bin/env python3
"""Generate Antigravity skills (.agents/skills/*/SKILL.md) from skills/*.md."""

from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CLAUDE_SKILLS = ROOT / "skills"
AGY_SKILLS = ROOT / ".agents" / "skills"

# Curated trigger descriptions optimized for Antigravity progressive disclosure.
SKILL_DESCRIPTIONS: dict[str, str] = {
    "bottleneck-hunter": (
        "供应链瓶颈猎手（Supply Chain Bottleneck Hunter）。当用户要求分析某个科技/产业"
        "超级趋势（如 AI 算力、电网、半导体、机器人等）的全球供应链瓶颈、卡脖子环节与"
        "套利标的时使用。"
    ),
    "deep-company-series": (
        "《看懂XX公司》深度系列长文写作（3-8 篇）。当用户要求为某家公司系统化撰写多篇"
        "连载深度剖析系列（面向公众号/视频号等公开渠道，强调一手事实核查与改稿标准）时使用。"
    ),
    "dyp-ask": (
        "段永平问答模拟（Duan Yongping Q&A）。当用户想以段永平（大道至简）的商业本分、"
        "护城河、企业文化与长期价值投资视角探讨问题或做决策推演时使用。"
    ),
    "earnings-review": (
        "财报精读（一手资料单人深度版）。当用户要求精读某家公司指定季度/年度财报、"
        "业绩电话会纪要与附注变化（如“腾讯 2025Q4 财报精读”）时使用。"
    ),
    "earnings-team": (
        "财报精读多 Agent 团队版（四大师并行解读 + 编辑润色 + 读者评审）。当用户要求"
        "对某家公司财报进行团队化多视角拆解并产出可发布的公众号定稿时使用。"
    ),
    "era-alpha": (
        "时代α捕手（Era Alpha Hunter）。当用户要求围绕高增长核心赛道执行“认知地图 → "
        "核心问题 → 全方位验证 → 拐点持有纪律”四步法筛选高壁垒 α 企业时使用。"
    ),
    "eval-bench": (
        "投研自动化评测与基准测试（/eval-bench）。当用户要求对研报执行 L1/L2 去劣质检、"
        "校准裁判模型，或对比不同模型与 Harness 的 Benchmark 跑分时使用。"
    ),
    "financial-data": (
        "财务数据获取与交叉验证规范。当任何研究涉及美股、港股、A股或台股财务/行情取数、"
        "两源交叉校验（误差 >1% 标记）及 FinMind/东财/SEC/披露易数据源优先级时使用。"
    ),
    "income-investment": (
        "高股息与现金回报投资分析（Income Investment）。当用户评估某家公司分红/回购"
        "可持续性、真实自由现金流覆盖度、派息陷阱与长期收息组合配置价值时使用。"
    ),
    "industry-funnel": (
        "行业漏斗筛选（从全市场到 3 家终选标的）。当用户给出一个行业或投资主题，希望"
        "按多轮定量与定性漏斗逐步淘汰、精选出前 3 名核心价值标的时使用。"
    ),
    "industry-research": (
        "行业投资研究（产业链全景扫描 + 四大师个股分析）。当用户要求从主题/逻辑链出发，"
        "系统研究一个行业的市场空间、价值链利润分配、竞争格局与核心受益公司时使用。"
    ),
    "investment-checklist": (
        "巴菲特价值投资买入前 Checklist。当用户要求对单家或多家公司快速执行买入前"
        "结构化排雷、横向对比与通过/有条件通过/否决判定时使用。"
    ),
    "investment-research": (
        "个股深度投资研究（四大师完整版：巴菲特/芒格/段永平/李录）。当用户要求对某家"
        "上市公司开展全面、严谨、带精确工具验算与报告审计的深度投研报告时使用。"
    ),
    "investment-research-lite": (
        "个股投资研究精简版（四大师框架紧凑执行流）。当用户希望以更低上下文开销和更紧凑"
        "步骤完成一家上市公司的四大师综合研究、估值验算与审计时使用。"
    ),
    "investment-team": (
        "投研多 Agent 并行团队（四角色独立并行分析 + 汇总对抗）。当用户明确要求启动"
        "4 个并行子代理分别扮演段永平/巴菲特/芒格/李录视角深度研究一家公司并合成报告时使用。"
    ),
    "management-deep-dive": (
        "管理层纵深研究（买股票就是买人）。当用户要求深度评估某家公司 CEO、创始人或核心"
        "管理层的能力圈、资本配置历史、诚信度、激励机制与治理风险时使用。"
    ),
    "news-pulse": (
        "公司新闻脉搏与股价异动归因（4 路并行侦察）。当某家公司股价大涨大跌或突发重大"
        "新闻，用户要求快速梳理事件时间线、判断异动主因并评估是否触发投资论文重审时使用。"
    ),
    "portfolio-review": (
        "投资组合审视与优化（Portfolio Review）。当用户提供持仓清单与仓位比例，要求"
        "评估组合集中度、相关性风险、各标的估值安全边际与调仓建议时使用。"
    ),
    "private-company-research": (
        "未上市公司多 Agent 深度研究。当用户要求在公开信息稀缺条件下研究未上市独角兽"
        "或拟 IPO 公司（如字节跳动、SpaceX、Stripe、蚂蚁等）的商业本质与真实价值时使用。"
    ),
    "quality-screen": (
        "去劣筛选（7 条指标快速排雷）。当用户想用 7 项财务与商业质量硬指标对行业或"
        "候选股票池做快速初筛，淘汰非一流公司时使用。"
    ),
    "thesis-drift": (
        "投资论文漂移检测（Thesis Drift）。当用户要求对比同一家公司新旧两份研报或论文"
        "快照，严格区分“基本面事实变化”与“措辞/情绪漂移”时使用。"
    ),
    "thesis-tracker": (
        "投资论文长期追踪（买入后纪律系统）。当用户要求为已持仓或重点观察公司建立长期"
        "投资论文档案，或对照既定检验点检查最新财报/事件是否证伪原逻辑时使用。"
    ),
    "wechat-article": (
        "微信公众号深度文章协作（作者-编辑-读者三阶段）。当用户要求基于深度研究或底稿"
        "撰写、改写一篇去 AI 味、符合公开号规范且可直接发布的公众号长文时使用。"
    ),
}

INVESTMENT_TEAM_PRECHECK_RE = re.compile(
    r"### 第一步¾：WebSearch 权限预检.*?(?=^### 第二步：)",
    re.S | re.M,
)

INVESTMENT_TEAM_AGY_PRECHECK = """### 第一步¾：Antigravity 联网与子代理预检（关键 · 避免静默退化）

在启动 4 个并行研究子代理**之前**，先确认当前 Antigravity 会话具备联网检索能力，并严格选对子代理类型：

1. **联网可用性确认**：无需检查 Claude Code 专属的 `.claude/settings.local.json`。直接通过 `google_search` 执行一次轻量检索（例如查询目标公司最新股价/财报发布日期）确认联网畅通；若当前会话因网络限制无法联网，必须**立即向用户说明无法联网**，不要用训练知识冒充最新数据。
2. **子代理类型约束（极重要）**：调用 `invoke_subagent` 并行启动 4 位分析师时，**必须使用 `TypeName="self"`**（继承主代理完整联网与命令行验算工具），**严禁派发给内置的 `research` 子代理**（Antigravity 的 `research` 子代理运行在无网络的只读沙箱中，会导致退化为仅凭训练记忆作答）。

"""


def split_frontmatter(text: str) -> tuple[str | None, str]:
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    return text[4:end], text[end + 5 :].lstrip("\n")


def first_heading(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def yaml_quote(value: str) -> str:
    value = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{value}"'


def metadata_for(name: str, source_name: str, source_text: str) -> str:
    existing, body = split_frontmatter(source_text)
    description = SKILL_DESCRIPTIONS.get(name)
    if not description:
        if existing:
            match = re.search(r"(?m)^description:\s*(.+)$", existing)
            if match:
                description = match.group(1).strip().strip('"').strip("'")
        if not description:
            title = first_heading(body, name)
            description = f"AI Berkshire Antigravity skill: {title}. Source: skills/{source_name}."

    return (
        "---\n"
        f"name: {name}\n"
        f"description: {yaml_quote(description)}\n"
        "---\n\n"
    )


def adapt_source_body(name: str, body: str) -> str:
    if name == "investment-team":
        body, count = INVESTMENT_TEAM_PRECHECK_RE.subn(INVESTMENT_TEAM_AGY_PRECHECK, body, count=1)
        if count != 1:
            raise RuntimeError(
                "Expected WebSearch pre-check section in skills/investment-team.md was not found; "
                "update scripts/sync-agy-skills.py accordingly."
            )
    return body


def agy_body(name: str, source_name: str, source_text: str) -> str:
    _, body = split_frontmatter(source_text)
    body = adapt_source_body(name, body)
    note = (
        "## Antigravity Adapter Note\n\n"
        f"This skill is generated from `skills/{source_name}` so Claude Code, "
        "Codex, and Antigravity share one canonical workflow.\n\n"
        "- **User input**: Treat `$ARGUMENTS` as the user's request in the current conversation.\n"
        "- **Web research**: Map `WebSearch` → `google_search`, `WebFetch` → `google:browse` "
        "(use the `browser` subagent for JS-rendered or interactive IR/filing portals).\n"
        "- **Parallel multi-agent workflows**: Map `Task`, `Agent`, `TeamCreate`, `TaskCreate`, "
        "and `SendMessage` (`run_in_background: true`, `shutdown_request`) → `invoke_subagent` "
        "(launch all independent analysts concurrently in a single call) + `send_message` + "
        "`manage_subagents`. Always use `TypeName=\"self\"` for subagents that need web search "
        "or local Python tools; **never** delegate live web research to the offline read-only "
        "`research` subagent.\n"
        "- **Local tools & files**: Map `Bash`/`Read`/`Write`/`Edit` → `run_command`/`view_file`/"
        "`write_to_file`/`replace_file_content`. Run repository tools from the repo root using "
        "`python3 tools/...` (e.g., `python3 tools/financial_rigor.py`, `python3 tools/report_audit.py`).\n"
        "- **Baseline date & quality**: Confirm today's date with `date` (or the SessionStart hook "
        "notice), state the data cutoff date in the report header, cross-verify key numbers across "
        "two independent sources, and follow `GEMINI.md` and `AGENTS.md`.\n\n"
    )
    return note + body.rstrip() + "\n"


def main() -> None:
    check = "--check" in sys.argv[1:]
    unknown_args = [arg for arg in sys.argv[1:] if arg != "--check"]
    if unknown_args:
        joined = ", ".join(unknown_args)
        raise SystemExit(f"Unknown argument(s): {joined}")

    if not check:
        AGY_SKILLS.mkdir(parents=True, exist_ok=True)

    count = 0
    stale: list[str] = []
    for source in sorted(CLAUDE_SKILLS.glob("*.md")):
        name = source.stem
        source_text = source.read_text(encoding="utf-8")
        target_dir = AGY_SKILLS / name
        target = target_dir / "SKILL.md"
        content = metadata_for(name, source.name, source_text) + agy_body(
            name, source.name, source_text
        )
        if check:
            if not target.exists() or target.read_text(encoding="utf-8") != content:
                stale.append(str(target.relative_to(ROOT)))
        else:
            target_dir.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        count += 1

    if check:
        if stale:
            print("Antigravity skills are out of date:")
            for path in stale:
                print(f"  {path}")
            raise SystemExit(1)
        print(f"Checked {count} Antigravity skills in {AGY_SKILLS.relative_to(ROOT)}")
        return

    print(f"Generated {count} Antigravity skills in {AGY_SKILLS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
