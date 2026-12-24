# Cerror Skills Tools Agents

收录日常开发中用到的技能、工具和 Agent 项目。仓库内维护的技能附有源码和安装说明，外部资源链接到上游项目。

- [Skills](#skills) · 39 个技能和合集，涵盖需求、工程、设计、图表、写作和调研。
- [Tools](#tools) · 4 个 CLI 或 MCP 工具，用于部署、网页调试、数据库接入和代码清理。
- [Agents](#agents) · 7 个 Agent 框架、模板、协作协议和插件。

## 按场景选用

- **审查 Agent 工程。** 用 [`agent-engineering-audit`](#agent-工程审计) 检查一次改动，或从任务入口追踪到最终结果。
- **把新需求做成可交付的改动。** 先用 `grill-me` 问清目标和验收条件。涉及现有项目时，用 `grill-with-docs` 对照已有文档和领域术语。关键行为可交给 `tdd` 驱动实现，跨会话继续时用 `handoff` 保存进度和待办。
- **做新页面或改旧界面。** 新页面用 `frontend-design` 定视觉方向。已有页面可以用 `unslop` 做视觉重构，再用 `web-design-guidelines` 核查可访问性和交互，最后用 `agent-browser` 操作真实页面验证。
- **调研并沉淀资料。** 用 `last30days-skill` 找近期讨论和出处，再用 `obsidian-skills` 把结论和来源整理成可回访的笔记。

## Agent 工程审计

[agent-engineering-audit](./skills/agent-engineering-audit/) 是本仓库维护的只读审计技能，适用于 Codex 和 Claude Code。

| 想查什么 | 可以这样问 |
| --- | --- |
| 任务可靠性 | 外部服务已受理申请，本地却超时了。重试会不会重复提交？ |
| 工具权限 | 用户只批准了草稿，哪个入口还能直接发送？ |
| 检索和记忆 | 来源文档已经删除，为什么回答还会引用它？ |
| 模型与评测 | 备用模型能否正确调用工具？怎样发现升级后任务完成率下降？ |
| 代码清理 | 哪些模块已经没有入口？哪些文件仍被插件动态加载？ |
| 注释和文档 | 哪些默认值已经过期？哪些长注释只需保留一句业务约束？ |

报告给出文件、行号和判断依据。需要运行验证的推断会单独列出，不会自动删除候选文件。

把 [`skills/agent-engineering-audit`](./skills/agent-engineering-audit/) 文件夹复制到下表对应的项目目录。在项目根目录打开客户端，把示例粘贴到对话框即可。日常审计无需安装 Python 依赖。

| 客户端 | 复制到 | 调用示例 |
| --- | --- | --- |
| Codex | `.agents/skills/` | `$agent-engineering-audit Quick 检查 src/jobs 里的废弃文件和重复注释` |
| Claude Code | `.claude/skills/` | `/agent-engineering-audit Incremental 对比 main，检查重试逻辑` |

默认用 Standard 抽查关键任务。发布前可用 Deep 按 [24 个设计问题](./skills/agent-engineering-audit/references/design.md)核查，分开列出未查项和不适用项。详见[首次使用指南](./skills/agent-engineering-audit/README.md#第一次使用)和[报告示例](./skills/agent-engineering-audit/README.md#报告示例)。

## Skills

[技能配置](#技能发现与配置) · [需求协作](#需求澄清与任务协作) · [工程质量](#工程开发与质量) · [前端设计](#前端设计与体验) · [架构图表](#架构与图表表达) · [浏览器与调研](#浏览器与调研) · [写作](#写作与信息表达) · [知识与媒体](#知识管理与媒体处理) · [平台与科研](#平台集成与科研)

### 技能发现与配置

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `find-skills` | 遇到重复任务或能力缺口，按任务用途查找现成 Skill。 | [Vercel Labs](https://github.com/vercel-labs/skills/blob/main/skills/find-skills/SKILL.md) |
| `setup-matt-pocock-skills` | 给项目接入 Matt Pocock 的工程技能，为相关流程配置项目约定。 | [Matt Pocock](https://www.skills.sh/mattpocock/skills/setup-matt-pocock-skills) |
| `ECC` | 为 Codex 等编码 Agent 引入一套可配置的工程插件，集中选用规划、测试和代码审查技能，以及规则、钩子等工作流组件。 | [ECC（原 Everything Claude Code）](https://github.com/affaan-m/ECC) |
| `anthropics/skills` | 浏览 Anthropic 的示例技能集合，查找文档处理、前端设计和创建技能的参考实现。目录里的 `frontend-design` 出自该合集。 | [Anthropic Skills](https://github.com/anthropics/skills) |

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
| [`agent-engineering-audit`](#agent-工程审计) | 审查 Agent 任务的执行、授权和失败恢复，定位无用代码及冗长、过期的注释。 | [本仓库](./skills/agent-engineering-audit/) |
| `improve-codebase-architecture` | 代码难理解、难测试或难改动，梳理模块边界并识别可重构的位置。 | [Matt Pocock](https://www.skills.sh/mattpocock/skills/improve-codebase-architecture) |
| `tdd` | 功能或修复需要明确可观察行为，先写会失败的测试，再实现并重构。 | [Matt Pocock](https://www.skills.sh/mattpocock/skills/tdd) |
| `addyosmani/agent-skills` | 想要一套覆盖需求、设计、开发、测试、审查与交付的工程技能合集。 | [Addy Osmani](https://github.com/addyosmani/agent-skills) |
| `karpathy-guidelines` | 用作编码 Agent 的通用工作准则。动手前说明假设，优先简单实现，控制改动范围，并用可验证的目标收尾。 | [Andrej Karpathy Skills](https://github.com/multica-ai/andrej-karpathy-skills) |
| `ponytail` | 修小问题或改老代码时，优先复用现有实现和标准库，避免为小需求新增复杂抽象。 | [Ponytail](https://github.com/DietrichGebert/ponytail) |
| `graphify` | 把代码和文档组织成可查询的知识图谱，用于理解陌生项目和追踪组件关系。 | [Graphify](https://github.com/Graphify-Labs/graphify) |
| `superpowers` | 为完整开发任务引入一套工程工作流，覆盖需求讨论、制定计划、测试驱动开发、代码审查和交付验证。 | [Superpowers](https://github.com/obra/superpowers) |
| `systematic-debugging` | Superpowers 中可单独查阅的排错技能。遇到功能异常或测试失败时，复现问题、收集证据、验证根因，再修复并做回归验证。 | [Systematic Debugging](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/SKILL.md) |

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
| `impeccable` | 界面已有初稿时，用设计审查和润色工作流改善视觉层级、排版、间距与交互细节。 | [Impeccable](https://github.com/pbakaus/impeccable) |

### 架构与图表表达

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `archify` | 把架构、流程、数据流或代码结构做成可交互的说明页和图表。 | [Archify](https://github.com/tt-a1i/archify) |
| `diagram-design` | 让架构图和流程图使用一致的排版与标记，也可以把已有 Mermaid 或 draw.io 图重绘为 HTML 和 SVG。 | [Diagram Design](https://github.com/cathrynlavery/diagram-design) |

### 浏览器与调研

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `agent-browser` | 操作网页、提取数据、截图，或用真实浏览器验证 Web 应用的交互。 | [Vercel Labs](https://github.com/vercel-labs/agent-browser) |
| `mvanhorn/last30days-skill` | 关注近期热点或用户反馈，需要从多个公开平台汇总讨论和来源。 | [last30days-skill](https://github.com/mvanhorn/last30days-skill) |

### 写作与信息表达

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `i-have-adhd` | 希望 Agent 先给结论或下一步行动，再用简短的编号步骤补充细节。 | [i-have-adhd](https://github.com/ayghri/i-have-adhd) |
| `humanizer` | 编辑已有文章，删减套话、重复句式和空泛表达，让语言更自然。 | [Humanizer](https://github.com/blader/humanizer) |

### 知识管理与媒体处理

| 名称 | 什么时候用 | 来源 |
| --- | --- | --- |
| `obsidianmd/obsidian-skills` | 整理 Obsidian 笔记，用到 Obsidian Markdown、Bases 或 JSON Canvas。 | [Obsidian](https://github.com/obsidianmd/obsidian-skills) |
| `kajisho5/ffmpeg-skill` | 在本地做视频剪切、裁画幅、字幕、音频处理或导出。 | [FFmpeg Skill](https://github.com/kajisho5/ffmpeg-skill) |
| `book-to-skill` | 把书籍或文档的核心框架、章节要点和术语整理成 Agent 可按需读取的技能。 | [Book to Skill](https://github.com/virgiliojr94/book-to-skill) |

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
| `knip` | JavaScript / TypeScript 静态分析 | 检查未使用的文件、依赖和导出，并可接入 CI。删除前核对框架约定入口、动态引用和对外导出。 | [Knip](https://github.com/webpro-nl/knip) · [使用文档](https://knip.dev/overview/getting-started) |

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
