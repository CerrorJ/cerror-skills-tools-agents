# Agent 工程审计

用 Codex 或 Claude Code 检查 Agent 工程和 Skill 设计。报告会列出问题位置、触发条件、影响和修复建议。审计只读，不会自动改代码或删除文件。

## 第一次使用

### 1. 复制技能目录

在[仓库首页](https://github.com/CerrorJ/cerror-skills-tools-agents)选择 **Code → Download ZIP** 并解压，找到 `skills/agent-engineering-audit/`。也可以直接使用已经下载的技能文件夹。认准里面的 [SKILL.md](SKILL.md)，将它和 `references/`、`schemas/`、`scripts/` 一起保留。`tests/` 只在运行回归测试时需要。

将这个文件夹复制到**要审计的项目**中。若本地文件夹名为 `agent-engineering-audit-skills`，复制时改名为 `agent-engineering-audit`。确保 `SKILL.md` 直接位于下表所示位置。

| 客户端 | 项目根目录下的入口文件 |
| --- | --- |
| Codex | `.agents/skills/agent-engineering-audit/SKILL.md` |
| Claude Code | `.claude/skills/agent-engineering-audit/SKILL.md` |

两个客户端都用时，可以只复制一份，再将另一处的 `agent-engineering-audit` 建成指向该目录的符号链接。[Codex](https://learn.chatgpt.com/docs/build-skills) 和 [Claude Code](https://code.claude.com/docs/en/skills) 均支持链接到技能目录。

### 2. 发起审计

在目标项目根目录打开客户端，新建会话。将对应示例粘贴到对话输入框。日常审计无需运行 Python 脚本。

**Codex**

```text
$agent-engineering-audit 检查当前项目，重点看工具授权、失败重试和任务完成状态。
```

**Claude Code**

```text
/agent-engineering-audit 检查当前项目，重点看工具授权、失败重试和任务完成状态。
```

两个客户端共用一个技能入口。想查某一项，直接写在请求里。若找不到技能，先检查目录名称、隐藏目录和入口路径，再重新打开项目。

### 3. 选择范围

不写模式时使用 Standard。把下面任意一行的内容接在技能名称后面，按项目情况替换目录和分支名。

| 模式 | 什么时候用 | 示例请求 |
| --- | --- | --- |
| Quick | 排查单个问题 | `Quick 只查 src/jobs 里的无用文件和冗长注释，给出精简示例。` |
| Incremental | 审查 PR 或本地改动 | `Incremental 对比 main，检查这次重试逻辑变更会不会导致重复提交。` |
| Standard | 日常评审，抽查关键任务 | `Standard 从用户提交申请开始，追踪到最终回执，检查异常和取消路径。` |
| Deep | 发布前逐项审计 | `Deep 全面检查当前项目，逐项核对设计和实现，列出没有覆盖的范围。` |

### 4. 阅读报告

先看范围和未完成项，再看问题证据。[报告示例](#报告示例)展示了已确认缺陷和待核实问题的区别。比如缺少线上插件配置时，即使没找到文件引用，也不能据此判断文件可以删除。

| 覆盖状态 | 含义 |
| --- | --- |
| 已完成 | 分配的检查项已经核对，仍可能有缺陷或待核问题 |
| 不适用 | 本次没有该能力或对象，报告说明判断理由和已读文件 |
| 部分完成 | 仍有漏查、超时或缺少证据的范围，报告列出原因 |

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
> **待核实 · 导出模块可能已停用**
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

校验专项结果时，下面的命令从标准输入读取[专项 JSON](references/output.md)，每行一条。默认按各角色完整清单核对，可用 `--plan-json` 和 `--manifest-json` 直接传入计划和文件表。[执行说明](references/execution.md)包含无需写文件的示例和同一角色拆批的方法。报告区分已查、不适用、漏查、待核问题与能力缺失。

```sh
python -I -B scripts/collect.py --root /path/to/project --expect audit-flow-contract audit-doc-extractor
```

在技能目录运行回归测试。

```sh
python -B -m unittest discover -s tests -v
```

</details>
