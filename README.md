# review-harness

> **One Session, One Chat, One Archive.**
> 把每一次认真学过的 Session，变成可归档、可蒸馏、可复习、可发布的知识资产。

期末周同时复习四门 CS 课的时候，我们踩过一个很典型的坑：花了好几天做了一个巨大的复习产品（DAG、90 个模块、学生模式、开发者模式一应俱全），结果「复习基础设施建设进度条」走得飞快，「脑子里真正会了的东西」几乎没动。

于是我们把它收回来，做成一条极简流水线：

- **学习前**：Master Chat 把「今天学什么、学到什么程度、怎么学」写成一张工单；
- **学习中**：一个 Session 一个独立 AI 对话，低认知损耗的自适应教学（L1–L3 × D1–D4）；
- **学习后**：会话无损归档 `raw/` → 蒸馏知识资产 → 生成并独立审核 **Review Sheet（PDF）** 与 **Interactive Review Page（HTML）**；
- **只有通过独立审核（`NO ERRORS`）和真实浏览器验收的产物才允许发布。**

这套流程已经跑出过 CS61C、EECS 182、CS61B 的复习页（PDF + 网页）和一个 CS70 Review Hub，也用只在 skill 里「见过」这套流程的新 Qoder 会话在 CS170 上做了泛化测试。

## 全景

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

    subgraph L["② 学习 · 一个 Session 一个 Chat"]
        direction LR
        L1["独立教学 Chat<br/>L1–L3 × D1–D4 自适应"]:::learn --> L2["追问 · 自测 · 卡点"]:::learn
    end

    subgraph A["③ 归档 · 无损"]
        A1["raw/&lt;ID&gt;.md<br/>逐字对话 · USER #n 引用"]:::keep
    end

    subgraph D["④ 蒸馏 · 弱模型分块"]
        direction LR
        D1["Map：分块提取<br/>定义 · 定理 · 陷阱 · 卡点"]:::dist --> D2["Reduce：notes00.md<br/>精炼摘要 ≤ ~10K 字符"]:::dist
    end

    subgraph R["⑤ 生产 · 强模型写正文 + 弱模型画图"]
        direction LR
        PDF["Review Sheet（PDF）<br/>outline → sections → TikZ → 组装"]:::prod
        WEB["Interactive Review Page（HTML）<br/>storyboard → webtext → widgets → build"]:::prod
    end

    G1{{"⑥ 独立门禁 verify.py<br/>全部 NO ERRORS ?"}}:::gate
    G2["⑦ 真实浏览器验收<br/>check_page.cjs"]:::gate
    FIX["自动修复<br/>findings → OLD/NEW 改源<br/>重编译 / 重建 → 删旧分片"]:::fix
    PUB["发布 / 归档<br/>deploy/&lt;course&gt;/"]:::pub

    P2 --> L1
    L2 --> A1
    A1 --> D1
    D2 --> PDF
    D2 --> WEB
    PDF --> G1
    WEB --> G1
    G1 -->|"PASS"| G2
    G1 -.->|"FAIL"| FIX
    FIX -.-> G1
    G2 -->|"全项 PASS"| PUB

    style P fill:#fffaf2,stroke:#e0c48a
    style L fill:#f7fafd,stroke:#b9cde2
    style A fill:#f8f9fb,stroke:#c5ced8
    style D fill:#f7fbf7,stroke:#b9d3bd
    style R fill:#fbf8fd,stroke:#cdb9dd
```

默认实现：强 Chat = Gemini 网页版（`web_chat.js`），本地模型 = DeepSeek（`q.js`），调度 Agent = Qoder。三个角色都可以换，见「泛化」。

## 一条命令跑完闭环

`python run_all.py <ID> all` 按下面的顺序跑完整个生产闭环：任一步失败就停，只有退出码为 0 才算全部通过；verify 一旦 FAIL，自动把失败分片的意见交给强 Chat 出 `OLD/NEW` 修复 → 重编译/重建 → 删旧分片 → 重审（默认最多 2 轮额外重审）。中途被杀掉就重跑同一条命令，已完成产物自动跳过。

```mermaid
flowchart TB
    classDef pdf fill:#f6edd9,stroke:#a86f1a,color:#5a3c0c,stroke-width:1.5px
    classDef web fill:#e8eef6,stroke:#1f4e79,color:#14314f,stroke-width:1.5px
    classDef gate fill:#fff4e0,stroke:#c27c0e,color:#6b4400,stroke-width:2px
    classDef fix fill:#fdeeee,stroke:#a83c3c,color:#6b1f1f,stroke-width:1.5px
    classDef qa fill:#eaf1ea,stroke:#3e6b48,color:#23402a,stroke-width:1.5px
    classDef pub fill:#1f4e79,stroke:#14314f,color:#ffffff,stroke-width:2px

    subgraph SP["PDF 半场 · pipe.py"]
        direction LR
        P1["outline"]:::pdf --> P2["sections"]:::pdf --> P3["figs<br/>DeepSeek TikZ"]:::pdf --> P4["assemble<br/>tectonic → S01.pdf"]:::pdf --> P5["audit<br/>≤15.6K 分块"]:::pdf --> P6["fix<br/>OLD/NEW"]:::pdf
    end

    subgraph SW["Web 半场 · pipe.py"]
        direction LR
        W1["story"]:::web --> W2["webtext"]:::web --> W3["widgets<br/>DeepSeek 默认"]:::web --> W4["build<br/>page.html"]:::web --> W5["webaudit"]:::web --> W6["webfix<br/>重新 build"]:::web
    end

    VP{{"verify.py pdf<br/>GATE ?"}}:::gate
    VW{{"verify.py web<br/>GATE ?"}}:::gate
    FP["自动修复（≤2 轮）<br/>findings → 改 tex<br/>tectonic 重编译<br/>删失败分片旧产物"]:::fix
    FW["自动修复（≤2 轮）<br/>findings → 改 S*.out / W*.html<br/>重建<br/>删失败分片旧产物"]:::fix
    QA["check_page.cjs<br/>Times New Roman · MathJax · question-first 揭示<br/>390px 溢出 · PDF 健在 · widget 冒烟"]:::qa
    PUB["deploy_build.py<br/>deploy/&lt;course&gt;/"]:::pub
    DONE(("exit 0<br/>全部门禁通过")):::pub

    P6 --> VP
    VP -->|"PASS"| W1
    VP -.->|"FAIL"| FP
    FP -.-> VP
    W6 --> VW
    VW -->|"PASS"| PUB
    VW -.->|"FAIL"| FW
    FW -.-> VW
    PUB --> QA
    QA -->|"PASS"| DONE

    style SP fill:#fffaf2,stroke:#e0c48a
    style SW fill:#f4f9fd,stroke:#b9cde2
```

```bash
python run_all.py CS170-GRAPH all        # 或 pdf / web 分段；--max-rounds N；--no-deploy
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
    planned --> dispatched: 工单下发到独立教学 Chat
    dispatched --> studied: 学完 · 卡点记入笔记
    studied --> archived: raw/ 逐字落盘 + USER #n
    archived --> distilled: Map 分块 → Reduce 成 notes00.md
    distilled --> published: Review Sheet + 复习页过门禁
    published --> [*]

    note right of archived
        raw/ 冻结：只读不写
    end note
    note right of distilled
        门禁：verify 全部 NO ERRORS
        + check_page 全项 PASS
    end note
```

每次只往前走一步。有教学对话走「归档 → 蒸馏」；没有对话、只有官方材料时跳过前两步，直接写精炼 `notes00.md` 冷启动。

## 泛化：换 Agent、换 Chat、换本地模型

流水线只认**三个角色**，不认厂商。默认配置是作者的环境，但换掉其中任何一个都只改配置或换一个薄适配器，不动 skill 和流水线逻辑。

| 角色 | 干什么 | 默认实现 | 可以换成 |
|---|---|---|---|
| **调度 Agent** | 读 skill、跑脚本、看日志和截图、修版式 | Qoder | Claude Code、Codex CLI、Cursor、Cline、Aider、Gemini CLI……任何能读文件、跑命令、看图的 agent |
| **强 Chat** | 所有要发表的句子 + 结构化阶段（outline / audit / story / webaudit / verify） | Gemini 网页版 + `web_chat.js` | **豆包专家模式**、Claude、ChatGPT、Kimi、DeepSeek 网页版，或任意 API |
| **本地模型** | TikZ 图（默认 DeepSeek）、交互 widget（默认 DeepSeek，可 GLM） | Qoder CLI + `q.js` | 任何 CLI 模型（Claude Code、Codex、Gemini CLI、Ollama……），写个 10 行 wrapper |

### 换强 Chat：写一个发送适配器（以豆包专家模式为例）

所有「chat」调用都走 `pipe.chat()` → `node <WEB_CHAT_JS> send <site> <prompt-file> <out-file> --timeout <min> [--title t | --delete] [--no-model]`。`WEB_CHAT_JS` 指向你的适配器即可，契约只有四条：

- 把 `<prompt-file>` 的内容交给模型，把回复写进 `<out-file>`（UTF-8），stdout 打印一行含 `SAVED` 就算成功；退出码非 0 或没写文件 = 该次失败（`pipe` 会重试或报错）。
- `<site>` 是通道名：`gemini` = 正文/审计通道，`gpt` = 结构化 Markdown 通道（outline / audit / story / webaudit / verify）。默认 `ALLOW_GPT=0` 时 `pipe` 把两者都路由到 `gemini`，并要求回复是 fenced Markdown 源（`unfence()` 自动剥围栏）。**适配器可以无视 site**，固定转发给豆包专家模式；也可以按 site 路由给两个不同模型（比如正文一个、审稿/大纲一个）。
- `--delete`（用完即删会话，保持通道干净）、`--title <t>`（给会话命名）、`--no-model`（用页面默认模型）都可以按需实现或直接忽略；`--timeout <minutes>` 是建议超时。
- 回复只要是纯 Markdown / 纯文本即可。默认 Gemini 实现里的 `clean_reply()` 清洗 UI 标签、`google.com/sorry` 限流识别是 Gemini 专用的；你的适配器遇到验证码/限流就退出非 0 并在 stderr 写清原因。

```js
// my_chat_adapter.js — WEB_CHAT_JS=/abs/path/my_chat_adapter.js python pipe.py CS170-GRAPH outline
// 把 send 转发到你自己的模型：豆包 API，或 Playwright 打开豆包网页选「专家」模式后取回答
const fs = require('fs');
const [, , cmd, site, promptFile, outFile] = process.argv;  // --timeout/--delete/--title/--no-model 可忽略
const prompt = fs.readFileSync(promptFile, 'utf8');
(async () => {
  const reply = await callYourModel(prompt, site);   // 同步 / 异步调用随你
  fs.writeFileSync(outFile, reply, 'utf8');
  console.log('SAVED ' + outFile);
})();
```

- **上限随模型改**：默认值按 Gemini 网页版 ~20K 字符的输入上限做节流——`pipe.py` 顶部的 `MAX_PROMPT = 17500` 与 `split_chunks(..., 15600)`，`verify.py` 的分片也是 15600。新模型上限更小就把这几个数调小；更大可以不动。
- 格式契约（`##` 标题、`OLD:/NEW:`、`### A1.`、`NO ERRORS`）都写在 prompt 里，任何听话的模型都能遵守；只有 fenced Markdown 是 Gemini 的防丢格式，别的模型直接输出也没问题。
- 如果手头只有一个模型，也可以拿它同时当强 Chat 和本地模型（`q.js` 指过去），或者让适配器直接包 CLI / API——流水线不要求一定是网页版。

### 换本地模型：`q.js`

`node q.js <lane> <prompt-file> [workdir]` → stdout 打印答案。默认 lane：`ds` → `QODER_MODEL_DS`（默认 `DeepSeek-Flash`），`glm` → `QODER_MODEL_GLM`（默认 `GLM-5.3-Flash`）；写别的名字会原样当模型 id 传给 CLI。相关环境变量：

| 变量 | 默认 | 作用 |
|---|---|---|
| `QODERCLICN` | `~/.qoder-cn/bin/qoderclicn/qoderclicn.exe` | 换成任意 CLI 可执行文件，或直接重写 `q.js` 这个 10 行 wrapper |
| `QODER_MODEL_DS` / `QODER_MODEL_GLM` | `DeepSeek-Flash` / `GLM-5.3-Flash` | `ds` / `glm` 两条 lane 各用哪个模型 |
| `QODER_TIMEOUT` | `1800000`（毫秒） | 单次调用超时 |
| `WIDGET_MODEL` / `WIDGET_TIMEOUT` | `ds` / `900`（秒） | widget 用哪个 lane；`glm` 时超时或失败自动回退 `ds` |

### 换调度 Agent

Skill 是标准 Agent Skill 目录（`SKILL.md` + `references/` + `assets/` + `scripts/`），里面的命令都是普通 shell / Python / Node，不依赖 Qoder 专有能力。

| Agent | 放哪里 | 备注 |
|---|---|---|
| Qoder | `~/.qoder-cn/skills/review-harness/` | `qoderclicn skills list` 可见 |
| Claude Code | `~/.claude/skills/review-harness/` | 同一套 `SKILL.md` 格式 |
| Codex / Cursor / Cline / Aider / Gemini CLI…… | 项目根 `AGENTS.md`（或对应 rules 文件）里注明「做复习资料 / Session 前先读 `skill/review-harness/SKILL.md`」 | 只要它能读文件、跑命令、看截图 |

- 换 agent 通常只需要改 `q.js` 里那一条 CLI 调用（以及 `QODERCLICN`）。
- `hx.js`（ChatGPT 会话分发/归档）是可选工具：只用官方材料冷启动、或用别的聊天工具时不需要它。

## 里面有什么

| 路径 | 内容 |
|---|---|
| `MANUAL.md` | **说明书**：怎么规划、怎么复习、怎么搭 Harness、怎么用 skill、产品形态长什么样 |
| `skill/review-harness/` | 可安装的 Agent Skill（`SKILL.md` + references + assets + scripts），Qoder / Claude Code / 任何读 `SKILL.md` 的 agent 都能用 |
| `starter/` | 最小可跑脚手架：`pipe.py`（PDF/Web 流水线）、`verify.py`（独立二轮审核）、`run_all.py`（一键闭环）、`deploy_build.py`、`restyle.py`、`hub.css`/`hub.js`、`check_page.cjs`、`wtext.cjs`、`hx.js`、`q.js`、`chunk.py`、`extract_pdf.py`、`templates/`、`configs/` |
| `docs/` | 设计宪法（`LIVING_DESIGN_PHILOSOPHY.md`）、设计决策归档、泛化测试记录（`TESTING.md`） |
| `examples/cs170/` | 泛化测试样张：CS170 Graphs 的 Review Sheet（PDF）+ Interactive Review Page（HTML）+ 浏览器 QA 结果 |

## 实测（以及它改了什么）

一个**只见过这个 skill** 的隔离 Qoder 会话，只拿 CS170 官方材料、全程只用 Gemini，从零做出了 CS170 Graphs 的 4 页 Review Sheet（audit 抓出并修掉 7 处真错 → verify `NO ERRORS`）和 7 节交互网页（4 个 widget、46 beats；webaudit 的 4 条措辞建议全部处理；真实浏览器 QA 含 widget 冒烟全项 PASS）。试跑里被 Google 限流打断过一次、最后为省额度停掉了网页的独立二轮 verify web，但每一处坑都修回了 `skill/` 与 `starter/`：

- ChatGPT 没额度 → 全流程 **Gemini-only**（`ALLOW_GPT=0`，大纲 / 审计 / 分镜 / verify 都由 Gemini 用 fenced Markdown 回答）
- Gemini 输入上限 ~20K → outline/story 硬上限 17.5K 并直接报错，audit / verify 自动按 ≤15.6K 分块（连提示词 < 17.5K）
- 页面改版让选模型正则失效（`Deeper analysisNeon`）→ 自动 `--no-model` 回退
- 发送太密进 `google.com/sorry` → 立刻停手等冷却，不盲目重试、不换 GPT
- 后台被杀留下 `.lock-gemini` → 锁记 PID，死锁自动回收
- GLM 生 widget 太慢 → `widgets` 默认改走 DeepSeek-Flash（`WIDGET_MODEL=glm` 可先试 GLM，超时自动回退）
- Gemini 回复夹带 `Show code` / `Gemini said` → 落盘前清洗
- story 1,400 词目标不现实 → 目标放宽到 ~2,600 词并打印词数 warning；页面自动请求 favicon 404 → data-URI 消除
- 闭环没闭上（verify FAIL 要人接手、widget 不在审计里、QA 不点控件）→ 新增 `run_all.py`（verify 失败自动修→重审→组装→浏览器 QA，默认最多 2 轮，退出码 0 才算过）、`webaudit`/`verify web` 纳入 widget 的渲染文本/控件/规格（`wtext.cjs`）、`check_page.cjs` 的 `widgets_smoke`（拉 range、点按钮不许报错）

过程记录、时间线与样张说明见 `docs/TESTING.md` 与 `examples/cs170/`。

## 三步上手

```bash
# 1. 安装 skill（用户级）
git clone <this-repo> ~/.qoder-cn/skills/review-harness   # 或复制 skill/review-harness 到该目录
qoderclicn skills list                                    # 应能看到 review-harness
#    其他 agent：放进 ~/.claude/skills/ 或在 AGENTS.md / rules 里指向 SKILL.md（见「泛化」）

# 2. 读说明书
#    MANUAL.md：第一章规划，第二章复习，第三章搭 Harness，第四章用 skill，第五章产品形态

# 3. 直接说人话触发
#    「开一个 CS61C 的复习 session」
#    「把这个 ChatGPT 对话归档：https://chatgpt.com/c/...」
#    「把 CS170 的 Graphs 做成 review sheet + 网页版，走审核」
#    或让 agent 直接跑闭环：python run_all.py <ID> all
```

## 产品形态

1. **私人知识资产**（不公开）：`raw/` 原始教学对话、`notes*.md` 蒸馏笔记（带 `USER #n` 引用与理解障碍）、Mastered / Covered / Deepening Backlog。
2. **Review Sheet（PDF）**：双栏、可打印的小抄式复习表；`★` 标出 cheat-sheet 候选，`Pitfall / Why / Example`，TikZ 图；由强模型结构 + Gemini 写正文 + 弱模型画图 + 独立审计。
3. **Interactive Review Page（HTML）**：一条叙事线的滚动学习页；Times New Roman + MathJax SVG；question-first 滚动揭示（再滚 ≥28vh / 手机 24vh 且答案顶部越过视口 62%，只揭示一次）；无库小 widget；390px 无横向溢出、0 JS 错误。
4. **Review Hub（70hub）**：整门课的产品形态——Student Mode（onboarding → 诊断 → 个性化路径 → Work Order → 完成庆祝 → 自适应重规划）+ Developer Mode（DAG / registry / prompts / specs / evidence）+ opt-in 哈希链证据。

## 真实产物

- CS61C：<https://www.ocf.berkeley.edu/~lucashan/cs61c/>
- EECS 182：<https://www.ocf.berkeley.edu/~lucashan/cs182/>
- CS61B：<https://www.ocf.berkeley.edu/~lucashan/cs61b/>
- CS170 泛化测试样张：见 `examples/cs170/`（PDF 过了审核门禁；网页过了 webaudit 与真实浏览器 QA，未做独立 verify web）与 `docs/TESTING.md`

## 质量红线

- 独立二轮审核必须 `NO ERRORS` 才能发布；问题就修，不嘴硬
- 不编造来源；`USER #n` / 官方材料页码可追溯
- 公开版脱敏；私人对话/进度/拓展留在私人层
- 真实浏览器验证（字体、MathJax、question-first 揭示、移动端、0 报错）
- 不回归既有产物；不为了抛光无限迭代

## License

MIT
