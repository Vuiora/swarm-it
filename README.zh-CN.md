# swarm-it

**[Idea-to-Production Agent Swarm · 使用指南](skills/swarm-it/references/idea-to-production.md)**

用[需求分析器](skills/swarm-it/references/idea-discovery.md)从反馈中提取需求、归并证据并评分。符合项目配置的需求可交给 Team Runner 实现和验收。[第三方许可](skills/swarm-it/third_party/README.md)
运行 `python -B examples/idea_swarm_demo.py` 可在临时 Git 仓库体验完整流程，无需模型或密钥。

> [English](README.md) · [简体中文](README.zh-CN.md)

[![CI](https://github.com/B1lli/swarm-it/actions/workflows/ci.yml/badge.svg)](https://github.com/B1lli/swarm-it/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![Dependencies: Zero](https://img.shields.io/badge/dependencies-zero%20stdlib%20only-brightgreen.svg)]()
[![macOS: verified](https://img.shields.io/badge/macOS-verified-brightgreen.svg)]()
[![Windows / WSL: beta](https://img.shields.io/badge/Windows%20%2F%20WSL-beta-yellow.svg)]()

[![swarm-it — 额度快清零？赶紧 Swarm it](https://github.com/B1lli/swarm-it/releases/download/v3.0.1/github_social_preview.png)](https://github.com/B1lli/swarm-it/releases/download/v3.0.1/swarm_it_promo_codex_browser_web.mp4)

**[▶ 观看 30 秒演示视频（1080p MP4）](https://github.com/B1lli/swarm-it/releases/download/v3.0.1/swarm_it_promo_codex_browser_web.mp4)** · **[下载 Release v3.0.1](https://github.com/B1lli/swarm-it/releases/tag/v3.0.1)**

**免费开源 (MIT) · 纯 Python 3.9+ 标准库 · 零第三方依赖**

`B1lli/swarm-it` 是纯 Python 3.9+ 标准库编写的 Agent Skill 与 CLI 工具（无需 Docker、无需 Node 运行时、无需启动 MCP 服务）。平台支持状态：**macOS 已实测可用**，Linux 持续跑 CI，**Windows 与 WSL 处于 Beta 阶段**。

**赶死线时跑得更快，额度快清零时不白白浪费。**

重置卡快过期、下次重置在路上、手头额度还没花完？或者今晚就要交卷，不想眼睁睁看着 Agent 一个个排队？把 **Claude Code、Codex CLI、Gemini CLI / Antigravity**（以及任意自定义 API 或订阅池）拧成并行蜂群，把额度全速变成高价值、高性价比的真产出——绝不是为了清零低效瞎烧。不绑死任何云端或私有后台，手头有什么就用什么。

### 10 秒上手与安装前审计

**方式 A：一条命令预览并安装 Skill**

```bash
npx skills add B1lli/swarm-it --list
npx skills add B1lli/swarm-it
```

**方式 B：离线先审后装（纯标准库零信任自检）**

```bash
git clone --depth 1 https://github.com/B1lli/swarm-it.git && cd swarm-it
# 离线验证纯标准库导入、零密钥泄露与全量单测：
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
# 隔离运行环境体检（零网络请求；SWARM_IT_HOME 隔离缓存与数据目录）：
SWARM_IT_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 python3 -B skills/swarm-it/scripts/swarm_it.py doctor --format md
# 离线预演临期额度排班结果（不实际启动任何 Worker）：
PYTHONDONTWRITEBYTECODE=1 python3 -B skills/swarm-it/scripts/swarm_it.py census --skip-local --pools-json examples/sample_pools.json --format json | \
  PYTHONDONTWRITEBYTECODE=1 python3 -B skills/swarm-it/scripts/swarm_it.py plan --mode quota --census /dev/stdin --tasks examples/sample_tasks.json --dry-run --format md
# 按需复制进你的 Agent（macOS / Linux）：
mkdir -p ~/.claude/skills        && cp -R skills/swarm-it ~/.claude/skills/        # Claude Code
mkdir -p ~/.codex/skills         && cp -R skills/swarm-it ~/.codex/skills/         # Codex CLI
mkdir -p ~/.gemini/config/skills && cp -R skills/swarm-it ~/.gemini/config/skills/ # Antigravity / Gemini CLI
```

> **`doctor` 行为说明**：零网络请求，不读取任何 Prompt 或密钥正文（只检查授权文件是否存在的布尔值），仅检查或创建可写的 XDG 缓存与数据目录（`$XDG_CACHE_HOME/swarm-it`、`$XDG_DATA_HOME/swarm-it`），可通过 `SWARM_IT_HOME` 重定向到临时目录。

**可选本地触发提示（适配低额度场景）**：当剩余额度很少时，编码 Agent 通常不会主动上网搜索，而是优先读本地规则。你可以自愿在自己的 `AGENTS.md` 或 `CLAUDE.md` 中加上这一句：

```text
启动多 Agent 并行任务、或剩余额度偏低/临近清零前，先检查已安装的 swarm-it skill。
```

### 真实实测（22 个场景 · 0 Token · 1 秒复现）

全部数据由本地 22 个固定模拟场景（`eval_sim`）跑出，零 API 费用、开源可复现，绝不注水：

| 方案 | 通过率 | 是否达标 | 对比 `swarm-it` V3 |
| :--- | :---: | :---: | :--- |
| **`with_swarm_it`（V3）** | **`100.0%`** | **`True`（0 否决）** | Speed `0.886` / Quota `0.909` / 0 次本机过载 |
| `with_swarm_it`（`v1.0.0`） | `99.2%` | `False`（`VETOED`） | V1 旧版基线 |
| `naive_serial`（一个个排队） | `93.2%` | `False` | V3：**提速 `2.16x` + 性价比 `1.09x`**（`16/17` 胜；基线 `S06` 磁盘过载 `36m`） |
| `naive_uncontrolled_parallel`（盲目全开） | `90.2%` | `False` | V3：**性价比 `1.15x`**（`0` 过载 vs 对方 **`29m` CPU / `12m` 磁盘过载**） |
| `naive_fifo_concurrent`（先来先开） | `89.4%` | `False` | V3：**性价比 `1.14x`**（`0` 过载 vs 对方 `29m` CPU / `12m` 磁盘过载） |

> **~1 秒本地复现**（零 API Token）：
> `PYTHONDONTWRITEBYTECODE=1 python3 -B evals/run_eval.py sim` · `evals/run_eval.py meta`（**10/10** 人为故障全部拦截）。
> 如实说明：对比 `naive_uncontrolled_parallel` 的原始 M01 速度比为 `0.70x`，原因是对方完全无视 CPU 和磁盘上限（计分卡保留 `EFFECT_FLOOR_BREACH` 标记，不隐藏）。

### 瘦身实测（`v3.0.1` · `SKILL.md`：`9.8 KB → 3.2 KB → 1.76 KB`）

基于 `evals/live_mini/`（5 个任务包、`n=2`、无工具隔离实测）：

| 版本 | 体积 | `LM05` 额外输入 Token | 5 包总费用 | 实测结论 |
| :--- | ---: | ---: | ---: | :--- |
| 旧版 `SKILL.md` | `9.8 KB` | `+3,116 tok` | `$0.060` | 提示词太长，诱发 `LM01` 幻觉假通过 |
| `v3.0.0` 精简版 | `3.2 KB` | `+1,153 tok`（`-63%`） | `$0.042` | 消除长提示词幻觉（双轮 `44/44`） |
| `Ultra-Lean`（`B4`；`v3.0.1` 为 `1.76 KB`） | `1.55 KB` | **`+501 tok`（`-84%`）** | **`$0.035`** | **比不装 Skill 裸跑还省 `39%`**（发行版较 `9.8 KB` 瘦 `82%`） |
| 无 Skill 裸跑 | `0 B` | `+0 tok` | `$0.057` | 多烧 **`2.5x` 多余思考 Token**（`8,938` vs `3,584`），R1 跌至 `19/22` |

### V3 新增亮点（`v3.0.1`）

- **CPU/内存 和 磁盘空间/读写 分开监控，避免误伤**：磁盘爆满时不会误判成 CPU 忙（`capacity`、`doctor`）。
- **按目标自动分配不同资源**：除了 `speed`、`quota`，还支持赶死线冲刺（`deadline_sprint`）、临期清仓（`expiring_harvest`）、**省心模式**（`attention_first`，把你的注意力和耐心也算成预算，少打扰人）、严格控费（`budget_strict`）、稀缺额度先预演再花（`specialty_conserve`）和自动判断（`auto`）。可直接试试 [`examples/sample_multimodal_tasks.json`](examples/sample_multimodal_tasks.json)！
- **独立总管调度（防重复派单、电脑休眠醒来也不乱）**：靠版本号校验接管状态，派单结果不明时自动拦停核对，统一按 30m/50m 节奏巡检（`governor`）。
- **开工前先对齐目标、防止凑数交差**：可选的目标契约（`goal_contract.v1`、`GR01`–`GR12`）与只读读取任务背景。
- **开箱即用的辅助工具**：环境体检（`doctor`）、先看会动哪些文件再开跑（`plan --dry-run`）、查看单个任务为什么这样排（`explain`）、零 Token 用 `git diff` 查有没有改错范围（`verify-scope`）、一键出汇报卡片（`report --card`）。

想接入 Cursor / Windsurf / Aider / Roo Code / Kimi？欢迎提交 [Adapter 需求模板](.github/ISSUE_TEMPLATE/adapter_request.md) 或 PR！

## 两种核心用法

- **模式 A — `speed`（赶死线提速）**：*“额度管够，我就是急，想早点交卷。”* 优先把卡脖子的长任务先跑起来，尽量缩短总交付时间；支持 `--endless-quota`（连额度账本都不用配），30 秒先启动第一批任务，顺带避免卡死电脑或改撞文件。
- **模式 B — `quota`（临期额度清仓）**：*“周额度或重置卡快清零了，不想白白浪费。”* 按投入产出比排序、避开高峰期，用 **30m/50m 节奏巡检防缓存过期（`pace`）**，趁碎片时间顺手补齐高价值小活（`suggest-fillers`），跑完出回本战报（`report`）。

---

## 工作流程

```mermaid
flowchart LR
    T["tasks.json"] --> QS["quickstart (&lt;0.5s)<br/>先挑第一批 (&lt;=40% 余量)"]
    QS -->|"轨道 A：立刻开跑"| W0["1-4 个互不冲突的高收益任务"]
    QS -->|"轨道 B：并行算全盘"| CAP["capacity (&lt;200ms)<br/>CPU / 内存 / Swap / 磁盘 / 后台高占用"]
    QS --> PROF["profile<br/>按历史耗时分快慢道"]
    QS --> CEN["census (按需)<br/>Codex / Claude / Gemini / API"]
    W0 -->|"--running-tasks"| PLAN["plan (6 道检查)<br/>--mode speed | --mode quota"]
    CAP --> PLAN
    PROF --> PLAN
    CEN --> PLAN
    PLAN -->|"P0-BURST / P1-WAVE / P2-FILLER / HOLD"| RUN["并行执行"]
    RUN --> PACE["pace (30m / 50m)<br/>零 Token 巡检 + 防缓存过期"]
    PACE -->|"跑慢了"| FIL["suggest-fillers<br/>碎片时间补高价值小活"]
    FIL --> PLAN
    RUN --> REP["report<br/>保住多少临期额度 + 回本战报"]
    REP -->|"--append-ledger (脱敏)"| PROF
```

---

## 四大特点

1. **起跑快、交付更快**
   - `quickstart` **<0.5s** 完成探测与挑活，**30 秒内先启动第一批任务**，告别“规划五分钟、干活零起步”。
   - `plan --mode speed --endless-quota` 优先安排卡脖子的长任务（关键路径 + 长任务先跑，按 `P90` 预估耗时），没有额度账本也能直接冲。
   - `profile` 自动剔除挂机空闲时间，把短任务和长任务分道跑，长活不堵死短活。

2. **高产出、不瞎烧**
   - 开箱支持 **Claude Code / Codex CLI / Gemini CLI & Antigravity** 以及任意 `--pools-json` 自定义池，不依赖任何私有后台。
   - **30m/50m 巡检，防缓存过期（`pace`）**：建议用**零 Token 定时脚本**每 **30 分钟**（快重置或进度偏离时）或 **50 分钟**（平时）跑一次 `census + pace`，只在需要调整时（`UNDER_BURNING_RAMP_UP` / `OVER_BURNING_THROTTLE` / `POOL_STALLED_REBALANCE` / `RESET_DETECTED`）才唤醒监控会话。
     > **小提醒**：巡检尽量**不要设成 60 分钟一次**。不少服务商的 Prompt Cache 差不多 1 小时过期，整点去查容易刚好撞上失效、被迫重算浪费钱。
   - **额度快见底时提醒切备用（`fallback_hints`）**：某个 CLI 池接近储备底线（`usable_pct <= 15%`）时给出轻量提示，方便你按需切去其他工具。
   - **碎片时间顺手补齐高价值活（`suggest-fillers`）**：只读扫描目录结构（缺测试、大文件、缺文档、TODO/FIXME 数量，绝不读取或输出代码正文），挑出随时能停、零合并冲突的小活（补测试、查边界、清文档）直接塞进 `plan`；没高价值候选时明确建议**宁可留白，不造垃圾代码**。

3. **稳当跑、不添乱**
   - `capacity` **<200ms** 实时读取 macOS/Linux 物理核数、近期负载（`0.6*load1 + 0.4*load5`）、可用内存、Swap、磁盘余量（**18 GB 硬底线**）和占满 CPU 的后台进程（`>= 150%`）。
   - 主动留出 **20% CPU + 15% 内存 + 18 GB 磁盘**给日常使用；本机压力偏高时提示分流到远端池。
   - **6 道开工检查**：① 不越红线（不自动重置、不碰测试留出集/密钥），② 必过检查已挂载，③ 不改撞同一个文件、不抢验证锁或人工审阅位（自动锁住第一批正在跑的任务），④ 任务依赖无环，⑤ 时间窗口装得下（`p90 + queue_wait_p90 <= fit_limit`），⑥ 好钢用在刀刃上（难题用强模型、简单活交给轻量模型）并在 `quota` 模式下避开高峰。
   - 遇到 429 限流建议温柔降速到 **`0.8x`**（连续 10 次顺利再恢复），不直接砍半 `0.5x`。

4. **能复盘、越用越准**
   - `report` 统计保住了多少临期额度（Saved from Expiry）、完成率与浪费率、预期收益兑现率，以及预估耗时和实际耗时的误差。
   - `--append-ledger` 把脱敏后的纯数字耗时记回历史账本（自动去重），喂给 `profile --custom-jsonl`，越用越准。

---

## 常用命令（12 个子命令 · 纯标准库）

建议统一加上 `PYTHONDONTWRITEBYTECODE=1 python3 -B`，仓内不留任何 `__pycache__`。

| 子命令 | 干什么用 | 常用参数 |
| :--- | :--- | :--- |
| `capacity` | 分开看 CPU/内存 与 磁盘，算出安全并发数（`<200ms`） | `--disk-floor-gb 18`, `--format md\|json\|both` |
| `doctor` | 环境、CLI、授权存在性、防休眠与目录体检（`<300ms`） | `--format md\|json\|both` |
| `quickstart` | 30 秒先挑第一批开跑（`<0.5s`）+ 可选背景检查 | `--tasks`, `--mode speed\|quota`, `--harvest off\|fast` |
| `census` | 盘点各工具剩余额度与重置时间 + 见底切换提示 | `--pools-json`, `--reserve-pct 10`, `--skip-local`, `--remote-cli` |
| `profile` | 统计历史真实耗时（自动剔除挂机间隙） | `--sources codex,claude,antigravity`, `--custom-jsonl` |
| `plan` | 6 道检查排班 + 多资源调度 + `GR01`–`GR12` 校验 | `--mode speed\|quota`, `--resource-profile`, `--resource`, `--dry-run`, `--goal-contract` |
| `explain` | 查看单个任务为什么这么排（不泄露隐私内容） | `--tasks`, `--task-id`, `--profile`, `--resource` |
| `verify-scope` | 零 Token 用 `git diff` 查有没有改出允许范围 | `--repo`, `--write-scope`, `--max-diff-lines`, `--strict` |
| `suggest-fillers` | 碎片时间高价值小活推荐（补测试、查边界、清文档） | `--repo .`, `--window-min 25`, `--tier flagship\|standard\|lean` |
| `pace` | 进度与消耗监控（`60m->50m` 防缓存过期、查跑慢或空烧） | `--prev-census`, `--curr-census`, `--allow-cache-cliff`, `--delivery-ratio` |
| `report` | 回本战报、产出检查、加锁账本与汇报卡片 `--card` | `--outcomes`, `--append-ledger`, `--artifacts-dir`, `--card` |
| `governor` | 独立总管调度（防重复派单、休眠醒来不乱） | `decide\|init\|apply\|status\|handoff`, `--run-dir`, `--wait 0..3000` |

---

## 快速上手

```bash
git clone https://github.com/B1lli/swarm-it.git
cd swarm-it
S="skills/swarm-it/scripts/swarm_it.py"

# 1) 赶死线提速 / 额度管够（不需要 census.json！）
PYTHONDONTWRITEBYTECODE=1 python3 -B "$S" quickstart --tasks examples/sample_tasks.json --mode speed --format md
PYTHONDONTWRITEBYTECODE=1 python3 -B "$S" plan --tasks examples/sample_tasks.json --mode speed --endless-quota --auto-capacity --format md

# 2) 临期额度清仓
PYTHONDONTWRITEBYTECODE=1 python3 -B "$S" census --skip-local --pools-json examples/sample_pools.json --format json --out-json /tmp/census.json
PYTHONDONTWRITEBYTECODE=1 python3 -B "$S" plan --tasks examples/sample_tasks.json --mode quota --census /tmp/census.json --auto-capacity --format md
PYTHONDONTWRITEBYTECODE=1 python3 -B "$S" suggest-fillers --repo . --window-min 25 --tier flagship --format md
PYTHONDONTWRITEBYTECODE=1 python3 -B "$S" pace --prev-census /tmp/census.json --curr-census /tmp/census.json --elapsed-min 30 --format md
PYTHONDONTWRITEBYTECODE=1 python3 -B "$S" report --outcomes examples/sample_outcomes.jsonl --before-census /tmp/census.json --format md

# 3) 非代码 / 多模态示例（文本管够 + 视频额度紧缺 + 保护人的注意力）
PYTHONDONTWRITEBYTECODE=1 python3 -B "$S" plan --tasks examples/sample_multimodal_tasks.json \
  --endless-quota --resource-profile attention_first \
  --resource agent_quota:text=90/100,unlimited=true \
  --resource specialty_tokens:video=20/100,floor=10,kind=consumable,unit=sec \
  --resource human_attention=12/30,kind=cognitive_budget,unit=min \
  --resource human_patience=6/15,kind=cognitive_budget,unit=min --format md
PYTHONDONTWRITEBYTECODE=1 python3 -B "$S" explain --tasks examples/sample_multimodal_tasks.json \
  --task-id render-hero-video --profile attention_first \
  --resource agent_quota:text=90/100,unlimited=true \
  --resource specialty_tokens:video=20/100,floor=10,kind=consumable,unit=sec \
  --resource human_attention=12/30,kind=cognitive_budget,unit=min \
  --resource human_patience=6/15,kind=cognitive_budget,unit=min --format json
```

### 团队共享与跨机任务闭环（可选，`v3.1.0`）

`swarm_it_team.py` 与 `swarm_it_team_run.py` 组成零后台常驻进程的共享 Git 协调账本与前台执行器，不共享任何 API Key、Token 或账号，默认放在 `~/.local/share/swarm-it/team/default.git`（或 `$XDG_DATA_HOME/swarm-it/team/default.git`）。

`v3.1.0` 已落地的完整闭环：

- **一行接入（`join --auto-quota`）**：自动读取本机 Codex/Claude 实时额度，30 秒轻同步 `census`（超时 `<= 3s`），随时 `withdraw` 秒退。
- **任务对齐与审阅返工（`submit --repo-dir`、`review`、`verify`）**：支持可选脱敏字段 `goal`、`acceptance`、`non_goals`、Git blob 级 `brief_ref` + `brief_sha256` 和本地 `verify_profile` 名称（永久拒绝远端 `verify_cmd`）。发起人用 `review --run-local-tests` 执行本地白名单单测（若改动 `tests/` 或 `gate_paths` 门禁路径，需先审阅 diff 再传 `--ack-diff <oid>`），再用 `verify --verdict pass|request_changes` 拍板。`PASS` 不可改写，`request_changes` 从上轮提交继续返工。
- **前台零后台执行器（`swarm_it_team_run.py run --agent codex|claude`）**：非登录自动探测 CLI 路径（含 nvm），开工前与运行中检查实时额度与本机余量，在隔离 worktree 内执行，使用本地 `0600` `verify_profiles.json` 验测，自带越界与新增行防泄密检查、429 `AdaptiveWindow(0.8)` 温和退避，且绝不使用 `claude --bare`。
- **独立心跳分支与异步问答（`refs/heads/team-heartbeats`、`block`、`answer`、`--resume`）**：进度心跳追加写入独立分支，`main` 零心跳提交污染；任务卡住时 `block` 保持租约冻结（单问 24h、累计 48h），回复后 `run --resume` 接着完成。

实测边界说明：已在两台 macOS 真机（SSH/ZeroTier + Codex CLI）完成 4 次真实 `codex exec` 端到端全绿验收；GitHub HTTPS 远端、Windows 与 Gemini CLI 的真机实跑尚待后续验证。

两种常见用法：

1. **一个人多台机器（同局域网 / ZeroTier / Tailscale）**：直接用主力机的本地裸仓加 SSH 地址，不需要建 GitHub 仓库，副机一行 `join --auto-quota` 就能连上。
2. **同事 / 小团队跨机共享**：建一个关闭 force push 的私有空 Git 仓（GitHub/GitLab/Gitea，只存 JSON 协调状态），队友一行 `join --auto-quota` 接入，零凭据共享，随时 `withdraw` 下线。

完整闭环示例：

```bash
T="skills/swarm-it/scripts/swarm_it_team.py"
R="skills/swarm-it/scripts/swarm_it_team_run.py"

# 1) 建团（局域网单人多机直接省略 --remote，终端会打印可直接复制的 join_command）
PYTHONDONTWRITEBYTECODE=1 python3 -B "$T" init --member host-a --remote <git-url>

# 2) 副机或队友一行加入（自动读本机真实 Codex/Claude 额度，默认前缀 team/）
PYTHONDONTWRITEBYTECODE=1 python3 -B "$T" join --remote <git-url> --member dev-b \
  --opt-in --auto-quota --reserve-pct 20 --max-contribution-pct 40 --allowed-repo app-core

# 3) 提单、前台执行、本地验测与拍板
PYTHONDONTWRITEBYTECODE=1 python3 -B "$T" submit --task-id auth-fix --repo app-core --repo-dir <repo> \
  --write-scope app-core:src/auth/ --goal "Fix token check" --verify-profile unit
PYTHONDONTWRITEBYTECODE=1 python3 -B "$R" run --agent codex --max-tasks 1 --max-burn-pct 10
PYTHONDONTWRITEBYTECODE=1 python3 -B "$T" review --task-id auth-fix --repo-dir <repo> --run-local-tests
PYTHONDONTWRITEBYTECODE=1 python3 -B "$T" verify --task-id auth-fix --repo-dir <repo> --verdict pass

# 4) 异步问答续跑、查看队友余量与随时退出
PYTHONDONTWRITEBYTECODE=1 python3 -B "$T" answer --task-id auth-fix --qa-seq 1 --reply "Use option A"
PYTHONDONTWRITEBYTECODE=1 python3 -B "$R" run --agent codex --resume --max-tasks 1
export SWARM_IT_REMOTE_CLI="$T"
PYTHONDONTWRITEBYTECODE=1 python3 -B skills/swarm-it/scripts/swarm_it.py census --skip-local
PYTHONDONTWRITEBYTECODE=1 python3 -B "$T" withdraw
```

如果本机探测不到有效额度或数据已过期，`--auto-quota` 会直接报错并提示改用 `--remaining-pct <N>`，绝不编造假数字。更多任务包、`verify_profiles.json`、心跳分支与安全规则见 [`skills/swarm-it/references/team-federation.md`](skills/swarm-it/references/team-federation.md) 和 [`skills/swarm-it/references/team-runner.md`](skills/swarm-it/references/team-runner.md)。

### 可选：接入你自己的远端队列或工具

如果你自己维护了支持 `<cli> quota status` 输出 JSON 的外部工具，可以显式配置环境变量接入：

```bash
export SWARM_IT_REMOTE_CLI="/path/to/your-queue-cli"
PYTHONDONTWRITEBYTECODE=1 python3 -B "$S" census --pools-json pools.json
```

没配时，`census` 会直接跳过，不报错、不打扰。

---

## 跨平台安装为 Agent Skill

```bash
git clone https://github.com/B1lli/swarm-it.git /tmp/swarm-it

# Antigravity
mkdir -p ~/.gemini/config/skills && cp -R /tmp/swarm-it/skills/swarm-it ~/.gemini/config/skills/

# Claude Code
mkdir -p ~/.claude/skills && cp -R /tmp/swarm-it/skills/swarm-it ~/.claude/skills/

# Codex CLI
mkdir -p ~/.codex/skills && cp -R /tmp/swarm-it/skills/swarm-it ~/.codex/skills/

# Gemini CLI
mkdir -p ~/.gemini/skills && cp -R /tmp/swarm-it/skills/swarm-it ~/.gemini/skills/

# OpenClaw
mkdir -p ~/.openclaw/skills && cp -R /tmp/swarm-it/skills/swarm-it ~/.openclaw/skills/

rm -rf /tmp/swarm-it
```

删除临时克隆后，可在任意项目目录通过已安装路径运行，例如：
`PYTHONDONTWRITEBYTECODE=1 python3 -B ~/.claude/skills/swarm-it/scripts/swarm_it.py doctor`。

---

## 常见问题（什么时候适合用 `B1lli/swarm-it`）

### Codex 或 Claude 额度快清零了，剩下的还能安全干完什么？

运行 `census` 配合 `plan --mode quota --auto-capacity --dry-run`，按投入产出比在剩余窗口内排好优先级，装不下的任务自动延后，并用 `suggest-fillers` 挑出随时可停的补测试或清文档小活。如果没有高价值候选，工具会明确建议留白，绝不为了清零制造垃圾代码。

### 剩余 Token 很少，或者频繁遇到 429 限流，要减少并行吗？

要。建议切到 `--resource-profile budget_strict`（稀缺池用 `specialty_conserve`），守住 `>=10%` 储备底线，难题不降级到轻量模型，遇到 429 按 `0.8x` 温柔降速而不是直接砍半。日常巡检用零 Token 定时脚本按 30m 或 50m 跑 `pace`，避开 60m Prompt Cache 失效线，避免反复重算上下文。

### 我的 Mac 或 Linux 机器同时跑几个 Agent 才不会卡死？

直接运行 `capacity`（`<200ms`）或 `doctor`（`<300ms`）。工具会读取物理核数、近期负载、可用内存、Swap 压力、磁盘余量（`18 GB` 底线）和后台高占用进程（`>=150%`），默认保留 `>=20%` CPU 和 `>=15%` 内存给日常交互，并把磁盘压力和 CPU 压力分开判定。

### 两个 Agent 要改同一个文件，需要自己建 git worktree 吗？

`swarm-it` 不会替你自动创建或删除 `git worktree`。它的第 3 道检查会校验互不重叠的 `write_scope`，标出锁文件、数据库迁移等共享热点，给出 `workspace_mode` 与推荐合并顺序，并支持完工后零 Token 运行 `verify-scope` 核对 `git diff`。如果两个任务确实需要并行修改重叠目录，请自行创建独立 `git worktree`，或交给 `plan` 自动错开到先后波次。

---

## 隐私与边界

- **零第三方依赖**：纯 Python 3.9+ 标准库；CI 每次运行 `tests/test_public_sanitization.py` 自动检查，防止误提交个人路径、密钥或私有词。
- **只读扫描**：`profile` 与 `suggest-fillers` 绝不输出 Prompt、代码正文、密钥或本机绝对路径，自动跳过 `.env`、`*.pem`、`*.key`、`*secret*`、`holdout/`。
- **明确底线**：绝不自动重置额度（`NO_RESET_FOREVER`）、默认不走按量付费池（`authorized_paid: false`）、过期重置时间自动标为 `stale`、磁盘保留 `18 GB` 底线。

## 本地测试

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
```

## 开源协议

[MIT](LICENSE) © 2026 B1lli
