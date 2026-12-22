# Agent 工程审计

`agent-engineering-audit` 是一个供 Codex 和 Claude Code 使用的只读审计技能。可以用它检查一次改动，也可以从一项具体任务入手，检查各个模块如何配合。

比如，用户提交申请后，外部服务已经受理，但本地请求超时了。系统会不会重复提交？重启后如何查到原来的申请？用户看到的是“已受理”还是“已完成”？

报告会标明相关文件和行号，区分源码能确认的问题和需要运行验证的推断。审计不会修改或删除项目文件。

## 安装和使用

将整个 `agent-engineering-audit` 文件夹复制到目标项目中。按所用客户端选择一行即可。安装后，目录下直接就是 [SKILL.md](SKILL.md)，五个专项都在 `references/` 中，无需分别安装。

| 客户端 | 安装后的入口文件 | 调用方式 |
| --- | --- | --- |
| Codex | `.agents/skills/agent-engineering-audit/SKILL.md` | `$agent-engineering-audit` |
| Claude Code | `.claude/skills/agent-engineering-audit/SKILL.md` | `/agent-engineering-audit` |

从旧版升级时，请将已安装的 `agent-audit-orchestrator` 和本套件的五个旧专项入口移出技能搜索目录。Codex 和 Claude Code 都只有一个入口。五个专项是内部检查清单，不能单独调用。[JSON 字段与示例](references/output.md)已升级到 v3。旧版结果需补充逐项覆盖记录，原有自由文本维度需改为清单编号。

在项目根目录启动客户端，输入调用命令和要查的问题。

```text
$agent-engineering-audit Quick 看看 src/payments 里有哪些文件已经不用了，哪些长注释可以精简。
/agent-engineering-audit Incremental 对比 main，检查这次改动会不会让超时重试重复扣款。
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
| [执行流与契约](references/audit-flow-contract.md) | 哪个入口会触发这个 Skill？子任务只完成一半，主任务会不会报成功？ |
| [工具与授权](references/audit-security-tools.md) | 用户批准后，执行参数还能被替换吗？任务取消后，队列里的写操作还会执行吗？ |
| [性能与状态](references/audit-perf-state-ops.md) | 客户端断开后还在计费吗？并发重试是否共用预算？进程重启后从哪里恢复？ |
| [架构与评测](references/audit-practices-tests.md) | 换一个模型要改多少业务代码？测试是否核对最终交付结果？ |
| [文档与实现](references/audit-doc-extractor.md) | 文档里的默认值、返回结果和权限承诺，跟实际实现一致吗？ |
| [死代码和无用文件](references/hygiene.md) | 哪些模块已经没有入口？哪些文件仍由插件动态加载？ |
| [注释质量](references/hygiene.md) | 哪些注释已经过期？哪些长段落可以精简，同时保留必要的业务约束？ |
| [工具、记忆与检索](references/context.md) | 工具报错后能否正确恢复？被删除的文档是否还在检索结果中？ |
| [模型与发布](references/evolution.md) | 模型降级后还能调用原来的工具吗？新版本任务成功率下降时如何回退？ |

<details>
<summary>展开工程设计审计的 24 个问题</summary>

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
| 19. 工具接口 | 模型能否区分相似工具、纠正参数错误并按需读取结果？ |
| 20. 模型路由 | 供应商切换后，结构化输出和工具约束是否仍然有效？ |
| 21. 数据与内容治理 | 外发前是否脱敏？数据更正和删除能否传到所有副本？ |
| 22. 线上反馈 | 采纳、放弃和转人工记录如何影响评测与回滚？ |
| 23. 技能工程 | 哪些请求会误触发技能？示例能否通过实际校验？ |
| 24. 实时任务 | 语音打断后还有旧音频播放吗？ |

[查看各项分工、核查依据和 6 个跨模块场景](references/design.md)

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

审计不可信项目时，只读取文本和已有报告，不直接运行项目脚本、测试或会加载项目配置的检查工具。请在可信位置安装本技能，先隔离项目钩子、凭据和外部服务。以下选项用于限制客户端能力。

| 客户端 | 启动示例 | 限制范围 |
| --- | --- | --- |
| Codex CLI | `codex --sandbox read-only` | [限制生成的命令](https://learn.chatgpt.com/docs/developer-commands?surface=cli)，外部连接和其他工具需另行限制 |
| Claude Code | `claude --tools "Read,Glob,Grep,Skill" --disallowedTools "mcp__*"` | [限制内置工具和 MCP](https://code.claude.com/docs/en/cli-reference)，此配置下按单会话检查，不能直接运行脚本 |

Claude Code 的 [allowed-tools](https://code.claude.com/docs/en/skills) 用于预授权，不能强制只读。共享入口不授予额外权限。上述选项不能替代对项目启动配置和钩子的隔离。

[审计流程](SKILL.md)先定位项目入口和审计范围。局部问题通常在当前会话完成。能够独立开展的检查可以并行，文档提取无需等待编译或依赖检查。主会话收到结果后即可核对证据，对可能达到 Critical 的问题逐条回查调用方和已有防护。

并发数、上下文隔离、硬超时和取消能力取决于客户端。某项检查失败、超时或缺少权限时，报告会列出缺口。实际成功率、负载表现和运行成本需要日志或实测数据。详见[执行与结果收集规则](references/execution.md)。

<details>
<summary>可选脚本和回归测试</summary>

基本审计无需安装第三方库。下面两个脚本需要 Python 3.9 或更高版本。结果校验和回归测试还需要 `jsonschema>=4.18`。

以下命令在技能目录中运行。将 `/path/to/project` 换成目标项目的实际路径，文件名相对项目根目录填写。第一条命令筛选长注释和重复段落。

```sh
python -I -B scripts/comments.py --root /path/to/project src/main.ts src/tools.ts
```

脚本支持 Python、JS/TS 等代码以及 Markdown、YAML、Shell、PowerShell、SQL 和 TOML。长段与重复段按中英文加权长度筛选，输出位置和长度，判断方法见[注释规则](references/hygiene.md)。

校验专项结果时，下面的命令从标准输入读取[专项 JSON](references/output.md)，每行一条。默认按各角色完整清单核对，局部任务可用 [`--plan`](references/execution.md) 指定预先分配的编号。报告区分已查、不适用、漏查、待核问题与能力缺失。

```sh
python -I -B scripts/collect.py --root /path/to/project --expect audit-flow-contract audit-doc-extractor
```

在技能目录运行回归测试。

```sh
python -B -m unittest discover -s tests -v
```

</details>
