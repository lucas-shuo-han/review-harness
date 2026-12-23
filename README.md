# review-harness

**One Session, One Chat, One Archive.** 一条面向期末复习与长期沉淀的知识资产生产流水线。

如果你和 AI 对话认真学过一轮课程，或者手头只有官方讲义与习题，最容易遇到的两件事是：学完的内容散在几十万字聊天记录里捞不出来，或者让 AI 一口气生成的复习资料看似工整，实则公式算错、手机端排版崩坏。`review-harness` 负责把每一次 90 分钟左右的学习 Session（或官方课程材料冷启动）整理成结构化笔记，再分角色生产出 **Review Sheet（PDF）** 与 **Interactive Review Page（HTML）**——只有通过**独立二轮审稿（`NO ERRORS`）**和**真实浏览器验收**的产物，才允许发布。

它不替你学习，只保证你认真学过的东西不会学完就散掉。

> 这套流水线来自一次教训：期末周我们曾花好几天搭出一个包含 DAG、90 个模块和双模式的庞大 Review Hub，最后发现「基础设施建设」进度飞快，自己脑子里真正会的东西几乎没动。于是把摊子收敛成今天这条只保留必要环节的流水线。

## 产出形态

| 产物 | 形态 | 说明 |
|---|---|---|
| **Review Sheet** | 双栏 PDF（10pt，约 4 页） | 可直接打印或抄成考场 cheat sheet：短条目、算好的数值例子、黑白 TikZ 小图、`Pitfall / Why / Example` 标签，以及标出考场小抄候选的 `★` |
| **Interactive Review Page** | 单文件 HTML | 一条叙事线从头滚到底，不是幻灯片也不是刷题 App：Times New Roman + MathJax SVG、Question-First 滚动揭示、内置无第三方库交互控件、390px 移动端无横向溢出 |
| **私人知识资产** | `raw/` + `notes` | 原始教学对话一字不改；蒸馏笔记带 `USER #n` 溯源与卡点记录，并归入 `Mastered / Covered / Deepening Backlog`。仅自己可见，不公开 |

再往上是一整门课的形态 **Review Hub（70hub）**——把多场 Session 的产出收拢成「学生模式 + 开发者模式」的完整课程站，本流水线负责为它持续供货。

## 工作流程

```mermaid
flowchart TB
    classDef plan fill:#f6edd9,stroke:#a86f1a,color:#5a3c0c,stroke-width:1.5px
    classDef learn fill:#e8eef6,stroke:#1f4e79,color:#14314f,stroke-width:1.5px
    classDef keep fill:#eef1f4,stroke:#5b6b7c,color:#2f3b47,stroke-width:1.5px
    classDef dist fill:#eaf1ea,stroke:#3e6b48,color:#23402a,stroke-width:1.5px
    classDef prod fill:#f3ecf7,stroke:#6b4a8a,color:#3f2a55,stroke-width:1.5px
    classDef gate fill:#fff4e0,stroke:#c27c0e,color:#6b4400,stroke-width:2px
    classDef fix fill:#fdeeee,stroke:#a83c3c,color:#6b1f1f,stroke-width:1.5px
    classDef pub fill:#1f4e79,stroke:#14314f,color:#ffffff,stroke-width:2px

    subgraph P["① 规划 · Master Chat"]
        direction LR
        P1["定目标 · 诊断薄弱点"]:::plan --> P2["Work Order 工单<br/>学什么 · 学到几级 · 怎么学"]:::plan
    end

    subgraph L["② 学习 · 一场一对话"]
        direction LR
        L1["独立教学对话<br/>由浅入深 · 卡住换讲法"]:::learn --> L2["追问 · 自测 · 记卡点"]:::learn
    end

    subgraph A["③ 归档 · 只读冻结"]
        A1["raw/&lt;ID&gt;.md<br/>对话原文无损保存"]:::keep
    end

    subgraph D["④ 蒸馏 · 提炼成纲"]
        direction LR
        D1["分块阅读<br/>定理 · 错因 · 例题"]:::dist --> D2["精炼笔记 notes00.md<br/>约 10K 字符以内"]:::dist
    end

    subgraph R["⑤ 生产 · 强模型写 + 本地模型画"]
        direction LR
        PDF["Review Sheet · PDF<br/>大纲 → 逐节 → TikZ → 排版"]:::prod
        WEB["Interactive Page · HTML<br/>分镜 → 逐节 → 控件 → 拼装"]:::prod
    end

    G1{{"⑥ 独立审稿<br/>全部 NO ERRORS ?"}}:::gate
    FIX["按审稿意见最小修复<br/>重编译后重新送审"]:::fix
    G2["⑦ 浏览器验收<br/>check_page.cjs"]:::gate
    PUB["⑧ 组装 / 发布<br/>deploy/&lt;course&gt;/"]:::pub

    P2 --> L1
    L2 --> A1
    A1 --> D1
    D2 --> PDF
    D2 --> WEB
    PDF --> G1
    WEB --> G1
    G1 -->|"通过"| G2
    G1 -.->|"发现问题"| FIX
    FIX -.-> G1
    G2 -->|"全项通过"| PUB

    style P fill:#fffaf2,stroke:#e0c48a
    style L fill:#f7fafd,stroke:#b9cde2
    style A fill:#f8f9fb,stroke:#c5ced8
    style D fill:#f7fbf7,stroke:#b9d3bd
    style R fill:#fbf8fd,stroke:#cdb9dd
```

1. **规划与学习**：Master Chat 开具工单（`work-orders/<ID>.md`），分发到全新的独立教学对话；如果是没开课或只有讲义的冷启动，直接跳过前两步，抽提官方材料写精炼 `notes00.md`。
2. **归档与蒸馏**：教学结束用 `hx.js` 拉回完整对话存进 `raw/`（此后只读），用快模型按对话轮次分块提取，再合并成 `notes_all.md`。
3. **生产与双关验收**：强 Chat 负责结构大纲、叙事分镜、全部学生可见文字与内容审稿；本地模型画 TikZ 图与交互控件；脚本负责排版、拼装与浏览器测试。

### 一条命令的闭环：`run_all.py`

不想逐阶段手动敲命令，可以用 `run_all.py` 把生成、二轮独立审稿、自动修复、组装与浏览器 QA 串起来：

```bash
python run_all.py CS170-GRAPH all     # 可选 pdf / web 分段；--max-rounds N（默认 2）；--no-deploy
```

- 任一阶段失败即停，**只有退出码为 0 才代表全部门禁通过**；
- 二轮 `verify.py` 只要 FAIL，脚本会自动收集失败分片里的 `### A/B` 意见，交给强 Chat 出 `OLD/NEW` 最小修复，重编译或重建并删除旧分片结果后重审（默认最多再跑 2 轮）；
- 每个已完成的产物都会被缓存跳过，中途超时或被限流中断后，直接重跑同一条命令即可从断点续跑。

```mermaid
flowchart TB
    classDef pdf fill:#f6edd9,stroke:#a86f1a,color:#5a3c0c,stroke-width:1.5px
    classDef web fill:#e8eef6,stroke:#1f4e79,color:#14314f,stroke-width:1.5px
    classDef gate fill:#fff4e0,stroke:#c27c0e,color:#6b4400,stroke-width:2px
    classDef fix fill:#fdeeee,stroke:#a83c3c,color:#6b1f1f,stroke-width:1.5px
    classDef qa fill:#eaf1ea,stroke:#3e6b48,color:#23402a,stroke-width:1.5px
    classDef pub fill:#1f4e79,stroke:#14314f,color:#ffffff,stroke-width:2px

    subgraph SP["PDF 半场"]
        direction LR
        P1["outline"]:::pdf --> P2["sections"]:::pdf --> P3["figs"]:::pdf --> P4["assemble"]:::pdf --> P5["audit"]:::pdf --> P6["fix"]:::pdf
    end

    subgraph SW["Web 半场"]
        direction LR
        W1["story"]:::web --> W2["webtext"]:::web --> W3["widgets"]:::web --> W4["build"]:::web --> W5["webaudit"]:::web --> W6["webfix"]:::web
    end

    VP{{"二审：verify.py pdf<br/>全部 NO ERRORS ?"}}:::gate
    VW{{"二审：verify.py web<br/>全部 NO ERRORS ?"}}:::gate
    FP["自动修复（最多再来 2 轮）<br/>收集意见 → OLD/NEW 修 → 重编译<br/>删旧分片产物 → 重审"]:::fix
    FW["自动修复（最多再来 2 轮）<br/>收集意见 → OLD/NEW 修 → 重建<br/>删旧分片产物 → 重审"]:::fix
    PUB["组装发布目录<br/>deploy_build.py → deploy/&lt;course&gt;/"]:::pub
    QA["浏览器验收：check_page.cjs<br/>字体 · MathJax · 逐块揭示 · 390px · 控件冒烟"]:::qa
    DONE(("退出码 0<br/>全部门禁通过")):::pub

    P6 --> VP
    VP -->|"GATE PASS"| W1
    VP -.->|"GATE FAIL"| FP
    FP -.-> VP
    W6 --> VW
    VW -->|"GATE PASS"| PUB
    VW -.->|"GATE FAIL"| FW
    FW -.-> VW
    PUB --> QA
    QA -->|"QA PASS"| DONE

    style SP fill:#fffaf2,stroke:#e0c48a
    style SW fill:#f4f9fd,stroke:#b9cde2
```

### Session 状态机

```mermaid
stateDiagram-v2
    direction LR
    state "planned · 已规划" as planned
    state "dispatched · 已派发" as dispatched
    state "studied · 已学完" as studied
    state "archived · 已归档" as archived
    state "distilled · 已蒸馏" as distilled
    state "published · 已发布" as published

    [*] --> planned
    planned --> dispatched: 工单下发到独立教学对话
    dispatched --> studied: 学完 · 记录卡点
    studied --> archived: 原文入 raw/ · USER #n 溯源
    archived --> distilled: 分块提取 → 精炼笔记
    distilled --> published: 审稿 NO ERRORS + 浏览器验收通过
    published --> [*]

    note right of archived
        raw/ 冻结：只读不改
    end note
    note right of distilled
        只有官方材料冷启动时，
        跳过前两步直接写 notes00.md
    end note
```

## 设计哲学：为什么这样设计

这套规则不是凭空画出来的架构图，而是在期末周被时间压力反复修出来的约束集合（完整论证见 [`docs/design-decisions.md`](docs/design-decisions.md) 与 [`docs/LIVING_DESIGN_PHILOSOPHY.md`](docs/LIVING_DESIGN_PHILOSOPHY.md)）。

### 学习战略

- **以点带面，考纲是硬约束**：课程只是入口，长期能力（算法/面试、系统/GPU/AI Infra、ML/LLM/RL）是主线；但一句约束压住无限扩张——*以考纲为覆盖约束，真实问题是叙事主线，职业能力是长期出口，自主推导是教学方式*。期末前，考纲之外再有趣也不抢复习时间。
- **优先级 P0–P3（超纲放 P4 寒假 Backlog）**：**P0** 考纲覆盖与全局框架 → **P1** 核心原理、公式、典型题、独立纸笔解题 → **P2** 综合解题、真题与面试迁移 → **P3** Hard Mathematics、复杂证明与手撕实现（选择性延期）。
- **三轮复习，把「覆盖」和「深度」解耦**：**Coverage**（把书读薄，建知识地图，允许部分内容先只是 Covered）→ **Consolidation**（把书读厚，有余力再开专项工单攻难点）→ **Exam Preparation**（PDF、Cheat Sheet、真题恢复熟练度）。时间不够就从第一轮直接跳进第三轮；PDF 补得了覆盖面，补不了独立解题——考前必须做真题。
- **双轨分级（L1–L3 × D1–D4）**：教学深度 **L1** 快速激活 / **L2** 迁移陌生问题 / **L3** 深度自主推导，回答「这次花多少精力」；掌握目标 **D1** 了解 / **D2** 独立解释 / **D3** 手撕实现 / **D4** 工程应用，回答「最终学到什么程度」。两者正交：目标 D3 但已经会写的内容，教学上可直接 L1 跳过。
- **认知止损、自动三分与降级**：自主推导极耗精力，每场最多安排 1–2 次 L3；已会不重验；普通卡住 3 分钟给提示、非核心证明 5 分钟直接讲解；追求**单位精力的学习收益**。每场结束由 AI 自动归入 **Mastered / Covered / Deepening Backlog**，不要求学完才算结束。期末临近敢于降级、冻结工具改造：**「寒假是用来把书读厚的，期末这几天是用来把考试考完的。」**

### Harness 原则

- **定位**：不是自动化教学系统，而是个人学习的知识资产生产系统——教学发生在你与 AI 的真实交互里，Harness 只管课前组织工单与课后回收、蒸馏、审稿、发布。
- **极简三件套**：核心状态与配置只有 `sessions.json`（学了什么、到哪一步）、`routing.json`（静态任务分工）和 `prompts/`（任务规范）；不造动态调度器、评分系统、模型竞赛或自动进化。
- **分工哲学**：确定性脚本（归档/编译/拼装/浏览器检测） > 弱模型吞吐（分块提取/TikZ/控件） > 强模型判断（大纲/叙事/正文/审稿） > 你负责目标和学习。**能用确定性程序完成的事，就不要调用模型**；高价值知识必须能回查原文，不能只靠弱模型摘要。
- **`raw/` 唯一事实来源与公开脱敏**：`raw/` 永远只读不改（分支变化时保留旧归档）；`USER #n` 引用只留在私人笔记，公开页把学生困惑改写成通用 Pitfall，超纲补充用 `[+]` 标注，不编造出处，原始考题保持原文。
- **协作与交付准则**：**Chat Thinks, Agent Executes**——教学设计与全部学生可见文字归强 Chat，Agent 只负责收集、调度、测试与取证，不自行发明文案；**Thinking must materialize**——每轮都必须产出经过独立核验的可用增量，报告证据而非声明。

### Review 页的设计宪法（来自 70hub）

| 原则 | 含义 |
|---|---|
| **Respect Intelligence** | 信任读者智商，不解释显而易见的操作，不加多余提示语 |
| **Protect Attention** | 页面上的每个元素都必须证明自己存在的理由 |
| **One Focus at a Time** | 同一时刻只维持一个主要认知焦点——不是一屏硬塞一个组件 |
| **Depth Without Overload** | 保留数学深度，同时控制呈现节奏与信息负荷 |
| **Motion With Meaning** | 动效只用来引导注意力、揭示数学关系，不做装饰 |
| **Less, but Better** | 优先删掉多余界面元素，而不是堆功能 |
| **Delight Through Craft** | 正确只是底线；字体、间距、公式与节奏都要有完成度 |
| **Respect Student Agency** | 阅读和思考的节奏归学生，不强迫无意义的点击 |

- **排版不变量**：正文与标题统一 `Times New Roman`（桌面 18px / 手机 17px，约 1.5 行高）；数学公式统一走单一 `MathJax SVG` 管线，不混排 Unicode 近似符号与手排公式。
- **Question-First + Scroll-to-Reveal**：先完整呈现问题，答案初始隐藏；继续向下滚动 ≥28vh（手机 24vh）且答案顶部越过视口 62% 时触发一次入场揭示；不靠大段空白占位；向上滚不重复播放；`prefers-reduced-motion` 下瞬间显示；打印前全部展开。
- **三尺度教学与产品信条**：微观打磨组件，中观把一道题组织成 **Encounter → Solve → Generalize**（对应遇题、发现、构造验证、抽象、迁移五步教学动作），宏观对整门主题的学时与连贯性负责。产品层面坚持 *Backend richness, frontend simplicity*、*Return on Time*、*Exploitation over Exploration*（优先复用真题）、*Human-Centered Learning*（不制造落后感、及时庆祝）与 *Honest Estimates*。
- **停止规则**：数学正确、学习目标达成、交互可靠、排版达标、无重大回归——立刻停手，其余进 backlog，不做无止境的装饰抛光。

### 70hub 整门课蓝图

当多张 Review 页与 PDF 汇聚成一门完整课程，就进入 **Review Hub（70hub）** 形态：
- **Student Mode**：Onboarding → 诊断 → 个性化规划与自适应重规划 → 渐进式 Work Orders → **Master Quiz**（Survival / Understanding / Deep Mastery）→ Master Synthesis → Genesis of Mathematical Thinking → Capability / Connection Bank → Formal Proof → AI & Feynman Prompts → 进度与庆祝。
- **Developer Mode**：9 个后台标签页，管理知识图谱（DAG）、Registry、Prompts、Specs 与 opt-in 的 SHA-256 哈希链学习证据（Evidence）等。
- **治理**：DAG 批准后冻结；Counting L1 只是参考实现，不强行套成所有模块的模板；未经明确授权不远程发布。

## 泛化：换 Agent、换 Chat、换本地模型

流水线只依赖三个**角色**，不绑定具体厂商；默认配置只是作者环境，替换任何一个角色只需改环境变量或写一个极薄的适配器，不动 `skill/` 与主流程代码（完整契约见 [`skill/review-harness/references/pipeline.md`](skill/review-harness/references/pipeline.md) §11）。

| 角色 | 职责 | 默认实现 | 可替换为 |
|---|---|---|---|
| **调度 Agent** | 读 skill、跑脚本、看日志与截图、修版式 | Qoder（`qoderclicn`） | Claude Code、Codex CLI、Cursor、Cline、Aider、Gemini CLI……任何能读文件、跑命令、看图的 agent |
| **强 Chat** | 全部发表文字 + 大纲 / 分镜 / 审稿 | Gemini 网页版 + `web_chat.js`（`ALLOW_GPT` 默认 `0`） | 豆包专家模式、Claude、ChatGPT、Kimi、DeepSeek 网页版或任意 API |
| **本地模型** | 分块笔记、TikZ 图、交互控件（widgets） | Qoder CLI + `q.js`（默认 DeepSeek，GLM 可选） | Claude Code、Codex、Gemini CLI、Ollama 等任意 CLI 模型 |

- **换强 Chat（`WEB_CHAT_JS`）**：指向任意可执行 `node <adapter> send <site> <prompt-file> <out-file> --timeout <min> [--title t | --delete] [--no-model]` 的脚本——把 prompt 发给模型、结果写进 `<out-file>`，并在 stdout 打印包含 `SAVED` 的行即可。`site` 中 `gemini` 代表正文/审计通道、`gpt` 代表结构化 Markdown 通道，适配器可按 `site` 分流，也可忽略它统一转发给同一模型（如豆包专家模式）。`MAX_PROMPT = 17500` 与 `15600` 分块上限是按 Gemini 网页版 ~20K 字符上限设定的，换用大上下文模型时可按需放宽。

```js
// my_chat_adapter.js — WEB_CHAT_JS=/path/to/my_chat_adapter.js python pipe.py CS170-GRAPH outline
const fs = require('fs');
const [, , cmd, site, promptFile, outFile] = process.argv; // 其余参数按需处理或忽略
const prompt = fs.readFileSync(promptFile, 'utf8');
(async () => {
  const reply = await callYourModel(prompt, site); // 调豆包 / Claude / 本地 API 等
  fs.writeFileSync(outFile, reply, 'utf8');
  console.log('SAVED ' + outFile);
})();
```

- **换本地模型（`q.js`）**：契约为 `node q.js <lane> <prompt-file> [workdir]` → stdout 输出答案。`ds` 与 `glm` 两条 lane 分别读取 `QODER_MODEL_DS`（默认 `DeepSeek-Flash`）和 `QODER_MODEL_GLM`（默认 `GLM-5.3-Flash`），其他 lane 名会原样作为模型 id 透传给 CLI；`QODERCLICN` 切换 CLI 路径，`QODER_TIMEOUT`（毫秒）设超时；`WIDGET_MODEL` 与 `WIDGET_TIMEOUT`（秒，默认 900）控制控件生成。如果手头只有一个模型，也可以用它同时充当强 Chat 和本地模型。
- **换调度 Agent**：`skill/review-harness/` 是标准 Agent Skill 目录，命令全为普通 shell / Python / Node。Qoder 放到 `~/.qoder-cn/skills/review-harness/`，Claude Code 放到 `~/.claude/skills/review-harness/`，其他 agent 在项目根目录 `AGENTS.md`（或对应 rules）里指向 `SKILL.md` 即可；`hx.js`（ChatGPT 分发/归档）仅在有教学对话时使用，官方材料冷启动无需启用。

## 实测：CS170 孤立冷启动试跑

我们用一个**只见过这份 skill** 的隔离 Qoder 会话，仅提供 CS170（Graphs）官方讲义/习题与 `starter/`，全程只用 Gemini 网页版从零跑了一遍：

| 产物 | 实测结果 |
|---|---|
| **Review Sheet（PDF，4 页）** | 初审 `audit` 抓出 7 处真错（centroid 唯一性措辞、有向图源/汇、Road Trip 最优响应数值、product graph 边数、Bellman-Ford 条件等）并完成修复；独立二轮 `verify` 抓出 1 处 G5.2 上界偏松并收紧后，全部 3 个分片通过 `NO ERRORS` 门禁 |
| **Interactive Page（7 节 / 4 控件 / 46 beats）** | `webaudit`（通过 `wtext.cjs` 纳入控件渲染文本与 spec）提出 4 条 B 类措辞建议并全部处理（2 条自动命中 + 2 条手工补齐）；`check_page.cjs` 全项 PASS：Times New Roman、365 个 `mjx-container`（0 残留 `$`）、122/122 逐块揭示、1280px / 390px 无横向溢出、`widgets_smoke`（4 widgets / 8 inputs / 10 buttons 全部操作 0 报错）、JS/console/坏请求均为 0。**注：独立二轮 `verify web` 为节省 Gemini 调用次数在中途停止，尚未跑完，此处如实标注** |

试跑期间一共发起 27 次 Gemini 调用（约 209K 输入字符 / 87K 输出字符），本地确定性步骤合计不到 30 秒。试跑暴露的问题都已修回 `skill/` 与 `starter/`：
- **全流程 Gemini-only**：`ALLOW_GPT` 默认 `0`，`gpt` 阶段自动改走 Gemini 并以 fenced Markdown 落盘后自动去围栏；
- **输入上限与自动分块**：outline / story 设 17.5K 硬上限并直接校验报错，`audit / webaudit / verify` 自动按 ≤15.6K 分块；
- **网页端稳定性**：模型选择器菜单改版自动回退 `--no-model`；遇到 `google.com/sorry` 限流立即停手报错而非盲目重试；`.lock-<site>` 记录 PID 并在下次运行自动回收死锁；清洗回复中夹带的 `Show code` / `Gemini said` UI 标签；
- **本地模型与闭环补齐**：widgets 默认改走速度更稳的 DeepSeek-Flash（GLM 超时自动回退）；新增 `run_all.py` 串联自动修复与重审、`wtext.cjs` 把控件状态纳入审计、`check_page.cjs` 增加 `widgets_smoke` 实操冒烟。

完整时间线与性能账本见 [`docs/TESTING.md`](docs/TESTING.md)，试跑产出见 [`examples/cs170/`](examples/cs170/)。

## 快速开始

```bash
# 1. 安装 skill（以 Qoder 为例；Claude Code / 其他 agent 见「泛化」）
git clone <this-repo> ~/.qoder-cn/skills/review-harness
qoderclicn skills list                     # 确认列表里出现 review-harness

# 2. 读使用说明书
#    MANUAL.md：规划方法 / 怎么复习 / 极简 Harness 搭建 / 四条常用工作流

# 3. 直接用自然语言触发
#    「开一个 CS61C 的复习 session」
#    「把这个 ChatGPT 对话归档：https://chatgpt.com/c/...」
#    「把 CS170 的 Graphs 做成 review sheet + 网页版，走审核」
```

运行默认配置需要 Python（PyMuPDF、beautifulsoup4）、Node + Playwright / Chromium、`tectonic`、Qoder CLI 及登录好 Gemini 的专用 Chrome（CDP 9222）——每项均可替换，安装与环境变量详情见 [`starter/README.md`](starter/README.md)。

## 仓库结构

| 路径 | 内容 |
|---|---|
| [`MANUAL.md`](MANUAL.md) | 完整使用说明书：规划策略、Session 流程、从零搭 Harness 与 FAQ |
| [`skill/review-harness/`](skill/review-harness/) | 可安装 Agent Skill：`SKILL.md`、[`references/pipeline.md`](skill/review-harness/references/pipeline.md)（含 §11 适配器契约）、工单模板与脚本 |
| [`starter/`](starter/) | 开箱即用的最小脚手架：`run_all.py`、`pipe.py`、`verify.py`、`deploy_build.py`、`check_page.cjs`、`wtext.cjs`、`q.js`、`hx.js`、模板与 `routing.json` |
| [`docs/`](docs/) | [`design-decisions.md`](docs/design-decisions.md)（设计决策归档）、[`LIVING_DESIGN_PHILOSOPHY.md`](docs/LIVING_DESIGN_PHILOSOPHY.md)（设计宪法全文）、[`TESTING.md`](docs/TESTING.md)（CS170 试跑与性能账本） |
| [`examples/cs170/`](examples/cs170/) | 泛化试跑样张：4 页 PDF、交互 HTML、大纲、脱敏 `qa.json` 与桌面/手机截图 |

## 真实产物与质量红线

已跑通上线的课程页面与样张：
- **CS61C**：<https://www.ocf.berkeley.edu/~lucashan/cs61c/>
- **EECS 182**：<https://www.ocf.berkeley.edu/~lucashan/cs182/>
- **CS61B**：<https://www.ocf.berkeley.edu/~lucashan/cs61b/>
- **CS170 试跑样张**：[`examples/cs170/`](examples/cs170/)（PDF 过完整门禁；网页过 `webaudit` 与浏览器 QA，未做独立 `verify web`）

**质量红线**：独立二轮审稿必须全部 `NO ERRORS` 才准发布；所有引用与考纲规则可追溯原文且公开版严格脱敏；网页必须过真实浏览器验收（字体、MathJax、Question-First、390px 布局、0 报错）；达到停止规则即止，不做无休止抛光。

### 踩过的坑（别重蹈覆辙）

1. **建设进度 ≠ 掌握进度**：做工具比做题爽，很容易花几天完善脚手架却没学进新知识。
2. **Selection bias**：第一场总挑最熟悉的模块，后面陌生模块会慢 2–3 倍，排期必须留余量。
3. **没有停止规则**就会陷入无限调排版与动效，先写清停止条件，达标即停。
4. **不脱敏**就会把私人对话轮次与个人学习进度带进公开页面。
5. **不给证据的成功声明不算数**：审计输出文件、真实浏览器 `qa.json` 与线上 `200` 检查才是证据。

## License

[MIT](LICENSE)
