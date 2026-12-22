---
name: agent-audit-orchestrator
description: 只读审计 Agent 工程和 Skill 套件的执行质量、死代码、无用文件及注释质量，支持局部、变更、常规、全面及架构设计评审。
---

读取并执行[同一套审计规则](../../../.agents/skills/agent-audit-orchestrator/SKILL.md)。该路径相对本文件，后续引用相对各自所在文件。保留用户传入的模式、范围和预算。若找不到规则，检查安装时是否同时复制了项目的 .agents/skills/。

按主规则决定是否调用 Claude Code 的子代理。使用当前可用的只读能力，向子任务明确传入专项路径和字段约定，勿要求其再次启动主技能。没有委派权限或独立上下文时遵循主规则的降级说明。
