# 需求分析器

先用样例试跑。以下 PowerShell 命令在仓库根目录执行，每次指定新的输出目录。

```powershell
$I = 'skills/swarm-it/scripts/idea_to_production.py'
$feed = 'examples/idea_swarm_feedback.json'
$policy = 'examples/idea_swarm_project.json'
python -B $I discover --input $feed --project $policy --out ../needs-01
Get-Content -Raw -Encoding UTF8 ../needs-01/discover.json
```

默认无需模型。示例第 1、2 条合并成 CSV 中文可读性需求，第 3 条不在项目配置内，第 4 条重复，第 5 条来自 outsider。最后三条都不会进入任务。没有匹配时，关键词模式只记录决策和来源序号。

## 用本地模型找新需求

```powershell
$model = 'your-installed-model'
python -B $I discover --input $feed --ollama $model --out ../needs-02
python -B examples/idea_swarm_demo.py --ollama $model --keep ../local-demo
```

将模型名换成已安装、支持 Ollama JSON 输出和关闭思考模式的本地模型。确认服务在本机 11434 端口、模型离线且资源充足。每条有效的去重反馈请求一次，最长 120 秒。使用前先清理敏感数据，内置规则只能识别部分凭据、邮箱和个人路径。原文会传给本地模型。请将输出目录留在私有位置。

第一条命令未提供项目配置，所有需求只供审核。例如从每天手动下载并转发报表的反馈中，可以提取“运营人员希望订阅日报”，验收结果为“每天早上收到报表邮件”。模型推断需要核实。第二条命令在演示仓库中让模型分类并选择编码常量，由脚本应用受限修改。只有演示会模拟审批和本地合并。

## 数据和决策

可用 `--github OWNER/REPO` 替换 `--input` 读取至多 100 条开放 Issue。文件最多 500 条，支持 JSON 数组、单条记录、`ideas` 或 `clusters` 数组以及 JSONL。混合输入见[样例](../../../examples/idea_swarm_feedback.json)。

- 普通反馈读取 title、body、description、need。组件反馈只取 comment，忽略用户、截图和上下文。
- Patchback 只取 message。缺少有效 owner 或 insider 标记的消息转人工。仅从可信后端导入已核验身份的记录，标签本身没有授权能力。
- SeekMoney-ai 读取 analysis.one_line_pain。一个聚类只算一条证据，忽略自报 size。
- `discover.json` 的 intake 记录输入序号、分类和决策。ideas 列出目标用户、需求、预期结果、证据序号和强度。重复文本按 NFKC、大小写和空白归一化。相同分类下，按已知路线或新需求与目标用户归并。
- 需求强度为去重后该组占比乘 10，加平均情绪强度除以 5，封顶 5 分，保留一位小数。无模型时情绪按零计算。分数只影响列表排序。
- 低于 `--threshold`（默认 0.7，可调至 1）时，patchable 降为 needs_clarification，needs_clarification 降为 needs_human。无效输出转人工。只有 patchable 命中已配置路线才可预览任务。

## 交给团队

确认需求后，由维护者补齐项目配置中的模块、可写范围和验收检查。用相同输入运行 [plan 与 Team Runner](idea-to-production.md)，可同时指定 `--ollama` 和 `--threshold`。plan 会重新分析并检查 Git 基准，执行前复核 tasks.json。模型摘要不会写进任务。真实发布仍需独立审批与项目的发布流水线。

[移植来源与 MIT 许可证](../third_party/README.md)
