# review-harness

**One Session, One Chat, One Archive.**

> 期末还剩三天。一学期没怎么去上课，讲义、课件、作业、往年题散在十几个文件夹里——光把它们一个个打开，两个小时就过去了。你欲哭无泪，不知道重点在哪里。

别慌，让 AI 来帮你。

`review-harness` 是一套为期末复习而生的 AI 流水线：把你的课程材料（或者你和 AI 认真学过的那段对话）变成一张能打印带进考场的 **Review Sheet（PDF）** 和一条会引导你思考的 **Interactive Review Page（HTML）**。从整理、写稿到审稿、验收，全部交给它。

在线成品：[CS61C](https://www.ocf.berkeley.edu/~lucashan/cs61c/) · [EECS 182](https://www.ocf.berkeley.edu/~lucashan/cs182/) · [CS61B](https://www.ocf.berkeley.edu/~lucashan/cs61b/) · [CS170 试跑样张](examples/cs170/)

---

## 期末前三天，资料还一个都没打开

如果你正卡在这里：

- 讲义、slides、作业、往年题散在不同文件夹，光打开就要两个小时；
- 一学期没怎么去上课，不知道老师讲了什么、哪里是重点；
- 找 AI 说「帮我复习」，换来一份看起来像那么回事、公式却经不起推敲的东西。

`review-harness` 把这三件事一件一件接住：

1. **先把书读薄。** 把你手上的官方材料（讲义、讨论课、作业、policies），或你和 AI 的教学对话，蒸馏成一份精炼笔记——定义、定理、算好的例子、易错点，以及你卡住的地方。
2. **再变成两份能复习的东西。** 同一份笔记生成一张双栏 4 页的 Review Sheet（重点打星，直接打印或抄进 cheat sheet），和一条从头滚到底的 Interactive Review Page（先抛问题，你想过之后再往下滚，答案才一块块出现）。
3. **让每一句都靠得住。** 每份成品发布前都要过两道硬门禁：独立二轮审稿逐条挑错，直到零错误（`NO ERRORS`）；真实 Chrome 把网页滚一遍、每个按钮和滑块都操作一遍，有一项报错就不算过。

---

## review-harness 是什么

`review-harness` 是一套装进你的 Coding Agent 就能用的复习流水线。核心原则只有一句：**One Session, One Chat, One Archive**——一个 Session、一个对话、一份归档。

- **学习前**：写一张工单——学什么、学到什么程度、怎么学；
- **学习中**：一个独立的教学对话，只讲这一件事；
- **学习后**：对话原文进 `raw/`（只读不改），蒸馏成笔记，编译成 PDF 与网页；
- **发布前**：独立审稿 + 真实浏览器验收。

没有教学对话也没关系：只拿官方课程材料，照样能从零冷启动——CS170 的样张就是这么做的。

整条流水线长这样：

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

学习前一张工单 → 一个独立教学对话 → 课后原文进 `raw/` → 蒸馏成笔记 → 分角色写成 PDF 与网页 → 独立审稿 → 真实浏览器验收 → 发布。

---

## 你会拿到什么

**Review Sheet（PDF）** — 双栏 10pt、约 4 页，可直接打印或抄成考场 cheat sheet。短条目、算好的数值例子、黑白 TikZ 小图、`Pitfall / Why / Example` 标签，`★` 标出 cheat-sheet 候选。

**Interactive Review Page（HTML）** — 一条叙事线从头滚到底的复习网页，不是幻灯片，也不是刷题 App：

- 正文与标题统一 Times New Roman，公式统一 MathJax SVG；
- **Question-First 滚动揭示**：先看到完整的问题，答案隐藏；继续下滚 ≥28vh（手机 24vh）且答案顶部越过视口 62% 时揭示一次；不用大段空白占位；上滚不重复；`prefers-reduced-motion` 立即显示；打印前全部展开；
- 内置零依赖交互控件——拖一下滑块，看 Dijkstra 怎么一步步长出来；
- 390px 手机屏无横向溢出，0 JS 报错。

**私人知识资产** — 原始教学对话 `raw/` 一字不改；蒸馏笔记带 `USER #n` 轮次引用与卡点记录，每场结束自动归入 `Mastered / Covered / Deepening Backlog`。只给自己看。

再往上是整门课的形态 **Review Hub（70hub）**：Student Mode（诊断 → 个性化规划与自适应重规划 → 渐进式 Work Orders → Master Quiz（Survival / Understanding / Deep Mastery）→ Master Synthesis → Genesis of Mathematical Thinking → Capability / Connection Bank → Formal Proof → AI & Feynman Prompts → 进度与庆祝）+ Developer Mode（9 个管理标签页 + 可选 SHA-256 哈希链学习证据）。

---

## 为谁做的

- **正在期末周、只剩几天的 CS 学生**：资料散、课没怎么听，需要马上抓住重点；
- **用 AI 学课的人**：平时把难课啃下来过，考前一想要复习就头大；
- **自学者 / 考研党**：手上只有官方讲义与公开课，想要体系化的复习材料；
- **任何想留下点东西的人**：一学期学完，不该只剩一堆聊天记录。

---

## 它和「直接问 AI」有什么不一样

把资料丢给 AI 说一句「帮我复习」，和用 `review-harness` 复习，区别在这里：

| 你可能担心 | review-harness 的做法 |
|---|---|
| AI 算错公式、编数值？ | **独立二轮审稿**：换一个不看历史对话、只看成品的「审稿人」，逐条核查公式、数值与措辞，改完再审，直到全部分片 `NO ERRORS` |
| 网页排版崩、手机撑破？ | **真实浏览器验收**：Times New Roman、MathJax、Question-First 揭示时序、1280 / 390 无溢出、每个控件都点一遍，有一项报错就不算过 |
| 只是把资料搬了个家？ | **设计宪法**：Question-First 先问后答、滚动揭示、零依赖交互控件、排版不变量；绝不为动效牺牲数学 |
| 它懂不懂怎么学？ | **学习策略内建**：L1–L3 × D1–D4 双轨分级（这次花多少精力 × 最终学到什么程度）、三轮复习（Coverage → Consolidation → Exam Prep）、认知止损、每场自动三分 |
| 要人盯着、反复返工？ | **一条命令闭环**：`python run_all.py <ID> all` —— 生成 → 二审 → 失败自动修复重审（默认最多 2 轮）→ 组装 → 浏览器验收；退出码 0 才算过 |
| 只能用它默认的模型？ | **三个角色可换**：调度 Agent（Qoder / Claude Code / Codex…）、强 Chat（默认 Gemini 网页版，可换豆包专家模式、任意 API）、本地模型（DeepSeek / GLM / 任意 CLI） |

这些做法背后的完整取舍，见 [`docs/design-decisions.md`](docs/design-decisions.md) 与 [`docs/LIVING_DESIGN_PHILOSOPHY.md`](docs/LIVING_DESIGN_PHILOSOPHY.md)。

---

## 它真的管用：CS170 实测

一个**只见过这份 skill** 的全新 Qoder 会话，只拿 CS170 Fall 2026 的官方材料、没有任何教学对话，全程只用一个 Gemini 网页版账号，从零做出：

- **4 页 Review Sheet（PDF）**：初审抓出并修复 7 处真实错误（有向图源 / 汇、Road Trip 最优响应数值、Bellman-Ford 适用条件等）；独立二审又收紧 1 处上界表述后，全部分片 `NO ERRORS`。
- **7 节 Interactive Review Page（HTML）**：4 个交互控件、46 个逐块段落。初审的 4 条措辞建议全部处理；真实浏览器验收全项通过——Times New Roman、365 个公式节点、122/122 逐块揭示、1280 / 390 无溢出、控件冒烟（4 widgets / 8 inputs / 10 buttons）0 报错、JS / console / 坏请求 0。

> 网页侧的独立 `verify.py web` 当时为节省额度未跑完，样张已如实标注；完整时间线与性能账本见 [`docs/TESTING.md`](docs/TESTING.md)，样张见 [`examples/cs170/`](examples/cs170/)。

---

## 怎么用

**第 1 步 · 装进你的 Agent**

```bash
git clone <this-repo> ~/.qoder-cn/skills/review-harness
qoderclicn skills list          # 能看到 review-harness 即可
```

Claude Code 放到 `~/.claude/skills/review-harness/`；其他 Agent 在 `AGENTS.md` 里指向 `SKILL.md`。

**第 2 步 · 说人话**

- 「还有三天考 CS170，帮我把 Graphs 做成 review sheet + 复习网页，走审核。」
- 「刚学完这一节，把对话归档到 `raw/`，蒸馏成笔记。」
- 「用 `materials/` 里的讲义冷启动，生成 PDF 和交互复习页。」

**第 3 步 · 或者一条命令跑完**

```bash
python run_all.py <ID> all     # 生成 → 二审（失败自动修复重审）→ 组装 → 浏览器验收
```

环境：Python（PyMuPDF、BeautifulSoup）、Node + Playwright / Chromium、tectonic、一个登录好 Gemini 的专用 Chrome、Qoder CLI——每一样都能替换；安装细节、环境变量与适配器契约见 [`ENGINEERING.md`](ENGINEERING.md)。

---

## 仓库结构

- [MANUAL.md](MANUAL.md)：产品与学习方法说明书
- [ENGINEERING.md](ENGINEERING.md)：工程实现、架构细节与组件替换指南（面向 AI 与工程师）
- [skill/review-harness/](skill/review-harness/)：可安装的 Agent Skill
- [starter/](starter/)：最小可运行脚手架（流水线、审核、一键闭环、浏览器验收、样式模板）
- [docs/](docs/)：设计理念全文、设计决策归档与试跑记录
- [examples/cs170/](examples/cs170/)：CS170 试跑样张（PDF、HTML、截图与验收结果）

## License

MIT
