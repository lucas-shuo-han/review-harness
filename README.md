# review-harness

**One Session, One Chat, One Archive.**

> 期末还剩三天。一学期没怎么去上课，讲义、课件、作业、往年题散在十几个文件夹里——光把它们一个个打开，两个小时就过去了。你欲哭无泪，不知道重点在哪里。

**别慌，让 AI 来帮你。**

`review-harness` 是一套为期末复习而生的 AI 流水线：从考核标准逆向出重点，拆成一个个 Session 陪你学，再把学过的内容归档成能直接拿去复习的 **Review Sheet（PDF）**、**Interactive Review Page（HTML）** 和可复用的课程资产。

它不挑专业，也不挑学历——只要你有东西要复习，它就是为你准备的通用工具。

在线成品：[CS61C](https://www.ocf.berkeley.edu/~lucashan/cs61c/) · [EECS 182](https://www.ocf.berkeley.edu/~lucashan/cs182/) · [CS61B](https://www.ocf.berkeley.edu/~lucashan/cs61b/) · [CS170 试跑样张](examples/cs170/)

---

## 那，AI 怎么帮你？

### ① 逆向工程：从「考什么」倒推「学什么」

考核标准就写在那里：考纲、policies、作业、往年题。再加上一个最现实的约束——你只剩几天。

AI 从考核标准往回推：这门课真正要考的重点是什么？该分成哪几个章节？哪些必须拿分、哪些可以放掉？时间够走完哪几轮？

推出来的，就是一份天然由 AI 整理好的重点与章节划分，再往下是每个 Session 的一张工单：学什么、学到什么深度、怎么学。

### ② 拆成 Session：你只管和 AI 聊着学

把这份重点拆成一个一个 Session。每个 Session 对应一个独立的教学对话——只讲这一件事。

你不需要在十几个文件夹和浏览器标签之间来回切换：讲义、作业、前面学过的笔记，都会自动作为上下文出现在这个对话里，递到面前。注意力只放在眼前这一个问题上。

讲解的深度和最终要掌握的程度分开管：L1 快速激活 / L2 迁移陌生问题 / L3 深度自主推导；D1 了解 / D2 独立解释 / D3 手撕实现 / D4 工程应用。已经会的直接跳过；卡住 3 分钟给提示，非核心证明 5 分钟直接讲——把精力留给真正的难点。

### ③ 归档：短期能复习，长期能复用

学完不是结束。所有复习资料都会自动归档，分长短两份：

**短期归档 —— 快速 review。** 先总结这段对话，再生成两个成品：

- **Review Sheet（PDF）**：双栏 10pt、约 4 页，可直接打印或抄成考场 cheat sheet——短条目、算好的数值例子、黑白 TikZ 小图、`Pitfall / Why / Example`，`★` 标出 cheat-sheet 候选；
- **Interactive Review Page（HTML）**：一条叙事线从头滚到底。先抛问题，你想过之后再往下滚，答案才一块块出现；拖一下滑块，能看算法一步步怎么跑。Times New Roman + MathJax SVG、零依赖交互控件、390px 无横向溢出。

考前一天、考前两小时翻的，就是它。

**长期归档 —— 可复用的课程资产。** 把和 AI 的交互过程原样沉淀下来：原始对话 `raw/` 一字不改；蒸馏笔记带 `USER #n` 轮次引用与卡点记录；每场结束自动归入 `Mastered / Covered / Deepening Backlog`。一学期学完，留下的是一整门课的资产，而不是一堆聊天记录。

再往上一层，整门课还能长成 **Review Hub（70hub）**：Student Mode（诊断 → 个性化规划与自适应重规划 → 渐进式 Work Orders → Master Quiz（Survival / Understanding / Deep Mastery）→ Master Synthesis → Genesis of Mathematical Thinking → Capability / Connection Bank → Formal Proof → AI & Feynman Prompts → 进度与庆祝）+ Developer Mode（9 个管理标签页 + 可选 SHA-256 哈希链学习证据）。

走完这一趟，你大概会说：**真的很方便——这几乎就是一套为考试而生的完美策略。**

```mermaid
flowchart TB
    classDef step fill:#f6edd9,stroke:#a86f1a,color:#5a3c0c,stroke-width:1.5px
    classDef learn fill:#e8eef6,stroke:#1f4e79,color:#14314f,stroke-width:1.5px
    classDef keep fill:#eaf1ea,stroke:#3e6b48,color:#23402a,stroke-width:1.5px
    classDef gate fill:#fff4e0,stroke:#c27c0e,color:#6b4400,stroke-width:2px
    classDef pub fill:#1f4e79,stroke:#14314f,color:#ffffff,stroke-width:2px

    subgraph R["① 逆向工程 · 从考核标准倒推"]
        direction LR
        R1["考核标准 · 考纲 · 作业 · 往年题<br/>加上你还剩多少时间"]:::step --> R2["重点 · 章节划分<br/>每个 Session 一张工单"]:::step
    end

    subgraph S["② 拆成 Session · 和 AI 聊着学"]
        direction LR
        S1["一个 Session 一个独立对话"]:::learn --> S2["讲义 · 作业 · 笔记<br/>自动进上下文 · 不切 tab"]:::learn --> S3["L1–L3 深度 × D1–D4 掌握"]:::learn
    end

    subgraph K["③ 归档 · 短期 + 长期"]
        direction LR
        K1["短期归档<br/>Review Sheet（PDF）· 交互复习页（HTML）"]:::keep
        K2["长期归档<br/>raw/ 原文 · 蒸馏笔记 · 课程资产"]:::keep
    end

    G1{{"独立审稿 + 浏览器验收<br/>NO ERRORS ?"}}:::gate
    PUB["发布 / 存档"]:::pub

    R2 --> S1
    S3 --> K1
    S3 --> K2
    K1 --> G1
    G1 -->|"通过"| PUB
    K2 --> PUB

    style R fill:#fffaf2,stroke:#e0c48a
    style S fill:#f7fafd,stroke:#b9cde2
    style K fill:#f7fbf7,stroke:#b9d3bd
```

---

## 凭什么信？

「AI 写的，靠得住吗？」——这是这类工具最该回答的问题。`review-harness` 的答案是两道硬门禁，发布前必须都过：

1. **独立二轮审稿（`NO ERRORS`）**——换一个不看历史对话、只看成品的「审稿人」，逐条核查公式、数值与措辞；挑出就改、改完再审，直到全部分片零错误。
2. **真实浏览器验收**——真的开 Chrome 把网页从头滚到尾：字体、公式有没有渲染出来、答案是不是滚到了才出现、手机 390px 会不会撑破、每个按钮和滑块都操作一遍；有一项报错就不算过。

在此之上，还有几条从第一天起就没让过步的规矩：

- 原始对话 `raw/` 只读不改，每一句都能回查原文；公开页脱敏，`USER #n` 只留在私人笔记里。
- 排版统一 Times New Roman + MathJax SVG；先问后答、滚动揭示（≥28vh、手机 24vh，答案顶部越过视口 62%）——把阅读和思考的节奏还给你。
- 交互控件零第三方依赖，先被无头浏览器渲染出可见文本、控件清单和数值验收用例送审，再由真实浏览器冒烟点一遍。
- 数学正确、学习目标达成、交互可靠、视觉达标、无重大回归——就停，不无限抛光。

整条流水线也不绑死任何一家模型：调度 Agent、强 Chat、本地模型三个角色都可以换（默认 Qoder + Gemini 网页版 + DeepSeek；可换 Claude Code / Codex、豆包专家模式 / Claude / 任意 API、任意 CLI 模型）。

---

## 它真的跑过：CS170 实测

一个**只见过这份 skill** 的全新 Qoder 会话，只拿 CS170 Fall 2026 的官方材料、没有任何教学对话，全程只用一个 Gemini 网页版账号，从零做出：

- **4 页 Review Sheet（PDF）**：初审抓出并修复 7 处真实错误（有向图源 / 汇、Road Trip 最优响应数值、Bellman-Ford 适用条件等）；独立二审又收紧 1 处上界表述后，全部分片 `NO ERRORS`。
- **7 节 Interactive Review Page（HTML）**：4 个交互控件、46 个逐块段落。初审的 4 条措辞建议全部处理；真实浏览器验收全项通过——Times New Roman、365 个公式节点、122/122 逐块揭示、1280 / 390 无溢出、控件冒烟（4 widgets / 8 inputs / 10 buttons）0 报错、JS / console / 坏请求 0。

> 网页侧的独立 `verify.py web` 当时为节省额度未跑完，样张已如实标注；完整记录见 [`docs/TESTING.md`](docs/TESTING.md)，样张见 [`examples/cs170/`](examples/cs170/)。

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

环境：Python（PyMuPDF、BeautifulSoup）、Node + Playwright / Chromium、tectonic、一个登录好 Gemini 的专用 Chrome、Qoder CLI——每一样都能换；安装细节、环境变量与适配器契约见 [`ENGINEERING.md`](ENGINEERING.md)。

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
