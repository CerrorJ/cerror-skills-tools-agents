# Cerror Skills Tools Agents

面向日常 Agent 开发和使用的个人资源目录。每项列出用途和上游来源。

- [Skills](#skills) · 25 个技能和合集，涵盖需求、工程、设计和调研。
- [Tools](#tools) · 3 个 CLI 或 MCP 工具，用于部署、网页调试和数据库接入。
- [Agents](#agents) · 7 个 Agent 框架、模板、协作协议和插件。

## 按场景选用

- **把新需求做成可交付的改动。** 先用 `grill-me` 问清目标和验收条件。涉及现有项目时，用 `grill-with-docs` 对照已有文档和领域术语。关键行为可交给 `tdd` 驱动实现，跨会话继续时用 `handoff` 保存进度和待办。
- **做新页面或改旧界面。** 新页面用 `frontend-design` 定视觉方向。已有页面可以用 `unslop` 做视觉重构，再用 `web-design-guidelines` 核查可访问性和交互，最后用 `agent-browser` 操作真实页面验证。
- **调研并沉淀资料。** 用 `last30days-skill` 找近期讨论和出处，再用 `obsidian-skills` 把结论和来源整理成可回访的笔记。

## Skills

### 技能发现与配置

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `find-skills` | 遇到重复任务或能力缺口，按任务用途查找现成 Skill。 | [Vercel Labs](https://github.com/vercel-labs/skills/blob/main/skills/find-skills/SKILL.md) |
| `setup-matt-pocock-skills` | 给项目接入 Matt Pocock 的工程技能，为相关流程配置项目约定。 | [Matt Pocock](https://www.skills.sh/mattpocock/skills/setup-matt-pocock-skills) |

### 需求澄清与任务协作

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `grill-me` | 方案或需求还含糊，逐个厘清目标、边界、取舍和验收条件。 | [Matt Pocock](https://www.skills.sh/mattpocock/skills/grill-me) |
| `grill-with-docs` | 已有项目文档或领域术语，需要结合文档追问，并记录达成的决定。 | [Matt Pocock](https://www.skills.sh/mattpocock/skills/grill-with-docs) |
| `triage` | 处理积压的 Issue，补足信息、判断类别和下一步。 | [Matt Pocock](https://www.skills.sh/mattpocock/skills/triage) |
| `handoff` | 更换会话或把任务交给另一个 Agent，整理已做事项、关键决定和接手入口。 | [Matt Pocock](https://www.skills.sh/mattpocock/skills/handoff) |

### 工程开发与质量

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `improve-codebase-architecture` | 代码难理解、难测试或难改动，梳理模块边界并识别可重构的位置。 | [Matt Pocock](https://www.skills.sh/mattpocock/skills/improve-codebase-architecture) |
| `tdd` | 功能或修复需要明确可观察行为，先写会失败的测试，再实现并重构。 | [Matt Pocock](https://www.skills.sh/mattpocock/skills/tdd) |
| `addyosmani/agent-skills` | 想要一套覆盖需求、设计、开发、测试、审查与交付的工程技能合集。 | [Addy Osmani](https://github.com/addyosmani/agent-skills) |

### 前端设计与体验

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `frontend-design` | 从零做页面或组件，需要先确定视觉方向，再落到布局、排版和交互。 | [Anthropic](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) |
| `web-design-guidelines` | 页面实现后，检查可访问性、表单、交互和其他 Web 界面规范。 | [Vercel Labs](https://github.com/vercel-labs/agent-skills/blob/main/skills/web-design-guidelines/SKILL.md) |
| `design-taste-frontend` | 产品已有目标受众和调性，希望据此定出更具体的视觉方向。 | [Taste Skill](https://github.com/Leonxlnx/taste-skill) |
| `anti-ui-slop` | 检查页面是否堆叠了套版布局和装饰，逐项修正影响表达的设计。 | [UIZZE 同名实现](https://github.com/uizze/uizze/blob/main/skills/anti-ui-slop/SKILL.md) |
| `ui-ux-pro-max` | 为不同产品类型选择风格、配色、字体、布局与交互模式。 | [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) |
| `high-end-visual-design` | 界面已有基本结构，需要用留白、对比和字体排印细化视觉。 | [Taste Skill Classics](https://github.com/Leonxlnx/taste-skill-classics) |
| `redesign-existing-projects` | 先审查现有界面，再调整布局、间距和视觉层级。原条目已并入 `design-taste-frontend`。 | [上游迁移说明](https://github.com/Leonxlnx/taste-skill#readme) |
| `heydamir/unslop` | 页面已经能运行，希望重做其视觉层级、排版和页面细节。 | [unslop](https://github.com/heydamir/unslop) |
| `google-labs-code/stitch-skills` | 使用 Google Stitch MCP 辅助设计，再把界面方案接到前端实现。 | [Google Labs](https://github.com/google-labs-code/stitch-skills) |

### 浏览器与调研

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `agent-browser` | 操作网页、提取数据、截图，或用真实浏览器验证 Web 应用的交互。 | [Vercel Labs](https://github.com/vercel-labs/agent-browser) |
| `mvanhorn/last30days-skill` | 关注近期热点或用户反馈，需要从多个公开平台汇总讨论和来源。 | [last30days-skill](https://github.com/mvanhorn/last30days-skill) |

### 知识管理与媒体处理

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `obsidianmd/obsidian-skills` | 整理 Obsidian 笔记，用到 Obsidian Markdown、Bases 或 JSON Canvas。 | [Obsidian](https://github.com/obsidianmd/obsidian-skills) |
| `kajisho5/ffmpeg-skill` | 在本地做视频剪切、裁画幅、字幕、音频处理或导出。 | [FFmpeg Skill](https://github.com/kajisho5/ffmpeg-skill) |

### 平台集成与科研

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `gemini-skills` | 要接入 Gemini API 或 SDK，需要对应的模型调用和 Agent 交互指导。 | [Google Gemini](https://github.com/google-gemini/gemini-skills) |
| `google/skills` | 开发涉及 Google 技术栈的项目，需要查阅具体产品和平台的技能。 | [Google](https://github.com/google/skills) |
| `Scientific Agent Skills` | 做文献检索、科研数据分析或科研可视化，按研究任务选用技能。 | [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills) |

## Tools

| 名称 | 类型 | 什么时候用 | 来源 |
| --- | --- | --- | --- |
| `agents-cli` | 命令行工具 | 在 Google Cloud 上创建、评估、部署 Agent，并配置交付流程。 | [Google Agents CLI](https://github.com/google/agents-cli) |
| `chrome-devtools-mcp` | 浏览器调试工具 | 让编码 Agent 使用 Chrome DevTools 查看控制台和网络请求、录制性能轨迹，或验证页面交互。 | [Chrome DevTools](https://github.com/ChromeDevTools/chrome-devtools-mcp) |
| `mcp-toolbox` | 数据库 MCP 服务 | 将预先配置的数据库操作发布为 MCP 工具，供 Agent 调用。 | [MCP Toolbox for Databases](https://github.com/googleapis/mcp-toolbox) |

## Agents

### 构建与部署

| 名称 | 类型 | 什么时候用 | 来源 |
| --- | --- | --- | --- |
| `adk-python` | Python 开发框架 | 用代码定义 Agent、接入工具和工作流，并在同一框架下评估和部署。 | [Google ADK](https://github.com/google/adk-python) |
| `adk-recipes` | 参考案例库 | 已在用 ADK，需要查找可复用的 Agent 流程、设计模式或垂直场景插件。 | [ADK Recipes](https://github.com/google/adk-recipes) |
| `agent-starter-pack` | 生产模板 | 查阅原有 Google Cloud Agent 项目的 CI/CD、评估与可观测性模板。上游已由 `agents-cli` 接替。 | [Agent Starter Pack 迁移说明](https://github.com/GoogleCloudPlatform/agent-starter-pack#readme) |
| `genkit` | AI 应用开发框架 | 在应用中组合模型调用、工具和工作流。覆盖 JavaScript、Go、Dart 和 Python。 | [Genkit](https://github.com/genkit-ai/genkit) |

### 协议与协作

| 名称 | 类型 | 什么时候用 | 来源 |
| --- | --- | --- | --- |
| `A2A` | Agent 通信协议 | 需要不同框架或平台上的 Agent 交换消息、委派任务和返回结果。 | [Agent2Agent 协议](https://github.com/a2aproject/A2A) |
| `agentmesh` | Agent 通信网络 | 搭建私有 Agent 网络，为不同设备上的 Agent 提供身份验证、服务发现和工具共享。 | [Google Agent Mesh](https://github.com/google/agentmesh) |
| `elephant-goldfish-model` | 设计与评审插件 | 让保留项目上下文的 Elephant 起草方案，再由只拿到方案和相关资料的 Goldfish 独立评审，发现遗漏的假设。 | [Elephant Goldfish Model](https://github.com/google/elephant-goldfish-model) |
