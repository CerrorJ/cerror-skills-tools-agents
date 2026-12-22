# Agent 工程审计

`agent-audit-orchestrator` 是一套供 Codex 和 Claude Code 使用的只读审计技能。可以用它检查一次改动，也可以从一项具体任务入手，检查各个模块如何配合。

比如，用户提交申请后，外部服务已经受理，但本地请求超时了。系统会不会重复提交？重启后如何查到原来的申请？用户看到的是“已受理”还是“已完成”？

报告会标明相关文件和行号，区分源码能确认的问题和需要运行验证的推断。审计不会修改或删除项目文件。

## 安装和使用

把下表中的目录合并到目标项目根目录，保留原有技能。两个目录名都以点开头，复制时注意隐藏文件。

| 客户端 | 需要复制的目录 | 调用方式 |
| --- | --- | --- |
| Codex | 整个 `.agents/skills/` | `$agent-audit-orchestrator` |
| Claude Code | 整个 `.agents/skills/` 和 `.claude/skills/agent-audit-orchestrator/` | `/agent-audit-orchestrator` |

Claude Code 的入口会读取 `.agents/skills/` 中的规则。升级到 v2 时请一起更新主技能、五个专项技能和 JSON Schema。接入过旧版输出的项目需要适配[新版字段](.agents/skills/agent-audit-orchestrator/references/output.md)。

在项目根目录启动客户端，输入调用命令和要查的问题。

```text
$agent-audit-orchestrator Quick 看看 src/payments 里有哪些文件已经不用了，哪些长注释可以精简。
/agent-audit-orchestrator Incremental 对比 main，检查这次改动会不会让超时重试重复扣款。
```

| 模式 | 适用场景 | 检查范围 |
| --- | --- | --- |
| Quick | 查一个具体问题 | 指定模块和必要的上下游 |
| Incremental | 审查 PR 或本地改动 | 相对指定基线的变更，以及受影响的调用方、配置和测试 |
| Standard（默认） | 日常评审 | 选取有代表性的任务，说明抽查了哪些路径 |
| Deep | 发布前全面审计 | 逐项检查适用范围，复核跨模块的失败路径，列出未完成项 |

## 能查什么

| 专项 | 典型问题 |
| --- | --- |
| [执行流与契约](.agents/skills/audit-flow-contract/SKILL.md) | 哪个入口会触发这个 Skill？子任务只完成一半，主任务会不会报成功？ |
| [工具与授权](.agents/skills/audit-security-tools/SKILL.md) | 用户批准后，执行参数还能被替换吗？任务取消后，队列里的写操作还会执行吗？ |
| [性能与状态](.agents/skills/audit-perf-state-ops/SKILL.md) | 客户端断开后还在计费吗？并发重试是否共用预算？进程重启后从哪里恢复？ |
| [架构与评测](.agents/skills/audit-practices-tests/SKILL.md) | 换一个模型要改多少业务代码？测试是否核对最终交付结果？ |
| [文档与注释](.agents/skills/audit-doc-extractor/SKILL.md) | 文档里的默认值和代码一致吗？文件头是否还在介绍已经移除的功能？ |

### 死代码、无用文件和冗长注释

**找不到引用时，先查入口。** 有些文件由路由约定、插件注册、定时任务或构建脚本加载。反过来，几个旧模块即使互相引用，也可能已经没有入口能到达它们。报告会列出查过的入口和仍无法排除的用途。对于未使用的返回值，还会核对调用本身是否写库、发消息或完成初始化。

**注释写得对，也可能太长。** 常见情况包括逐行翻译代码、文件头和函数说明重复同一段背景、脚手架模板未清理，以及整段旧实现被注释后长期保留。审计会指出能删减的行段，给出更短的写法，保留业务例外、设计原因、许可证和工具指令。

例如，一段注释用了十几行解释循环，只有一句说明了为什么不能并行。精简后可以写成“同一账户按到账顺序退款，不能并行”。如果实现已经改成并行，报告会先标出这处冲突，留待核实业务要求。

详见[死代码与注释检查规则](.agents/skills/agent-audit-orchestrator/references/hygiene.md)。

<details>
<summary>展开工程设计审计的 18 个问题</summary>

| 设计视角 | 需要核实的问题 |
| --- | --- |
| 1. 方案选择 | 哪些步骤用固定规则就够了？引入多个 Agent 带来了什么收益？ |
| 2. 任务验收 | 用户只要求生成草稿时，流程在哪里停下？ |
| 3. 模块边界 | 同一条业务规则由谁维护？是否有入口绕过了它？ |
| 4. 路由与加载 | 多个 Skill 同时匹配时，实际生效的是哪一个版本？ |
| 5. 模型决策 | 哪些动作需要程序再次校验才能执行？ |
| 6. 状态归属 | 队列和数据库记录不一致时，以谁为准？ |
| 7. 故障恢复 | 外部写入成功、本地没收到回执时，如何查证和恢复？ |
| 8. 多 Agent 协作 | 子任务结果冲突或迟到时，谁决定最终结果？ |
| 9. 授权边界 | 委派后，子任务是否仍受原用户的权限和授权期限约束？ |
| 10. 检索与记忆 | 已过期、已撤权或已纠正的内容还能被检索到吗？ |
| 11. 交付结果 | 用什么证据确认用户要的事情确实完成了？ |
| 12. 人工接管 | 用户取消、改口或断线重连后，能否看到准确进度？ |
| 13. 容量与故障隔离 | 一个租户集中重试会影响其他租户吗？ |
| 14. 成本 | 算上失败和重试，完成一次任务实际花费多少？ |
| 15. 版本兼容 | 工具升级后，旧任务能否按原有参数语义继续执行？ |
| 16. 发布与恢复 | 如何发现质量下降、限制影响并回退？ |
| 17. 评测 | 测试是否覆盖真实失败场景以及多次运行的结果差异？ |
| 18. 维护成本 | 改一条业务规则，需要同步修改多少处代码、提示词和测试？ |

[查看各项的核查依据和 6 个跨模块场景](.agents/skills/agent-audit-orchestrator/references/design.md)

</details>

## 报告示例

以下文件名和行号为示例。

> **Major · 申请刚受理就显示已完成**
>
> `src/apply.ts:48` 收到 `accepted` 后直接写入 `completed`。`src/callback.ts:23` 会忽略已完成的申请，因此后续拒绝通知无法更正状态。
>
> 建议在收到受理回执时记录“处理中”。补一条先受理、后拒绝的测试，核对数据库和用户界面最终都显示“已拒绝”。
>
> **待核实 · 旧版导出模块可能已停用**
>
> `src/export/legacy.ts:1` 在仓库内没有直接引用，但部署环境可以按名称加载导出模块。本次未取得线上配置，暂不建议删除。

## 执行方式和限制

[主技能](.agents/skills/agent-audit-orchestrator/SKILL.md)先定位项目入口和审计范围。局部问题通常在当前会话完成。能够独立开展的检查可以并行，文档提取无需等待编译或依赖检查。主会话收到结果后即可核对证据，对可能达到 Critical 的问题逐条回查调用方和已有防护。

并发数、上下文隔离、硬超时和取消能力取决于客户端。某项检查失败、超时或缺少权限时，报告会列出缺口。实际成功率、负载表现和运行成本需要日志或实测数据。详见[执行与结果收集规则](.agents/skills/agent-audit-orchestrator/references/execution.md)。

<details>
<summary>可选脚本和回归测试</summary>

基本审计无需安装第三方库。下面两个脚本需要 Python 3.9 或更高版本。结果校验和回归测试还需要 `jsonschema>=4.18`。

在目标项目根目录筛选长注释和重复段落，文件名替换为实际路径。

```sh
python -I -B .agents/skills/agent-audit-orchestrator/scripts/comments.py --root . src/main.ts src/tools.ts
```

脚本只返回候选位置和长度等信息。默认筛选连续 8 行以上、正文达到 300 字符，或规范化后至少 60 字符且完全重复的段落。是否过期、能否精简仍需结合上下文判断。

校验专项结果时，下面的命令从标准输入读取[专项 JSON](.agents/skills/agent-audit-orchestrator/references/output.md)，每行一条。输入结束后输出缺失角色、格式错误和文件覆盖统计。

```sh
python -I -B .agents/skills/agent-audit-orchestrator/scripts/collect.py --root . --expect audit-flow-contract audit-doc-extractor
```

在包含 `tests/` 的套件目录运行回归测试。

```sh
python -B -m unittest discover -s tests -v
```

</details>
