# Idea-to-Production Agent Swarm

把反馈归入项目认可的需求，交给 swarm-it 的 Team Runner 实现。每条需求必须有目标用户、可检验的结果、可写范围和独立验收检查。当前版本以可交给发布流水线的提交为终点。

## 一条命令试跑

在本仓库根目录运行，依赖 Python 3.9+ 和 Git。

```sh
python -B examples/idea_swarm_demo.py
```

加上 `--keep ../idea-demo` 可把示例保存在一个新目录里。示例创建临时 Git 仓库和本地协作记录，不调用大模型或远端服务。

1. 读取 [4 条示例反馈](../../../examples/idea_swarm_ideas.json)。两条指向 CSV 中文乱码，一条重复，一条留给人工判断。
2. 确认仓库有 `exporter.py`，检查旧版本无法通过中文编码验收，生成一项受限任务。
3. 通过真实的 `submit → claim → complete` 流程，在任务分支用固定补丁模拟编码。模拟额度只用于这个临时示例。
4. 在独立 worktree 运行回归与验收测试。先返回 `AWAITING_APPROVAL`，再模拟审核人批准该提交。
5. 仅在示例仓库快进合并，复测编码行为。成功输出 `READY_FOR_RELEASE` 和 `local_smoke: pass`。没有生产部署。

## 接入自己的项目

以下以 PowerShell 为例。先复制 [项目配置](../../../examples/idea_swarm_project.json) 到可信位置，按项目修改。
项目配置和测试命令只由维护者提供。把外部反馈当作不可信数据。

- `repo` 是 Team Runner 里的仓库别名，`reviewer` 是验收成员 ID。
- 每个 `routes` 条目对应一种明确的需求，包含 `target_user`、`need`、`outcome`。
  `anchor` 必须是基准提交中已有的普通文件。`write_scope` 限制可编辑的相对路径。
- `priority` 是维护者给的 1–100 优先级。每项任务默认 T3、M、最多 500 行改动。
  `verify_profile` 指向项目回归测试，`check` 指向针对该需求的独立验收测试。
- 新需求没有匹配条目时保留为 `NEEDS_REVIEW`。确认用户和可验证结果后再添加配置。
  关键词命中只表示候选相关，提交任务前检查是否已实现、是否符合路线图。

### 1. 收集并预览

```powershell
$S = 'skills/swarm-it/scripts'
$I = "$S/idea_to_production.py"
$repo = '../reports'
$run = '../idea-run-01'
$project = 'examples/idea_swarm_project.json'
python -B $I plan --input examples/idea_swarm_ideas.json --project $project --repo $repo --out $run
```

`$repo` 要指向目标仓库的基准分支。可用上面保留的示例仓库体验预览。
输入支持 JSON 数组、含 `ideas` 数组的对象或 JSONL。每条可提供 `number`、`title`、`body`、`description`、`need`。
也可将 `--input 文件` 换成 `--github OWNER/REPO`，通过已登录的 gh CLI 读取最多 100 条开放 Issue。

默认匹配全部关键词，多项命中转人工处理。加 `--ollama 模型名` 可从原话提取目标用户、需求和可检验结果。
先看[需求分析器](idea-discovery.md)了解数据格式、评分和模型边界。单独运行 `discover` 无需目标仓库。
`plan` 会同步生成 `discover.json`，新需求留在其中供审核，只有维护者配置的需求能生成任务。

每次用新的输出目录。分别查看 `intake.json` 的原始行号、Issue 编号与决策，`plan.json` 的排期和冲突，
以及 `tasks.json` 的任务与验收条件。预览使用虚拟资源池，不启动 Agent。真实任务仍受 Team 的额度和并发限制。

### 2. 提交任务并执行

按 [Team 配置](team-federation.md) 和 [Runner 配置](team-runner.md) 准备审核端和工作端，
两者同步同一可信协作仓库。工作端需信任提交者、配置仓库映射、允许 `team/` 分支并声明可用额度。
在各端本地的 `swarm-team/verify_profiles.json` 注册测试，限制仓库别名和测试路径，类 Unix 系统使用 0600 权限。
示例的测试注册和完整本地流程见 [demo](../../../examples/idea_swarm_demo.py)。

```powershell
$ledger = '../reviewer.git'
$worker = '../worker.git'
$tasks = (Get-Content -Raw -Encoding UTF8 "$run/tasks.json" | ConvertFrom-Json).tasks
if (!$tasks) { throw '没有可提交的需求' }
$id = $tasks[0].id
python -B "$S/swarm_it_team.py" submit --team-repo $ledger --repo-dir $repo --tasks "$run/tasks.json"
python -B "$S/swarm_it_team_run.py" run --team-repo $worker --task-id $id --agent codex --max-tasks 1 --dry-run
```

`submit` 会提交整个任务列表。确认任务后去掉 `--dry-run` 执行所选项，Runner 会推送候选分支到目标仓库的 origin。
不同工作端可以领取互不冲突的任务。先在隔离环境试用，测试会执行候选代码，Git worktree 不提供系统级隔离。

### 3. 验收与交付

```powershell
git -C $repo fetch origin
$gate = @('accept','--team-repo',$ledger,'--repo',$repo,'--task-id',$id,'--verifier','reviewer')
python -B $I @gate
```

保留审核端 HEAD 在计划锁定的基准提交。若基准已变，重新规划并验证集成结果。
测试或其他受保护文件有改动时，先检查差异，确认后为两次验收都增加 `--ack-diff 完整提交SHA`。

- `HOLD` 或非零错误代表停止，失败后用原生 `verify --verdict request_changes --reason ...` 返工。
- `AWAITING_APPROVAL` 返回候选 SHA，退出码 3。独立审核后执行 `python -B $I @gate --approve 完整提交SHA`。
- 仅当退出码为 0 且状态为 `READY_FOR_RELEASE` 时，把 `commit_oid` 交给受保护的 CI/CD。
  使用可信执行环境和真实权限控制，成员 ID 本身不能证明身份。发布前再次确认基准分支未移动。
  框架不会自动合并真实仓库、创建 PR 或部署生产服务。
