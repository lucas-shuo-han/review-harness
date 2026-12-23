# review-harness

我们曾花了好几天，搭出一个有 DAG、90 个模块、双模式的庞大 CS70 Review Hub。结果作为这个产品的第一位消费者，自己几乎没消费过。进度条有两条：一条是「复习基础设施建设」，一条是「脑子里真正会了的东西」。第一条走得很远，第二条原地踏步。

`review-harness` 是从那个教训里长出来的个人知识资产生产系统，给正在用 AI 学 CS 课程、准备期末考的学生和同行用。它不替你学习，也不做又一个刷题 App——它只负责把你和 AI 认真学过的每一个小时无损收回来，变成经过独立审稿（`NO ERRORS`）和真实浏览器验收的复习材料。

整套系统只有一句核心原则：**One Session, One Chat, One Archive.**（一个 Session，一个对话，一份归档。）

---

## 为什么做这个东西

用 AI 学难课（比如算法、体系结构、深度学习）时，对话里的推导往往很透彻，但关掉网页标签，理解就开始散掉。考前想复习，面对的是几十段散落的聊天记录、半成品笔记，以及来不及重读的教科书。

`review-harness` 把「学习」和「生产复习材料」拆开，只做三件事：

1. **学习前**：把「今天学什么、学到什么程度、怎么学」写成一张工单，递给一个独立的 AI 对话。
2. **学习后**：把那段真实的教学对话无损归档进只读目录 `raw/`，提炼成结构化的私人知识资产。
3. **考前**：把知识资产（或直接从官方课程材料冷启动）编译成你能打印带进考场的 Review Sheet PDF，以及能按叙事节奏滚动阅读的 Interactive Review Page。

教学始终发生在你和 AI 的真实交互里；Harness 只负责教学前的组织，以及教学后的回收、整理、审核与发布。

---

## 它是怎么运转的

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

## 你会得到什么

系统的产出严格分为两层：**私人知识资产**（不公开）和**公开 Review**（脱敏、核验后可分享给同学和学弟学妹）。

私人层保留原始教学对话 `raw/`、带 `USER #n` 轮次引用的蒸馏笔记 `notes*.md`、理解障碍记录，以及每次 Session 结束后的自动三分状态（`Mastered` / `Covered` / `Deepening Backlog`）。公开层只保留经过核验的教学叙事与知识结构，不包含任何私人对话痕迹和个人进度。

公开 Review 有三种形态：

### 1. Review Sheet（PDF）

面向考前快速回顾和开卷考试。双栏排版、10pt 字号、短条目，可直接打印或手抄；用星标 `★` 标出 cheat-sheet 候选，用 `Pitfall / Why / Example` 标签区分易错点、直觉和例题，配小而清楚的黑白 TikZ 图。

### 2. Interactive Review Page（HTML）

一条叙事线的滚动学习页——不是幻灯片，也不是刷题 App。

- **排版与数学**：正文与标题统一 Times New Roman（桌面 18px / 移动 17px / 1.5 行高）；数学公式统一走 MathJax SVG，不混排 Unicode 近似符号。
- **Question-First 与滚动揭示**：先完整呈现问题，不放「Show Answer」按钮，也不靠大段空白挡住答案。向下继续滚动至少 28vh（手机 24vh）且答案顶部越过视口 62% 时，答案揭示一次；向上滚不重复播放动画；`prefers-reduced-motion` 下直接显示；打印前全部展开。
- **逐块节奏与交互 Widget**：内容按 `beat` 逐块出现，动效只服务于数学关系。交互 widget 严格控制在 720px 宽以内、零第三方依赖，每个都带有明确的教学目的和数值验收用例。

### 3. Review Hub（70hub 形态）

面向整门学期课程的更大产品形态，包含 Student Mode（4 步 onboarding、诊断、个性化路径、首页只显示当前 Work Order、Depth Offer 与自适应重规划）、Developer Mode（9 个管理标签页），以及可选的本地证据系统（append-only、SHA-256 哈希链）。

### 已经跑出来的实例

- **CS61C**（计算机组成）：<https://www.ocf.berkeley.edu/~lucashan/cs61c/>
- **EECS 182**（深度神经网络）：<https://www.ocf.berkeley.edu/~lucashan/cs182/>
- **CS61B**（数据结构）：<https://www.ocf.berkeley.edu/~lucashan/cs61b/>
- **CS70 Final Review Hub（70hub）**：本地形态（涵盖 17 主题 × L1–L3 共 51 关，M1 通过创意总监终审 28/30）
- **CS170（Graphs 泛化测试样张）**：见本仓库 `examples/cs170/`

---

## 它凭什么可信

AI 生成的复习资料最怕两件事：一是数学上似是而非的隐性错误，二是网页排版和公式渲染一团糟。我们不靠「看着还行」做决定，所有产出必须过两道硬门禁：

**第一道：独立二轮审稿（`NO ERRORS`）。**
流水线先做初审与最小修复，再由独立二轮审核只盯「确实错误或会误导考试」的问题。审计结论只有两种：`NO ERRORS`，或者继续修。所有出处必须可追溯，原始考题保持原文，超出对话或官方材料范围的补充必须显式标出 `[+]`。

**第二道：真实浏览器验收（`check_page.cjs`）。**
HTML 页面不是生成完就结束，必须在真实无头浏览器里跑完自动化 QA：核对字体是否为 Times New Roman、MathJax SVG 是否全部渲染且无残留 `$`、1280px 桌面端与 390px 移动端是否零横向溢出、Question-First 滚动揭示与 `beat` 逐块出现是否触发正常、所有 widget 的输入框和按钮操作是否零报错，以及零 JS 错误、零 console 错误、零坏请求。

同时我们设了明确的**停止规则**：数学正确、学习目标达成、交互可靠、视觉达标、无重大回归——就停，不陷入无限抛光。

---

## 我们相信什么

这套系统不是在白板上设计出来的，而是在期末周现场一次次踩坑逼出来的。背后的取舍可以归结为三组信念。

### 学习战略：把「覆盖」和「深度」拆开

我们不把复习几门课当成互不相干的背诵任务，但「以点带面」极易滑向无限扩张。因此立了四条硬约束：**考纲是覆盖约束，真实问题是叙事主线，职业能力是长期出口，自主推导是教学方式。** 考纲之外再有意思的延伸，一律放进 Backlog。

在时间上，复习分为三轮：**Coverage（把书读薄）** 先建地图、打通连接，允许部分概念停在 Covered；**Consolidation（把书读厚）** 只在有余力时攻克复杂证明与薄弱点；**Exam Preparation** 回归真题与 Cheat Sheet。时间不够时，直接从第一轮跳进第三轮。

精力分配遵循双轨正交分级：教学深度（L1 快速激活 / L2 迁移 / L3 自主推导）与掌握深度（D1 了解 / D2 独立解释 / D3 独立实现 / D4 工程应用）彼此独立——目标高不等于必须高耗能。每个 Session 最多安排 1–2 次 L3 推导，普通卡壳 3 分钟给提示，非核心证明 5 分钟直接讲解。我们追求的是单位精力的学习收益。期末临近时必须敢于降级，冻结一切工具建设和超纲拓展——**「寒假是用来把书读厚的，期末这几天是用来把考试考完的。」**

### Harness 原则：各司其职，可回查原文

核心协作协议是 **Chat Thinks, Agent Executes**。本地 Agent 只做收集、调度、转发、浏览器测试与留证，不越界替强模型写学生可见正文。

模型路由坚持静态分工，不建花哨的动态评分或模型竞赛：确定性任务交给脚本；批量读材料、分块笔记、画 TikZ 图交给快模型；大纲、叙事分镜和数学审核交给强模型；学生可见正文交给写作模型；无依赖交互 widget 交给前端模型。高价值知识必须能回查 `raw/` 原文，绝不只依赖弱模型摘要。

### Review 页设计宪法：克制、尊重智力

我们不是在做注意力经济产品，也不是在做花哨的动画课本。学习页的唯一衡量标准是学生能否独立思考、真正弄懂困难的数学概念。

因此我们把排版定为不可妥协的产品不变量，拒绝无意义的装饰性动效，宁可删掉多余内容也不堆砌界面元素。Question-First 与滚动揭示的存在，是为了把阅读和思考的节奏还给学生，而不是用弹窗和按钮打断注意力。完整设计宪法见 `docs/LIVING_DESIGN_PHILOSOPHY.md`。

---

## 它真的跑过：CS170 实测

为了验证这套方法不是只能在原作者的本地环境里运转，我们开了一个只见过 `review-harness` skill、装着 `starter/` 的全新会话，仅提供 CS170 Fall 2026（Graphs）官方材料、没有任何教学对话，进行了一次冷启动试跑。完整记录与样张在 `docs/TESTING.md` 和 `examples/cs170/`。

**最终产物与验收结果：**

- **PDF（`cs170-graphs.pdf`）**：4 页双栏、4 张 TikZ 图、101 KB，逐页转图目检无空页、溢出或缺字。初审抓出并修复了 7 处真实错误，随后独立二轮 `verify` 返回 `NO ERRORS`。
- **交互网页（`graphs.html`）**：7 节正文、4 个交互 widget、46 个 beats。网页初审（含 widget 控件与规格）给出 0 条确定错误、4 条 B 类措辞建议并全部处理。`check_page.cjs` 真实浏览器 QA 全项通过：365 个 `mjx-container`、0 残留 `$`、1280px 与 390px 均无横向溢出；Question-First 从初始 0/7 滚动至 7/7 全部揭示，122/122 逐块出现；`widgets_smoke` 实测操作了全部 4 个 widget、8 个输入框、10 个按钮，触发 3 次重渲染，0 报错；全程 0 JS 错误、0 console 错误、0 坏请求。
- **诚实说明**：那次试跑为节省 Gemini 额度，在中途停止了网页半边的独立二轮 `verify.py web`。因此 `examples/cs170/` 被明确标注为「展示 skill + starter 产物形态的样张」，而非已走完双端全门禁的发布稿。

**真实开销账本：**
整次试跑共触发 27 次 Gemini 网页版调用（约 209K 输入字符、87K 输出字符），含浏览器操作耗时约 33–38 分钟；本地模型反而是更大的时间头，共耗时 47 分钟（TikZ 画图 6 分钟；widget 阶段 GLM 空转 23 分钟无产出，回退 DeepSeek 后 24 分钟完成）；所有确定性本地脚本（编译、组装、浏览器 QA）合计不到 30 秒。

---

## 怎么用

### 1. 安装与准备

将 `skill/review-harness/` 安装到你的 Coding Agent，拷贝 `starter/` 作为新课程的工作区，并先通读 `MANUAL.md` 了解完整工作流与质量红线。

### 2. 用自然语言触发

日常使用不需要背命令，直接对装好 skill 的 Agent 说人话即可：

- 「帮我给 CS170 的 Graphs 模块出一张复习工单，按 L2 深度准备。」
- 「刚学完这一节，把对话归档进 `raw/`，蒸馏笔记并更新学习状态。」
- 「拿 `materials/` 里的官方讲义冷启动，给 `G01` 生成 PDF 和交互复习页。」

### 3. 一键跑完生成与验收闭环

当笔记或官方材料就绪后，也可以直接跑一键闭环脚本：

```bash
python run_all.py <ID> all
```

### 4. 依赖与模型替换

流水线在设计上只认三个抽象角色：调度 Agent、强 Chat 模型、本地模型。默认配置是 Qoder + Gemini 网页版 + DeepSeek，但你可以按需替换成 Claude Code、豆包专家模式、任意 HTTP API 或其他本地 CLI 模型。环境搭建、脚本参数与模型替换指南请直接阅读 ENGINEERING.md。

---

## 仓库结构

```text
.
├── MANUAL.md                  # 产品与工作流说明书（先读这份）
├── ENGINEERING.md             # 工程实现、环境配置与模型替换指南
├── skill/
│   └── review-harness/        # 可安装的 Agent Skill
├── starter/                   # 最小可跑脚手架
├── docs/
│   ├── LIVING_DESIGN_PHILOSOPHY.md  # Review 页设计宪法
│   ├── design-decisions.md          # 学习战略、Harness 与踩坑记录
│   └── TESTING.md                   # CS170 冷启动试跑记录与性能账本
└── examples/
    └── cs170/                 # CS170 Graphs 试跑样张（PDF / HTML / qa.json / 截图）
```

## License

MIT
