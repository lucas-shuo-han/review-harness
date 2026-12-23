# review-harness

**One Session, One Chat, One Archive.** 把每一次认真学过的 Session，变成可归档、可蒸馏、可复习、可发布的知识资产。

review-harness 是一条面向期末复习的资料生产流水线：一个 Session 对应一个独立 AI 教学对话和一份无损归档；归档被蒸馏成精炼笔记，再由强模型写成 **Review Sheet（PDF）** 与 **Interactive Review Page（HTML）**。只有通过独立审稿（`NO ERRORS`）和真实浏览器验收的产物，才允许发布。

它不替你学习，只负责让学过的东西不散掉。

> 它源于一次教训：期末周我们花了好几天搭了一个庞大的复习 Hub（DAG、90 个模块、学生模式、开发者模式一应俱全），结果「基础设施建设」进度飞快，「脑子里真正会了的东西」几乎没动。于是把摊子收成这条只保留必要环节的流水线。

## 产出

| 产物 | 形态 | 要点 |
|---|---|---|
| **Review Sheet** | 双栏 PDF，约 4 页 | 小抄式复习表：定义、定理、`Pitfall / Why / Example`、算好的例子、TikZ 小图；`★` 标出 cheat-sheet 候选 |
| **Interactive Review Page** | 单文件 HTML | 一条叙事线滚到底；Times New Roman + MathJax SVG；question-first 滚动揭示（先给问题，再滚才一块块出答案）；内置无依赖交互控件；390px 无横向溢出、0 JS 报错 |
| **私人知识资产** | `raw/` + `notes` | 原始对话一字不改；笔记带 `USER #n` 引用与卡点记录；Mastered / Covered / Deepening Backlog。不公开 |

再往上是整门课的形态 **Review Hub（70hub）**：Student Mode（诊断 → 个性化路径 → 工单 → 自适应重规划）+ Developer Mode（知识图谱 / registry / prompts / specs）+ opt-in 哈希链证据。这条流水线负责为它生产内容。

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

1. **规划**：Master Chat 写一张 Work Order——学什么、学到什么深度、怎么学。
2. **学习**：一个 Session 一个独立教学对话（讲解深度 L1–L3，掌握目标 D1–D4）。
3. **归档**：对话原文一字不改进 `raw/`，此后只读。
4. **蒸馏**：便宜模型分块读原文，揉成精炼 `notes00.md`（约 10K 字符）。
5. **生产**：强模型定大纲、逐节写正文；弱模型画 TikZ 图、写交互控件；组装成 PDF 与网页。
6. **审稿**：换一个「审稿人」逐条挑错（公式、数字、措辞），修完再审，直到 `NO ERRORS`。
7. **验收**：真实 Chrome 滚完整页、操作每个控件、切 390px 手机宽度，检查字体 / 公式 / 揭示逻辑 / 0 报错。
8. **发布**：全过之后进 `deploy/<course>/`。

默认分工：强 Chat = Gemini 网页版，本地模型 = DeepSeek（GLM 可选），调度 Agent = Qoder。三者均可替换，见「泛化」。

## 一条命令的闭环

`python run_all.py <ID> all` 把生产、审稿、验收串成闭环：任一步失败即停，退出码 0 才代表全部通过。

- 审稿 FAIL 时自动收集失败分片的意见 → 让强 Chat 给出 `OLD/NEW` 修复 → 重编译 / 重建 → 删旧审核产物 → 重审（默认最多再 2 轮）；
- 中途中断可直接重跑同一条命令，已完成产物自动跳过。

```bash
python run_all.py CS170-GRAPH all     # 或 pdf / web 分段；--max-rounds N；--no-deploy
```

```mermaid
flowchart TB
    classDef pdf fill:#f6edd9,stroke:#a86f1a,color:#5a3c0c,stroke-width:1.5px
    classDef web fill:#e8eef6,stroke:#1f4e79,color:#14314f,stroke-width:1.5px
    classDef gate fill:#fff4e0,stroke:#c27c0e,color:#6b4400,stroke-width:2px
    classDef fix fill:#fdeeee,stroke:#a83c3c,color:#6b1f1f,stroke-width:1.5px
    classDef qa fill:#eaf1ea,stroke:#3e6b48,color:#23402a,stroke-width:1.5px
    classDef pub fill:#1f4e79,stroke:#14314f,color:#ffffff,stroke-width:2px

    subgraph SP["PDF 这一半"]
        direction LR
        P1["定大纲<br/>outline"]:::pdf --> P2["逐节写<br/>sections"]:::pdf --> P3["画图<br/>figs"]:::pdf --> P4["排成 PDF<br/>assemble"]:::pdf --> P5["初审<br/>audit"]:::pdf --> P6["修补<br/>fix"]:::pdf
    end

    subgraph SW["网页这一半"]
        direction LR
        W1["写分镜<br/>story"]:::web --> W2["逐节写<br/>webtext"]:::web --> W3["做交互控件<br/>widgets"]:::web --> W4["拼成网页<br/>build"]:::web --> W5["初审<br/>webaudit"]:::web --> W6["修补<br/>webfix"]:::web
    end

    VP{{"二审：PDF 真的没错？<br/>verify.py pdf"}}:::gate
    VW{{"二审：网页真的没错？<br/>verify.py web"}}:::gate
    FP["自动修复（最多再来 2 轮）<br/>问题贴回去改 → 重编译<br/>删掉旧的审核结果 → 重审"]:::fix
    FW["自动修复（最多再来 2 轮）<br/>问题贴回去改 → 重新拼网页<br/>删掉旧的审核结果 → 重审"]:::fix
    QA["浏览器验收<br/>check_page.cjs<br/>字体 · 公式 · 逐块揭示 · 手机宽度 · 控件冒烟"]:::qa
    PUB["组装发布目录<br/>deploy_build.py → deploy/&lt;course&gt;/"]:::pub
    DONE(("退出码 0<br/>全部门禁通过")):::pub

    P6 --> VP
    VP -->|"过了"| W1
    VP -.->|"没过"| FP
    FP -.-> VP
    W6 --> VW
    VW -->|"过了"| PUB
    VW -.->|"没过"| FW
    FW -.-> VW
    PUB --> QA
    QA -->|"全项通过"| DONE

    style SP fill:#fffaf2,stroke:#e0c48a
    style SW fill:#f4f9fd,stroke:#b9cde2
```

## Session 状态机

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
    dispatched --> studied: 学完 · 卡点记入笔记
    studied --> archived: 原文进 raw/ · USER #n 引用
    archived --> distilled: 分块读 → 揉成精炼笔记
    distilled --> published: PDF 与网页过审稿 + 浏览器验收
    published --> [*]

    note right of archived
        raw/ 冻结：只读不写
    end note
    note right of distilled
        门禁：审稿人全部 NO ERRORS
        + check_page 全项通过
    end note
```

每次只前进一步；`raw/` 到 archived 即冻结。有教学对话走「归档 → 蒸馏」；只有官方材料时跳过前两步，直接写精炼 `notes00.md` 冷启动。

## 泛化：换 Agent、换 Chat、换本地模型

流水线只依赖三个**角色**，不绑定厂商。默认实现只是作者的环境；换角色只改配置或写一个薄适配器，`skill/` 与脚本逻辑不动。

| 角色 | 负责 | 默认 | 可换成 |
|---|---|---|---|
| **调度 Agent** | 读 skill、执行脚本、看日志与截图、修版式 | Qoder | Claude Code、Codex CLI、Cursor、Cline、Aider、Gemini CLI……任何能读文件、跑命令、看图的 agent |
| **强 Chat** | 所有发表文字 + 结构化阶段（outline / audit / story / webaudit / verify） | Gemini 网页版 + `web_chat.js` | **豆包专家模式**、Claude、ChatGPT、Kimi、DeepSeek 网页版，或任意 API |
| **本地模型** | TikZ 图、交互控件（widgets） | Qoder CLI + `q.js`（DeepSeek，GLM 可选） | 任何 CLI 模型（Claude Code、Codex、Gemini CLI、Ollama……），写个 10 行 wrapper |

**换强 Chat（以豆包专家模式为例）**：`WEB_CHAT_JS` 指向适配器即可。契约：`send <site> <prompt-file> <out-file> --timeout <min> [--title t | --delete] [--no-model]`——把 prompt 发给模型，回复写入 out 文件，stdout 打印含 `SAVED` 的行。适配器可忽略 `site`（`gemini` = 正文 / 审计通道，`gpt` = 结构化 Markdown 通道），也可按 site 路由到两个模型。完整契约（参数语义、输出格式、上限调整）见 [references/pipeline.md §11](skill/review-harness/references/pipeline.md)。

```js
// my_chat_adapter.js — WEB_CHAT_JS=/abs/path/my_chat_adapter.js python pipe.py CS170-GRAPH outline
const fs = require('fs');
const [, , cmd, site, promptFile, outFile] = process.argv;  // 其余参数可忽略
const prompt = fs.readFileSync(promptFile, 'utf8');
(async () => {
  const reply = await callYourModel(prompt, site);  // 豆包 API；或 Playwright 打开豆包网页选「专家」模式取回答
  fs.writeFileSync(outFile, reply, 'utf8');
  console.log('SAVED ' + outFile);
})();
```

**换本地模型**：`node q.js <lane> <prompt-file> [workdir]` → stdout 输出答案。`ds` / `glm` 两条 lane 走 `QODER_MODEL_DS` / `QODER_MODEL_GLM`（默认 `DeepSeek-Flash` / `GLM-5.3-Flash`），其它 lane 名原样作为模型 id 传给 CLI；`QODERCLICN` 换 CLI 可执行文件，`QODER_TIMEOUT` 设超时。换别的 CLI 重写 `q.js` 即可。

**换调度 Agent**：skill 是标准 Agent Skill 目录（`SKILL.md` + references + assets + scripts），命令均为普通 shell / Python / Node。Qoder 放 `~/.qoder-cn/skills/review-harness/`；Claude Code 放 `~/.claude/skills/review-harness/`；其它 agent 在 `AGENTS.md` 里指向 `SKILL.md` 即可。`hx.js`（ChatGPT 会话分发 / 归档）是可选工具，官方材料冷启动不需要。

注：`MAX_PROMPT = 17500` 与 15600 的分块上限按 Gemini 网页版 ~20K 字符输入上限设定，换模型时按新上限调整。只有一个模型时，也可让它同时充当强 Chat 与本地模型。

## 实测

一个**只见过这份 skill** 的新 Qoder 会话，只拿 CS170 官方材料、全程只用一个 Gemini 网页版账号，从零完成 CS170 Graphs：

| 产物 | 结果 |
|---|---|
| Review Sheet（PDF，4 页） | 初审抓出 7 处真错（有向图源 / 汇、Road Trip best-response 数值、Bellman-Ford 条件等）并修复 → 独立二审 `NO ERRORS` |
| 交互复习页（7 节，4 个控件，46 个逐块段落） | 初审 4 条措辞建议全部处理；浏览器验收全项 PASS：Times New Roman、365 个公式节点、逐块揭示 122/122、1280 / 390 无溢出、控件冒烟 0 报错、JS / console / 坏请求 0。（独立二轮 `verify web` 为省额度中途停止，如实标注） |

试跑暴露的问题都已修回 `skill/` 与 `starter/`：

- ChatGPT 突然无额度 → 全流程 Gemini-only（`ALLOW_GPT=0`，`gpt` 阶段走 Gemini + fenced Markdown）
- Gemini 页面改版导致选模型正则失效（`Deeper analysisNeon`）→ 自动 `--no-model` 回退
- 输入过长被拒 → outline / story 硬上限 17.5K；audit / webaudit / verify 自动按 ≤15.6K 分块
- 触发 `google.com/sorry` 限流 → 立即停手并提示冷却后重跑，不盲目重试
- 后台被杀留下残留锁 → 锁记 PID，死锁自动回收
- GLM 写控件过慢 → widgets 默认 DeepSeek（`WIDGET_MODEL=glm` 可先试，超时回退）
- 回复夹带 UI 标签（`Show code` / `Gemini said`）→ 落盘前清洗
- 闭环缺口（verify FAIL 靠人手修、widget 不在审计内、QA 不操作控件）→ `run_all.py` 自动修复重审、`wtext.cjs` 无头渲染纳入审计、`check_page.cjs` 增加 `widgets_smoke`

完整时间线、性能账本见 [docs/TESTING.md](docs/TESTING.md)，样张见 [examples/cs170/](examples/cs170/)。

## 快速开始

```bash
# 1. 安装 skill（Qoder；其他 agent 见「泛化」）
git clone <this-repo> ~/.qoder-cn/skills/review-harness
qoderclicn skills list                     # 应列出 review-harness

# 2. 读说明书
#    MANUAL.md：规划 / 复习 / 搭 Harness / 用 skill / 产品形态

# 3. 说人话触发
#    「开一个 CS61C 的复习 session」
#    「把这个 ChatGPT 对话归档：https://chatgpt.com/c/...」
#    「把 CS170 的 Graphs 做成 review sheet + 网页版，走审核」
```

依赖（均可替换，详见 [starter/README.md](starter/README.md)）：Python（PyMuPDF、BeautifulSoup）、Node + Playwright / Chromium、tectonic、一个登录好 Gemini 的专用 Chrome（CDP 9222）、Qoder CLI。

## 仓库结构

| 路径 | 内容 |
|---|---|
| `MANUAL.md` | 说明书：怎么规划、怎么复习、怎么搭 Harness、怎么用 skill、产品形态 |
| `skill/review-harness/` | 可安装的 Agent Skill：`SKILL.md` + references + assets + scripts |
| `starter/` | 最小可跑脚手架：`pipe.py`、`verify.py`、`run_all.py`、`deploy_build.py`、`check_page.cjs`、`wtext.cjs`、`q.js`、`hx.js`、模板与设计系统 |
| `docs/` | 设计理念、设计决策归档、试跑记录（`TESTING.md`） |
| `examples/cs170/` | 试跑样张：PDF、HTML、截图、浏览器验收结果 |

## 真实产物

- CS61C：<https://www.ocf.berkeley.edu/~lucashan/cs61c/>
- EECS 182：<https://www.ocf.berkeley.edu/~lucashan/cs182/>
- CS61B：<https://www.ocf.berkeley.edu/~lucashan/cs61b/>
- CS170 试跑样张：[`examples/cs170/`](examples/cs170/)（PDF 过完整门禁；网页过初审与浏览器验收，未做独立 `verify web`）

## 质量红线

- 独立二轮审稿必须 `NO ERRORS` 才发布；有问题就修
- 不编造来源：`USER #n` 与官方材料出处可追溯；公开版脱敏
- 网页必须经过真实浏览器验收（字体、MathJax、question-first 揭示、390px、0 报错）
- 不回归既有产物；不做无休止的抛光

## License

MIT
