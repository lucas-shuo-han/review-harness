# review-harness

**One Session, One Chat, One Archive.**

[CS61C](https://www.ocf.berkeley.edu/~lucashan/cs61c/) · [EECS 182](https://www.ocf.berkeley.edu/~lucashan/cs182/) · [CS61B](https://www.ocf.berkeley.edu/~lucashan/cs61b/) · [CS70 Final Review Hub (70hub)](https://lucas-shuo-han.github.io/cs70/) · [CS170 Graphs 样张](https://lucas-shuo-han.github.io/cs170/)

期末还剩三天，一学期没怎么去上课，讲义、课件、作业、往年题散在十几个文件夹里，光一个个打开就要两个小时，你欲哭无泪，不知道重点在哪里。别慌，让 AI 来帮你。`review-harness` 是一条为期末复习而生的 AI 流水线：从考核标准逆向出重点，拆成独立的 Session 陪你学，再把过程与成果归档成可打印的 Review Sheet（PDF）、可交互的 Review Page（HTML）和可复用的课程资产。它靠两道硬门禁守住底线——独立二轮审稿（`NO ERRORS`）与真实浏览器验收——不挑专业和学历，只要你有东西要复习就能用。

## AI 怎么帮你

寒假是用来把书读厚的，期末这几天是用来把考试考完的。整条流水线按同一套节奏推进，把零散材料变成能进考场的战力。

### 逆向工程：从「考什么」倒推「学什么」

考核标准就写在那里：考纲、policies、作业、往年题，再加上一个最现实的约束——你只剩几天。`review-harness` 从考核标准往回推：真正要考的重点是什么、该分成哪几个章节、哪些必须拿分、哪些可以放掉、时间够走完哪几轮。推出来的不仅是一份由 AI 整理好的重点与章节划分，还有每个 Session 的一张工单，写明学什么、学到什么深度、怎么学。

### 拆成 Session：一个对话只讲一件事

把重点拆成一个个 Session，一个 Session 对应一个独立教学对话，一次只讲一件事——注意力只放在眼前这一个问题上。讲义、作业和前面学过的笔记会自动作为上下文进入当前对话，不用在十几个文件夹和标签页之间来回切换，你只管和 AI 聊着学。讲解深度和掌握程度分开管：

- 讲解深度：L1 快速激活 / L2 迁移陌生问题 / L3 深度自主推导
- 掌握程度：D1 了解 / D2 独立解释 / D3 手撕实现 / D4 工程应用

已经会的直接跳过；卡住 3 分钟给提示，非核心证明 5 分钟直接讲。

### 归档：短期能打仗，长期能复用

学完不是结束，所有复习资料按长短两层沉淀：

- **短期归档（快速 review）**：总结当前对话，直接产出两份成品。
  - **Review Sheet（PDF）**：双栏 10pt、约 4 页，可直接打印或抄成考场 cheat sheet；短条目、算好的数值例子、黑白 TikZ 小图、`Pitfall / Why / Example`，并用 `★` 标出 cheat-sheet 候选。
  - **Interactive Review Page（HTML）**：一条叙事线从头滚到底；先抛问题，你想过之后再往下滚，答案才一块块出现；拖一下滑块就能看算法一步步怎么跑；Times New Roman + MathJax SVG、零依赖交互控件、390px 无横向溢出。考前一天、考前两小时翻的就是它。
- **长期归档（可复用的课程资产）**：原样留存与 AI 的交互过程——原始对话 `raw/` 一字不改；蒸馏笔记带 `USER #n` 轮次引用与卡点记录；每场结束自动归入 `Mastered`、`Covered` 或 `Deepening Backlog`。一学期学完，留下的是一整门课的资产，而不是一堆聊天记录。

再往上一层，整门课还能长成 **Review Hub（70hub）**：

- **Student Mode**：诊断 → 个性化规划与自适应重规划 → 渐进式 Work Orders → Master Quiz（Survival / Understanding / Deep Mastery）→ Master Synthesis → Genesis of Mathematical Thinking → Capability / Connection Bank → Formal Proof → AI & Feynman Prompts → 进度与庆祝。
- **Developer Mode**：9 个管理标签页 + 可选 SHA-256 哈希链学习证据。

走完这一趟，你大概会说：真的很方便——这几乎就是一套为考试而生的完美策略。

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

## 凭什么信？

复习资料最怕 AI 自信地算错。`review-harness` 用两道硬门禁和不可退让的规矩把关：

- **独立二轮审稿（`NO ERRORS`）**：换一个不看历史对话、只看成品的审稿人，逐条核查公式、数值与措辞；区分 A 类确定错误与 B 类值得修正的措辞，挑出就改、改完再审，直到全部分片零错误。
- **真实浏览器验收**：真的拉起 Chrome 把网页从头滚到尾，检查字体、公式渲染、滚动揭示时机、390px 手机端是否撑破，并逐一操作按钮与滑块；有一项报错就不算过。

底线与停止规则同样写死：

- `raw/` 只读不改，公开页脱敏，`USER #n` 只留在私人笔记。
- 排版统一 Times New Roman + MathJax SVG；先问后答、滚动揭示（桌面端至少 28vh、手机端 24vh，答案顶部越过视口 62%）。
- 交互控件零第三方依赖，先经无头浏览器输出可见文本、控件清单与数值验收用例送审，再由真实浏览器冒烟点一遍。
- 停止规则：数学正确、学习目标达成、交互可靠、视觉达标、无重大回归——就停，不无限抛光。
- 模型可替换：调度 Agent、强 Chat、本地模型三个角色都不绑死厂商（默认 Qoder + Gemini 网页版 + DeepSeek；可换 Claude Code / Codex、豆包专家模式 / Claude / 任意 API、任意 CLI 模型）。

## 它真的跑过：CS170 实测

CS170 是纯 AI 生成、AI 模拟的 AI native 样张，也是这套设计的蓝本；[CS61C](https://www.ocf.berkeley.edu/~lucashan/cs61c/)、[EECS 182](https://www.ocf.berkeley.edu/~lucashan/cs182/)、[CS61B](https://www.ocf.berkeley.edu/~lucashan/cs61b/) 则是人与 AI 互动之后产出的结果。

在 CS170 实测里，一个只见过这份 skill 的全新 Qoder 会话，只拿 CS170 Fall 2026 官方材料、没有任何教学对话，全程只用一个 Gemini 网页版账号，从零做出了两份成品：

- **4 页 Review Sheet（PDF）**：初审抓出并修复 7 处真实错误（包括有向图源 / 汇、Road Trip 最优响应数值、Bellman-Ford 适用条件等）；独立二审再收紧 1 处上界表述后，全部分片 `NO ERRORS`。
- **7 节 Interactive Review Page（HTML）**：包含 4 个交互控件、46 个逐块段落；初审 4 条措辞建议全部处理；真实浏览器验收全项通过——Times New Roman、365 个公式节点、122/122 逐块揭示、1280 / 390 无溢出、控件冒烟（4 widgets / 8 inputs / 10 buttons）0 报错、JS / console / 坏请求 0。
- **开销事实**：整次试跑共 27 次 Gemini 网页版调用（约 209K 输入字符、87K 输出字符），本地模型耗时 47 分钟，确定性脚本不到 30 秒。
- **诚实说明**：网页侧的独立 `verify.py web` 当时为省额度未跑完，样张已如实标注；完整记录见 `docs/TESTING.md`，样张见 `examples/cs170/`。

## 怎么用

1. **装进你的 Agent**
   - Qoder CLI：`git clone <this-repo> ~/.qoder-cn/skills/review-harness` 后执行 `qoderclicn skills list`。
   - Claude Code：放到 `~/.claude/skills/review-harness/`。
   - 其他 Agent：在 `AGENTS.md` 中指向 `SKILL.md`。
2. **直接说人话**
   - 「还有三天考 CS170，帮我把 Graphs 做成 review sheet + 复习网页，走审核。」
   - 「刚学完这一节，把对话归档到 `raw/`，蒸馏成笔记。」
3. **跑完整流水线**

   ```bash
   python run_all.py <ID> all
   ```

   按「生成 → 二审（失败自动修复重审）→ 组装 → 浏览器验收」执行。环境依赖（Python、Node 与 Playwright、tectonic、专用 Chrome、Qoder CLI，每一样都能换）见 [ENGINEERING.md](ENGINEERING.md)。

## 仓库结构

- [MANUAL.md](MANUAL.md)：产品与学习方法说明书。
- [ENGINEERING.md](ENGINEERING.md)：工程实现、架构细节与组件替换指南（面向 AI 与工程师）。
- [skill/review-harness/](skill/review-harness/)：可安装的 Agent Skill。
- [starter/](starter/)：最小可运行脚手架。
- [docs/](docs/)：设计理念全文、设计决策归档与试跑记录。
- [examples/cs170/](examples/cs170/)：CS170 试跑样张。

## License

MIT
