# Agent 工程审计套件

用 Codex 或 Claude Code 只读检查 Agent 工程和 Skill 设计。入口为 `agent-audit-orchestrator`。可单独查局部问题，也可跟踪任务从输入、授权到工具调用、失败恢复和最终交付的完整路径。

## 安装

从本目录复制，合并到目标项目根目录，保留已有的其他技能。注意两个隐藏目录。

- **Codex** 复制整个 `.agents/skills/`，包括主技能和五个同级专项。
- **Claude Code** 复制上述目录并同时复制 `.claude/skills/agent-audit-orchestrator/`。Claude 入口读取同一套规则，不必维护两份。只复制入口不能工作。
- 升级旧版请同步更新六个技能和 Schema。v2 将文档结果与代码结果分开校验，旧版 JSON 需要适配。审计指令无需安装第三方库。请先审阅代码，再在可信环境中使用可选脚本。

## 调用

在项目根目录启动客户端。Codex 用 `$agent-audit-orchestrator`，Claude Code 用 `/agent-audit-orchestrator`，后面接模式和需求。也可以用自然语言说明范围。

```text
$agent-audit-orchestrator Quick 只查支付模块是否有死文件和长篇重复注释，给出精简示例。
/agent-audit-orchestrator Incremental 对比 main，检查变更影响的调用方和回归测试。
$agent-audit-orchestrator Standard 评估任务恢复设计、状态归属和错误报告成功的风险。
/agent-audit-orchestrator Deep 全面审计当前项目，独立核查各专项并报告未覆盖范围。
```

| 模式 | 范围 |
|---|---|
| Quick | 单点或局部问题，优先直接检查 |
| Incremental | 指定基线及受影响的调用、配置和测试 |
| Standard | 默认模式，围绕关键任务检查各适用专项，说明抽样边界 |
| Deep | 全部适用范围、独立审查、设计矩阵与跨模块验证，明确披露缺口 |

## 结果与限制

- [主流程](.agents/skills/agent-audit-orchestrator/SKILL.md)按需调用执行流、工具授权、性能状态、实践评测和文档五个专项。没有独立上下文时披露限制。并行度、硬超时和取消由宿主决定，套件不启动额外 CLI。
- [设计矩阵](.agents/skills/agent-audit-orchestrator/references/design.md)覆盖 18 个视角和 6 个跨模块场景。实际成功率和负载表现需要运行证据。
- [清理审计](.agents/skills/agent-audit-orchestrator/references/hygiene.md)检查死文件、死代码、无效计算、重复实现、旧模板、过期、啰嗦与注释掉的代码。输出候选位置、反证和精简示例，不自动删除。
- [收集规则](.agents/skills/agent-audit-orchestrator/references/execution.md)和[输出示例](.agents/skills/agent-audit-orchestrator/references/output.md)用于多路审计。完整 JSON 是中间结果，主报告按风险和证据汇总。

## 可选校验

以下命令在安装后的项目根目录运行。脚本需要 Python 3.9+。收集器与回归测试还需 `jsonschema>=4.18`。缺少依赖时仍可人工审计。

```sh
python -I -B .agents/skills/agent-audit-orchestrator/scripts/comments.py --root . src/main.ts src/tools.ts
python -I -B .agents/skills/agent-audit-orchestrator/scripts/collect.py --root . --expect audit-flow-contract audit-doc-extractor
```

首条命令需换成真实路径。筛选脚本按位置报告长段和重复候选，不判断注释内容的正误。第二条从标准输入读取每行一个专项 JSON，输入结束后输出校验摘要。运行套件自测时在本目录执行 `python -B -m unittest discover -s tests -v`。
