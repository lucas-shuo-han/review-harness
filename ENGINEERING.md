# ENGINEERING

工程实现、目录约定、命令契约与替换指南。写给 AI 与工程师；产品故事与设计哲学见 [README.md](README.md)，逐阶段细节见 [skill/review-harness/references/pipeline.md](skill/review-harness/references/pipeline.md) 与 [starter/README.md](starter/README.md)。

## 仓库地图

| 路径 | 作用 |
|---|---|
| `skill/review-harness/` | 可安装 Agent Skill：`SKILL.md`（铁律、流程、路由、泛化）、`references/pipeline.md`（逐阶段契约、§11 适配器契约）、`references/design-decisions.md`、`references/LIVING_DESIGN_PHILOSOPHY.md`、`assets/work-order-template.md`、`scripts/`（`extract_pdf.py`、`check_page.cjs`、`fetch_chat_json.cjs`、`render_chat.cjs`） |
| `starter/` | 最小可跑脚手架（configs 驱动；复制到工作目录使用） |
| `docs/` | 设计决策、设计宪法全文、`TESTING.md`（CS170 试跑时间线 + 性能账本） |
| `examples/cs170/` | 泛化测试样张（PDF / HTML / outline.md / 脱敏 qa.json / 截图） |

## starter 组成

`pipe.py`（PDF + Web 流水线）、`verify.py`（独立二轮审稿 `NO ERRORS` 门禁）、`run_all.py`（一键闭环）、`deploy_build.py` + `restyle.py` + `hub.css`/`hub.js`（组装与 70hub 外观）、`check_page.cjs`（真实浏览器 QA + widget 冒烟）、`wtext.cjs`（widget 无头渲染文本，供审计）、`q.js`（本地模型 lane）、`hx.js`（ChatGPT 分发/归档，可选）、`chunk.py`、`extract_pdf.py`、`templates/`、`configs/*.json`、`routing.json`、`prompts/`。

## Session 配置与状态

- `configs/<ID>.json`：每个 Session 一个，字段见 `starter/configs/example.json`（`id、course、topic、cdesc、tex、pages、secs、L、words、nfig、extra、deploy` 等）。`pipe.py` 自动加载 `configs/*.json` 中带 `id` 的配置。
- `sessions.json` 状态机：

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

- 目录：`work-orders/<ID>.md`、`raw/<ID>.md|json`（只读，永不覆盖）、`work/<ID>/`（`notes*.md`、`tex/`、`web/`、`gem/`）、`work/verify/`、`deploy/<course>/`。

## PDF 阶段：`python pipe.py <ID> outline sections figs assemble audit fix`

| 阶段 | 做什么 | 谁来做 | 产物 |
|---|---|---|---|
| `outline` | 合并 `notes0?.md` → `notes_all.md`；生成大纲（≤~1,100 词；`MAX_PROMPT=17500`，超限报错） | 强 Chat（`chat('gpt', …)` → 默认 Gemini，要求 `~~~markdown`，`unfence()` 自动剥） | `outline.md` |
| `sections` | 逐节写 LaTeX（` ```latex ` 块 + `END OF SECTION`） | 强 Chat（`gemini` 通道） | `gem/<L><k>.out.md` |
| `figs` | 按 `## Diagram plan` 画 TikZ（`D\d+`） | 本地模型 `q.js ds`（`DeepSeek-Flash`） | `tex/figs/D*.tex` |
| `assemble` | 拼 `S01.tex` + `tectonic` 编译 | 脚本 | `tex/S01.pdf` |
| `audit` | 正文 + 图，按 ≤15.6K 分块审稿；输出 `### A1.` / `### B1.` / `### F1.`；无错写 `NO ERRORS` | 强 Chat（`gpt` → Gemini） | `audit_p<k>.md`、`audit.md` |
| `fix` | 按 `OLD: / NEW:` 对在源文件唯一命中替换 | 强 Chat（`gemini`） | 更新 `tex/*.tex`，重编译 |

## Web 阶段：`python pipe.py <ID> story webtext widgets build webaudit webfix`

| 阶段 | 做什么 | 谁来做 | 产物 |
|---|---|---|---|
| `story` | 分镜（narrative spine、section storyboard、widget 规格、guardrails；目标 ≤~2,600 词，>2800 warning） | 强 Chat（`gpt` → Gemini） | `web/story.md` |
| `webtext` | 逐节写 HTML 片段（header + spine + 本节分镜 + widget spec + guardrails） | 强 Chat（`gemini`） | `web/gem/S<k>.out.md` |
| `widgets` | 按 `W<k>.spec.md` 生成无库交互控件（并发 3；`WIDGET_MODEL` 默认 `ds`；`glm` 超 `WIDGET_TIMEOUT` 900s 或失败回退 `ds`） | `q.js ds` | `web/widgets/W<k>.html` |
| `build` | 用 `templates/build.py` 拼 `page.html` | 脚本 | `web/page.html` |
| `webaudit` | 各节 HTML + 每个 widget 的渲染可见文本、控件清单与 spec（`wtext.cjs`，不含 JS 源码），按 ≤15.6K 分块 | 强 Chat（`gpt` → Gemini） | `web/audit<k>.md`、`web/audit.md` |
| `webfix` | `OLD/NEW` 应用到 `S*.out.md` + `W<k>.html`，再 `build` | 强 Chat（`gemini`）+ 脚本 | 更新页面 |

## 二轮审稿与一键闭环（`verify.py` / `run_all.py`）

```bash
python verify.py pdf <key> work/<ID>/tex/<tex>.tex --figs work/<ID>/tex/figs --topic "<topic>"
python verify.py web <key> <ID> <n_sections> --topic "<topic>"
python run_all.py <ID> [all|pdf|web] [--max-rounds 2] [--no-deploy]
```

- 门禁：`work/verify/<key>.*.audit.md` 全部含 `NO ERRORS` → 打印 `GATE PASS`，退出码 0；否则 `GATE FAIL`。
- `verify.py` 分片 ≤15.6K（整条 prompt < 17.5K）；`TAG` 可换分片后缀；改了源文件要先删失败分片的旧产物 `work/verify/<key>.<i>*`（`run_all.py` 自动做）。
- `run_all.py`：按序跑阶段 → `verify` → 失败时收集失败分片里的 `### A/B` 条目 → `vfix<r>_` OLD/NEW 修复 → 重编译 / 重建 → 删失败分片旧产物 → 重审（默认最多再 2 轮）→ `deploy_build.py` → `check_page.cjs`；`--no-deploy` 跳过最后两步；退出码 0 才算全过。所有已完成产物被 `pipe.chat()` 缓存跳过，可断点续跑。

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

## 泛化与替换（契约）

### 流水线续跑

首次升级后，无 `.cache` 凭证的旧产物会重新生成，可能消耗模型额度。删除某个输出旁的 `.cache` 即可强制刷新该项。图和控件的凭证分别在 `ds_figs.log.cache` 和 `widgets/log<k>.txt.cache`。提示词、实际站点、回复格式、适配器脚本或本地模型配置变更会触发对应请求重发。图和控件还会检查规格与必需文件。

相同输入下，大纲、分镜、章节、组装后的 TeX、图和控件保留人工修改及自动修订。输入变化需要替换时，上一版保存在同名文件加 `.previous` 的副本中，仅保留最近一次。审稿结论和修复建议还须与缓存的原始回复一致，改写后会重新请求。

### 适配器

- **强 Chat**：`WEB_CHAT_JS` 指向适配器，`node <adapter> send <site> <prompt-file> <out-file> --timeout <min> [--title t | --delete] [--no-model]` → 回复写入 `<out-file>`，stdout 打印含 `SAVED` 的行。`site`：`gemini` = 正文 / 审计通道；`gpt` = 结构化 Markdown 通道（`ALLOW_GPT` 默认 0 时 `pipe` 把两者都路由到 `gemini`，并在 prompt 后要求 `~~~markdown` 围栏，`unfence()` 自动剥）。完整契约：`skill/review-harness/references/pipeline.md` §11。
- **本地模型**：`node q.js <lane> <prompt-file> [workdir]` → stdout 输出答案。env：`QODERCLICN`（CLI 可执行文件，默认 `~/.qoder-cn/bin/qoderclicn/qoderclicn.exe`）、`QODER_MODEL_DS`（默认 `DeepSeek-Flash`）、`QODER_MODEL_GLM`（默认 `GLM-5.3-Flash`；其它 lane 名原样作为模型 id 透传）、`QODER_TIMEOUT`（ms，默认 1800000）、`WIDGET_MODEL`（默认 `ds`）、`WIDGET_TIMEOUT`（s，默认 900）。
- **调度 Agent**：任何能读文件、跑命令、看截图的 agent。Qoder 放 `~/.qoder-cn/skills/review-harness/`；Claude Code 放 `~/.claude/skills/review-harness/`；其它在 `AGENTS.md`（或 rules）里指向 `SKILL.md`。`hx.js` 仅归档 ChatGPT 会话时需要。
- **输入上限**：`MAX_PROMPT = 17500`、`split_chunks(..., 15600)`、`verify.py` 分片 15600（按 Gemini 网页版 ~20K 字符上限设；换模型可调）。`notes00.md ≤ ~10K 字符`、`outline.md ≤ ~1,100 词`、`story.md ≤ ~2,600 词`。

## 环境与容错

- 依赖：Python 3（PyMuPDF、beautifulsoup4）；Node + Playwright/Chromium（`PLAYWRIGHT_PATH`、`CHROME_EXE`）；tectonic（`TECTONIC`、`TECTONIC_CACHE_DIR`）；专用 Chrome CDP 9222（已登录 gemini.google.com；`hx.js` 另需 chatgpt.com）；Qoder CLI（`QODERCLICN`）。
- 限流：日志出现 `google.com/sorry` → `pipe.chat()` 立刻抛 rate-limited 错误；等 30–60+ 分钟重跑同一条命令（已完成产物跳过），不要循环重试。
- 锁：`.lock-<site>` 目录记 PID，死 PID 自动回收；`stale lock ... reclaiming`。
- 选择器回退：日志匹配 `no model picker|no menu item|no effort slider|effort is` → 自动加 `--no-model` 重发（最多 8 次）。Gemini 网页版现在只有输入文字后才会出现 picker 按钮（`Open mode picker, currently Neon`），需要选模型时应先填输入框或直接用 `--no-model`。
- 清洗：`clean_reply()` 去掉 `Show code` / `Gemini said`；`unfence()` 剥 `~~~markdown` 围栏。
- 超时 / 长跑：按阶段分次运行（PDF / verify / Web），单条后台命令别跑过 1 小时；被杀后重跑同一命令即可续跑。Qoder 403 → `Qoder quota (403)`。
- 其他：`pipe.chat()` 对已存在且非空的 `out` 直接复用、不重发；`ALLOW_GPT` 默认 `0`，`gpt` 阶段改走 Gemini（fenced Markdown）。

## QA 检查项（`check_page.cjs`）

Times New Roman 字体、`mjx-container` > 0 且无残留 `$`、`.beat` ≥ 3、桌面 1280 与手机 390 无横向溢出、question-first 初始 0 揭示 → 滚到底全部揭示并逐块出现、`widgets_smoke`（只取顶层 `.widget`：range 拉到 min/mid/max、点按钮，不抛错且应重渲染）、`js_errors`/`pageerror`/`badResponses` = 0、无占位符、PDF 存在；`--shots` 输出截图，`--json` 输出 `qa.json`。`wtext.cjs` 无头渲染各 widget 的初始可见文本 + 控件清单，供 `webaudit` / `verify.py web` 审计（JS 源码不发模型）。

## 已知行为 / 坑

- `widgets` 默认 `WIDGET_MODEL=ds`（GLM 实测慢且可能无输出）；`WIDGET_MODEL=glm` 先试 GLM，超时或失败自动回退 `ds`。
- `story.md` 超过 ~2,800 词会打印 warning；它会被塞进每条 webtext prompt，总 prompt 必须 < 17.5K。
- `audit` / `webaudit` 的输出是 `### A1.`（确定错误）/ `### B1.`（值得修正）/ `### F1.`（图）；无错必须精确写 `NO ERRORS`。
- 失败分片里没有结构化条目（拒答 / 格式坏）时 `run_all.py` 停止并提示手工检查；删掉该分片旧产物再跑。
- 测试记录与性能账本：`docs/TESTING.md`（CS170 试跑 27 次 Gemini 调用 / ~209K 输入 / ~87K 输出；本地时间主要在 widgets ~47 分钟、TikZ ~6 分钟；确定性步骤 <30 s）。
