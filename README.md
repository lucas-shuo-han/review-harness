# review-harness

**One Session, One Chat, One Archive.**

`review-harness` 是一套面向 CS 学生与自学者的个人学习知识资产生产系统。它把每一次认真学过的学习 Session（或官方课程材料），变成可归档、可蒸馏、可复习、可发布的双栏打印 PDF 与单文件交互式复习网页。它不替你学习，只保证你认真学过的东西不会学完就散掉——所有成品在发布前必须通过「独立二轮审稿」与「真实 Chrome 浏览器验收」两道硬门禁。

在线成品示例：[CS61C](https://www.ocf.berkeley.edu/~lucashan/cs61c/) · [EECS 182](https://www.ocf.berkeley.edu/~lucashan/cs182/) · [CS61B](https://www.ocf.berkeley.edu/~lucashan/cs61b/) · [CS170 试跑样张](examples/cs170/)

---

## 为什么做这个

这个项目起源于一次教训。期末周同时复习四门 CS 课，我们花了好几天搭起一个庞大的 CS70 Review Hub——DAG 知识图谱导航、90 个模块、学生模式与开发者模式一应俱全。结果「复习基础设施建设」的进度飞快，「脑子里真正会了的东西」几乎没动。

于是我们把摊子彻底收回来，只保留真正不可省略的三个环节：**学习前一张工单、学习中一个独立对话、学习后一条把对话变成复习资料的流水线**。教学只发生在你和 AI 的真实交互里；系统不替你做决定，只负责把你已经付出的思考沉淀下来。

---

## 你会得到什么

认真学完一块内容（例如「图论：最短路和最小生成树」）后，你会得到三类即时产物，以及一套面向整门课的扩展形态：

### 1. Review Sheet（PDF）
双栏 10pt 排版、约 4 页，可直接打印或直接抄成考场 cheat sheet。内容全部压缩为高密度短条目、算好的数值例子、黑白 TikZ 小图，以及明确的 Pitfall / Why / Example，并用 ★ 标出 cheat-sheet 候选条目。

### 2. Interactive Review Page（HTML）
单文件网页，沿一条完整的叙事线从头滚到底——不是幻灯片，也不是刷题 App。
- **排版与公式**：正文与标题统一 Times New Roman，公式统一走 MathJax SVG 管线。
- **Question-First 滚动揭示**：先完整呈现问题，答案初始隐藏；继续往下滚至少 28vh（手机端 24vh）且答案顶部越过视口 62% 时才揭示一次，不用大段空白占位，往上滚不重复触发；开启 `reduced-motion` 时瞬间显示，打印前自动全部展开。
- **零依赖交互与移动端适配**：内置无第三方库的交互小控件（拖动滑块、点击按钮直观观察数学关系的变化），在 390px 手机屏幕下无横向溢出。

### 3. 私人知识资产
原始教学对话一字不改地存入 `raw/`；蒸馏笔记保留 `USER #n` 原文溯源与卡点记录，每场结束后自动归入 `Mastered` / `Covered` / `Deepening Backlog`。这部分只给自己看，不对外公开。

### 4. 整门课形态：Review Hub（70hub）
当单块内容扩展到整门课时，系统提供双模式形态：
- **Student Mode**：Onboarding → 诊断 → 个性化规划与自适应重规划 → 渐进式 Work Orders → Master Quiz（Survival / Understanding / Deep Mastery）→ Master Synthesis → Genesis of Mathematical Thinking → Capability / Connection Bank → Formal Proof → AI & Feynman Prompts → 进度与庆祝。
- **Developer Mode**：9 个后台标签页，涵盖知识图谱 DAG、Registry、Prompts、Specs、Evidence 等，支持可选的 SHA-256 哈希链学习证据。

---

## 它怎么运转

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
        P1["定目标 · 诊断薄弱点"]:::plan --> P2["Work Order 工单<br/>学什么 · 学到什么程度 · 怎么学"]:::plan
    end

    subgraph L["② 学习 · 一个 Session 一个独立对话"]
        direction LR
        L1["独立教学对话<br/>由浅入深 · 卡住就换讲法"]:::learn --> L2["追问 · 自测 · 记录卡点"]:::learn
    end

    subgraph A["③ 归档 · 无损"]
        A1["raw/&lt;ID&gt;.md<br/>对话原文 · 只读不改"]:::keep
    end

    subgraph D["④ 蒸馏 · 分块提炼"]
        direction LR
        D1["分块阅读<br/>定义 · 定理 · 易错点 · 卡点"]:::dist --> D2["精炼笔记 notes00.md<br/>约 10K 字符"]:::dist
    end

    subgraph R["⑤ 生产 · 强模型写作 + 弱模型画图"]
        direction LR
        PDF["Review Sheet · PDF<br/>定大纲 → 逐节写 → TikZ 画图 → 双栏排版"]:::prod
        WEB["Interactive Review Page · HTML<br/>分镜 → 逐节写 → 交互控件 → 拼装"]:::prod
    end

    G1{{"⑥ 独立审稿<br/>全部 NO ERRORS ?"}}:::gate
    FIX["按审稿意见修复<br/>重新送审"]:::fix
    G2["⑦ 浏览器验收<br/>check_page.cjs"]:::gate
    PUB["⑧ 发布 / 存档<br/>deploy/&lt;course&gt;/"]:::pub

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

一句话：学习前一张工单 → 一个独立教学对话 → 课后原文进 `raw/` → 蒸馏成笔记 → 分角色写成 PDF 与网页 → 过独立审稿与真实浏览器验收 → 才允许发布。

---

## 它凭什么可信：两道门禁

生成式模型写复习资料最大的问题不是「写不出来」，而是「错得很像真的」。在 `review-harness` 中，无论 PDF 还是网页，发布前必须过两关：

1. **独立二轮审稿**：换一个完全不看历史对话、只看成品的「审稿人」，逐条核查公式、数值与措辞。问题分为 **A 类（确定错误）** 和 **B 类（值得修正的措辞）**；挑出就改、改完再审，直到全部分片返回 `NO ERRORS`（零错误）。
2. **真实浏览器验收**：启动真实的 Chrome 把网页从头滚到尾——检查字体是否正确加载、公式是否全部渲染、答案是否严格按滚动条件揭示、390px 手机视口是否撑破，并将页面上的每一个按钮和滑块实际操作一遍。只要有一项报错，就不算通过。

交互控件同样纳入审核闭环：系统会先用无头浏览器渲染出控件的初始文本、控件清单与数值验收用例，连同正文一起交给审稿人核验；JS 源码不发给审稿人，具体交互行为由真实浏览器冒烟测试兜底。

---

## 我们相信什么

这套工具的每一个取舍，都来自三条底线：怎么学、怎么搭流水线、怎么设计阅读体验。

### 学习战略：在有限精力里换最大收益
- **考纲是硬约束**：考纲是覆盖约束，真实问题是叙事主线，职业能力是长期出口，自主推导是教学方式。期末前，考纲之外再有意思的内容也不抢复习时间。
- **P0–P3 优先级与三轮解耦**：P0 保考纲覆盖与完整框架，P1 攻核心原理、公式、典型题与独立纸笔解题，P2 做综合题、真题与面试迁移，P3（Hard Mathematics、复杂证明、手撕实现）选择性延期，超纲内容直接进寒假 Backlog。通过 **Coverage（把书读薄，允许部分只是 Covered）→ Consolidation（把书读厚）→ Exam Preparation（PDF、Cheat Sheet、真题恢复熟练度）** 三轮复习，把「覆盖」和「深度」在时间上拆开。时间不够时，可以从第一轮直接跳第三轮——但 PDF 补得了 coverage，补不了独立解题，考前必须做真题。
- **双轨分级与认知止损**：教学深度（L1 快速激活 / L2 迁移陌生问题 / L3 深度自主推导）与掌握目标（D1 了解 / D2 独立解释 / D3 手撕实现 / D4 工程应用）彼此正交——目标高不等于当下成本高。自主推导极耗精力，每场最多 1–2 次 L3；已会的内容不重复验证；普通卡住 3 分钟给提示，非核心证明 5 分钟直接讲；疲劳就切低耗能模式。Session 完成不等于全部掌握，敢于在期末降级：寒假是用来把书读厚的，期末这几天是用来把考试考完的。

### Harness 原则：极简、克制、可溯源
- **非自动化教学，极简三文件**：一个 Session = 一个独立教学对话 = 一个独立知识资产单元。核心状态只靠三个文件维持：`sessions.json`（学了什么、到哪一步）、`routing.json`（什么任务交给谁）、`prompts/`（每类任务怎么做）。不做动态调度器、评分系统或自动进化。
- **分工哲学与事实来源**：遵循「确定性脚本 > 弱模型吞吐 > 强模型判断 > 专项模型产出」，能用确定性程序完成的事绝不调用模型。`raw/` 是唯一事实来源，永不覆盖（分支变了保留旧档）。公开与私人严格分层：`USER #n` 只留在私人笔记里；公开页把个人困惑改写为通用 Pitfall，超出原始材料的补充用 `[+]` 标注，不编造出处，原始考题保持原文。
- **Chat Thinks, Agent Executes**：教学设计与全部学生可见文字归强 Chat（默认 Gemini 网页版），Agent 只负责收集、调度、测试与取证，不自行发明文案。每一轮思考都必须物化（Thinking must materialize）为经过独立核验的增量，只报告证据，不报告声明。

### Review 页设计宪法
沿用自 70hub 的设计标准，核心是「后台可以很丰富，前端必须足够简单」（Backend richness, frontend simplicity）——学生永远不用自己导航整个 DAG 或自己搭课程。
- **八条体验原则**：Respect Intelligence（不解释显而易见的事）、Protect Attention（每个元素都要证明存在理由）、One Focus at a Time（同一时刻一个认知焦点）、Depth Without Overload（保住数学深度，控制呈现负荷）、Motion With Meaning（动效只用来引导注意力和揭示数学关系）、Less, but Better、Delight Through Craft（正确只是底线，字体、间距、公式、节奏要有讲究）、Respect Student Agency（阅读与思考的节奏归学生）。
- **排版与教学结构**：正文与标题统一 Times New Roman（桌面 18px / 手机 17px，约 1.5 行高），公式统一 MathJax SVG 管线不混排。内容按微观（组件）→ 中观（一道题：Encounter → Discover → Solve → Abstract → Transfer，归并为 Encounter → Solve → Generalize 三段）→ 宏观（主题选题、深度与连贯性）组织，绝不为优化单个组件牺牲整个主题。
- **以人为本与停止规则**：复用真题与熟悉对象（Exploitation over Exploration）；不制造落后感，每个任务都有庆祝，随时可以停下；时间预算保守真实，区分核心与可选。一旦满足「数学正确、学习目标达成、交互可靠、排版达标、无重大回归」，立刻停止，不做无止境的抛光。

---

## 它真的跑过：CS170 实测

我们用隔离的 Qoder 会话（仅加载本项目的 skill、仅输入 CS170 Graphs 官方材料、全程只用一个 Gemini 网页版账号）从零完整跑了一遍，全程共 27 次 Gemini 调用（约 209K 输入 / 87K 输出字符）：

- **4 页 Review Sheet（PDF）**：初审抓出 7 处真实错误（包括有向图源 / 汇定义、Road Trip 最优响应数值、Bellman-Ford 适用条件等）并全部修正；独立二审又抓出 1 处上界表述偏松，收紧后全部分片达到 `NO ERRORS`。
- **7 节复习网页（HTML）**：包含 4 个交互控件、46 个逐块揭示段落。初审提出的 4 条措辞建议全部处理；真实浏览器验收全项通过——字体正确、365 个公式节点全部渲染、122/122 逐块揭示正常、1280px 与 390px 视口均无溢出、控件冒烟测试 0 报错、JS / console / 坏请求均为 0。为节省 Gemini 额度，网页端的独立二审中途停止，我们在产物中如实标注了「未做 verify web」。

这次实测踩过的坑已经全部修回工具里：全流程单靠 Gemini 即可跑通（不依赖 GPT）、提示词 17.5K 上限与 15.6K 自动分块、选模型失败自动回退、遇到 `google.com/sorry` 限流立刻停手、残留锁按 PID 自动回收、交互控件默认走更稳的 DeepSeek、审稿意见自动修复重审，以及将控件纳入审稿与浏览器冒烟测试。

---

## 怎么用

1. **安装 skill**：将 `skill/review-harness/` 复制到 Qoder 的 `~/.qoder-cn/skills/review-harness/`（其他 Agent 也可接入，详见工程文档），运行 `qoderclicn skills list` 确认可见即可。
2. **阅读说明书**：先看 [MANUAL.md](MANUAL.md)，了解怎么规划考纲、怎么推进三轮复习、怎么搭 Harness 以及怎么使用 skill。
3. **直接说人话触发**：例如——
   - 「开一个 CS61C 的复习 session」
   - 「把这个 ChatGPT 对话归档：https://chatgpt.com/c/...」
   - 「把 CS170 的 Graphs 做成 review sheet + 网页版，走审核」
4. **一键跑完闭环**：如果不想分步操作，直接运行：

   ```bash
   python run_all.py <ID> all
   ```

   它会自动串联「生成 → 独立二审（不过则自动修复并重审，默认最多再跑 2 轮）→ 组装 → 浏览器验收」，退出码为 0 才算全过；中途被中断后重跑同一条命令，会自动跳过已完成的产物。
5. **运行环境与可替换性**：基础依赖包括 Python（PyMuPDF、BeautifulSoup）、Node + Playwright/Chromium、tectonic、一个已登录 Gemini 的专用 Chrome，以及 Qoder CLI。其中每一项都可以替换——你可以换调度 Agent、换强 Chat（如豆包专家模式、Claude 或任意 API），也可以接入本地模型。具体工程实现与替换方式请见 [ENGINEERING.md](ENGINEERING.md)。

---

## 仓库结构

- [MANUAL.md](MANUAL.md)：产品与学习方法说明书
- [ENGINEERING.md](ENGINEERING.md)：工程实现、架构细节与组件替换指南（面向 AI 与工程师）
- [skill/review-harness/](skill/review-harness/)：可直接安装的 Agent Skill
- [starter/](starter/)：最小可运行脚手架（流水线、审核、一键闭环、浏览器验收、样式模板）
- [docs/](docs/)：设计理念全文、设计决策归档与试跑记录
- [examples/cs170/](examples/cs170/)：CS170 试跑样张（PDF、HTML、截图与验收结果）
