# Pipeline：raw 对话 / 官方材料 → 知识资产 → 复习 PDF/HTML → 审核 → 组装 → 发布

**推荐用法**：把仓库的 `starter/` 复制到你的工作目录，在 `configs/<ID>.json` 注册每个 Session；脚本按自身位置定位，模板在 `templates/`，不需要改代码。

```
<workdir>/
  pipe.py  verify.py  run_all.py  deploy_build.py  restyle.py  hx.js  chunk.py  q.js  extract_pdf.py  check_page.cjs  wtext.cjs
  hub.css  hub.js  vcode.py
  templates/（preamble.tex sheet_base.tex ds_figs.txt web_header.md build.py widget_prompt.txt LIVING_DESIGN_PHILOSOPHY.md）
  configs/<ID>.json      sessions.json      routing.json
  prompts/map.md         work-orders/       raw/       work/<ID>/       deploy/<course>/
```

> 若沿用桌面上原有的个人 `review-harness/` 项目：它的配置在 `pipe.py` 的 `CFG` 字典、审核在 `verify.py` 的 `SRC` 表、组装在 `deploy_build.py` 的 `P` 列表。**新项目请用 starter 的 configs 方式**。

环境变量（可选）：`WEB_CHAT_JS`（强 Chat 发送适配器路径，默认 `~/.qoder-cn/skills/chat/web_chat.js` → `~/.claude/...` → `~/.Codex/...`；换 Chat 见 §11）、`TECTONIC`（默认 `D:/miniconda/Library/bin/tectonic.exe` 若存在，否则 `tectonic`）、`TECTONIC_CACHE_DIR`、`SITE=gemini`、`TAG`、`QODERCLICN`（本地模型 CLI 可执行文件，默认 `~/.qoder-cn/bin/qoderclicn/qoderclicn.exe`）、`QODER_MODEL_DS` / `QODER_MODEL_GLM`（`ds` / `glm` lane 的模型 id，默认 `DeepSeek-Flash` / `GLM-5.3-Flash`；其它 lane 名原样传给 CLI）、`QODER_TIMEOUT`（毫秒，单次本地模型超时，默认 30 分钟）、`WIDGET_MODEL`（默认 `ds`，直接用 DeepSeek-Flash 生 widget；设 `glm` 先试 GLM-5.3-Flash）、`WIDGET_TIMEOUT`（秒，GLM widget 超时，默认 900）、`MAX_PROMPT` 固定 17500。**默认只用 Gemini**：`ALLOW_GPT` 默认 0，`pipe.py` / `verify.py` 不会调用 ChatGPT；`gpt` 阶段自动改走 Gemini（fenced Markdown，自动去围栏）。只有用户明确说 ChatGPT 可用时才设 `ALLOW_GPT=1`。

Bohrium 模型网关（可选替代强 Chat 与本地 CLI）：把 `WEB_CHAT_JS` 指向 `starter/bohrium_chat.js` 的绝对路径即可让强 Chat 与 audits 走 Bohrium OpenAI 兼容接口；设 `QODER_BACKEND=bohrium` 则 `q.js` 的 widget / figure lanes 改走 Bohrium（不设时 Qoder CLI 默认行为不变）。相关变量：`BOHRIUM_API_KEY`（回退读取环境变量 `API_KEY`，切勿写入文件或提交仓库）、`BOHRIUM_BASE_URL`（默认 `https://open.bohrium.com/openapi/model-gateway/v1`）、`BOHRIUM_MODEL`（默认 `deepseek-v4.1-flash`）、`BOHRIUM_MODEL_GEMINI` / `BOHRIUM_MODEL_GPT`、`BOHRIUM_MODEL_DS` / `BOHRIUM_MODEL_GLM`、`BOHRIUM_MAX_TOKENS`（默认省略 `max_tokens` 与 `temperature`）。示例：`$env:WEB_CHAT_JS="D:/repo/starter/bohrium_chat.js"; $env:QODER_BACKEND="bohrium"`（Bash 用 `export WEB_CHAT_JS=/abs/starter/bohrium_chat.js QODER_BACKEND=bohrium`）。`pipe.py` 的 `MAX_PROMPT = 17500` 与 15600 分块上限仍保留，对该网关安全保守。

---

## 0. 准备（一次）

- 专用 Chrome 以 `--remote-debugging-port=9222` 运行并已登录 chatgpt.com 与 gemini.google.com（`web_chat.js`、`hx.js`、`fetch_chat_json.cjs` 都连它）。
- `web_chat.js` 发送器（`~/.qoder-cn/skills/chat/web_chat.js`，可用 `WEB_CHAT_JS` 换成任意适配器）支持：`check [gpt|gemini]`、`send <gpt|gemini> <prompt> <out> [--timeout N] [--no-model] [--title t] [--delete]`。这是**默认的强 Chat 适配器**（Gemini 网页版）——换豆包专家模式 / Claude / API 只需换 `WEB_CHAT_JS`（契约见 §11）。
- **省访问规则**：`check` 整个任务最多做一次（只查要用的站）；`out` 已有内容时 `pipe.chat()` 会跳过不重发；Gemini 若报 `no model picker` / `no menu item` / `no effort slider` 就加 `--no-model` 重发（`pipe.chat()` 自动回退）；Gemini 输入上限 ~20K 字符 → `pipe.py` 对超过 17.5K 的 outline/story prompt 直接报错，对 audit/webaudit 按 ≤15.6K 自动分块（连提示词仍 < 17.5K 硬上限），`verify.py` 分片 ≤15.6K；日志出现 `google.com/sorry` 即被 Google 限流/人机验证，停手等 30–60 分钟再续跑（`pipe.chat()` 会直接抛限流错，不会盲目重试）。
- Python：PyMuPDF（`fitz`）、beautifulsoup4；Node：Playwright 或 puppeteer + 一个 Chromium 可执行文件（给 `check_page.cjs` 的 `CHROME_EXE`）；tectonic；Qoder CLI（`qoderclicn`，`q.js` 用 `-p -m DeepSeek-Flash|GLM-5.3-Flash --no-session-persistence --permission-mode bypass_permissions -w <wd>`，超时 30 分钟）。Qoder CLI 是**默认的本地模型实现**：`QODERCLICN` / `QODER_MODEL_DS` / `QODER_MODEL_GLM` 可换模型，或把 `q.js` 重写成任意 CLI 的 wrapper（见 §11）。

## 1. 归档（hx.js；有教学对话时）

```bash
node hx.js status
node hx.js add <ID> "<topic>"          # -> sessions.json, status=planned
node hx.js dispatch <ID>               # 新建对话、贴入 work-orders/<ID>.md、发送、PATCH 标题 "[ID] topic"
node hx.js link <ID> <chat_url>        # 关联已存在对话
node hx.js archive <ID>                # -> raw/<ID>.json + raw/<ID>.md
node hx.js archive all
```

- 通过 `%LOCALAPPDATA%\GeminiBridge\mcp\node_modules\playwright` 连 CDP 9222。
- `archive` 取 `/api/auth/session` 的 accessToken 调 `/backend-api/conversation/<id>`（429 自动等 15s 重试 5 次），从 `current_node → parent` 还原当前分支，渲染 USER/AI 轮次。
- 新归档 md 比已有文件短 >200 字节（分支变化）时，旧文件改名 `<ID>.<timestamp>.md/.json` 保留，不覆盖。
- 未登记的单条对话：`node <skill>/scripts/fetch_chat_json.cjs <cid> out.json` → `node <skill>/scripts/render_chat.cjs out.json out.md`。

## 2. 材料蒸馏（得到 `work/<ID>/notes0?.md`；outline 自动合并为 `notes_all.md`）

### 2a. 有 raw 对话：Map（弱模型）

```bash
python chunk.py <ID> "<session label>"     # 需要 configs/<ID>.json 已有该 ID
# -> work/<ID>/chunk00.md ... work/<ID>/p00.txt ...
node q.js ds work/<ID>/p00.txt "<abs work dir>" > work/<ID>/log00.txt &
```

- `chunk.py` 按 `^## USER #` 切分 `raw/<ID>.md`，每块 ~27,000 字符。
- `p0k.txt` 要求：英文 Markdown、≤1500 词、只写块内内容、不发明、公式 `$...$`、中文译英、保留官方引用；四节：`## Knowledge points`、`## Student confusions & corrections`（引 `USER #n`）、`## Worked examples`、`## Intuitions worth keeping`。
- 所有 `notes0k.md` 由 outline 阶段自动合并成 `work/<ID>/notes_all.md`（glob `notes0?.md`，最多 10 块）作为输入。

### 2b. 无 raw 对话（官方材料冷启动）：材料蒸馏

```bash
python <skill>/scripts/extract_pdf.py <source_dir> work/<ID>/src_txt
```

- 输出 `src_txt/<name>.txt`，每页带 `===== PAGE N =====`；保留目录结构（`lec__*.txt`、`pdf__*.txt`）。
- 文字抽取读不出的图/表格/图题：`python -c "import fitz; d=fitz.open(p); d[i].get_pixmap(dpi=110).save('x.png')"`，再读图（必要时 `PIL.Image.crop(...).resize(...)` 放大）。
- 自己精读（快模型可辅助分块提取，但数字/定理要人工核对原文）后写 `work/<ID>/notes00.md`（若拆多块用 notes01.md …；outline 会自动合并成 `notes_all.md`）。**必须精炼：≤ ~10K 字符（~1,500 词）**——outline 会把它整段发给 Gemini（17500 字符上限，超了直接报错）；详细长版另存 `notes_full.md` 备查：
  - 考纲范围（来自 index / schedule / policies）；**官方写明的**考试规则（没写的不要编造，如 cheat sheet / calculator 规则未提就不写）；
  - 每个主题：定义 / 定理 / 算法 / 复杂度 / 证明梗概；
  - worked numeric examples（逐步数字与最终答案，自己重算核对）；
  - 常见坑（Pitfall）；
  - 每条标出处（Lec 5 / Disc 3 / HW 4 / policies）。

## 3. 注册 Session：`configs/<ID>.json`

复制 `configs/example.json` 修改。字段：

| 字段 | 含义 |
|---|---|
| `id` | Session ID（如 `CS170-GRAPH`），对应 `work/<ID>/` |
| `course` | 课程简称（如 `CS170`，用于标题） |
| `cdesc` | 课程完整描述（如 `CS170, UC Berkeley, Fall 2026`） |
| `topic` | 主题（小写，进提示词，如 `graphs`） |
| `name` | 主题名（如 `Graphs`） |
| `sub` | 网页副标题一句话 |
| `L` | section 字母前缀（如 `G`） |
| `tex` | LaTeX 文件名（如 `S01`） |
| `pages` / `words` | PDF 目标页数 / 总词数 |
| `secs` | PDF section 范围（如 `"5-6"`） |
| `nfig` | TikZ 图数量上限 |
| `wsecs` / `wwords` | Web section 范围 / 总词数 |
| `nw` | widget 数量上限 |
| `story` | 叙事主线一句话 |
| `extra` | 必写：薄弱点（每个配 worked example）、官方范围与约定、排除内容 |
| `deploy` | `{course, slug, title, page, pdf}` 给 `deploy_build.py` 用 |

## 4. PDF 阶段（`python pipe.py <ID> outline sections figs assemble audit fix`）

| 阶段 | 执行者 | 输入→输出 | 要点 |
|---|---|---|---|
| `outline` | Gemini（`chat('gpt', …)` 自动改走 Gemini，```markdown 源） | `work/<ID>/notes0?.md`（自动合并 `notes_all.md`）→ `outline_prompt.md`（≤17.5K 字符，超了报错）→ `outline.md` | 按真实课程/考试结构；双栏 10pt ≤pages 页；`## <L>1. Title` / `### <L>1.1 ★ name`；`## Diagram plan`（D1..）；`## Coverage gaps`；只输出 Markdown；**outline 本身 ≤ ~1,100 词**（story 阶段会把它发给 Gemini） |
| `sections` | Gemini | `outline.md` 每节 → `gem/<k>.md` → `<k>.out.md` | 一个 ```latex 代码块（`\section{...}`、`itemize`、`\item[\textbf{Lk.1}]`、星标 `$^\star$`），结尾 `END OF SECTION`；栏宽仅 8.4cm 要断行；图位置 `%FIG: Dk`；`\textit{Pitfall:}` / `Why:` / `Example:`；不提 chat/USER #n |
| `figs` | Qoder DeepSeek | `ds_figs.txt` → `tex/figs/Dk.tex` | 用 `templates/preamble.tex` 与 `templates/ds_figs.txt`；要求检查每个数字/公式，渲染 PNG 看标签无重叠 |
| `assemble` | 脚本 | `templates/sheet_base.tex` + 各节 → `tex/<tex>.tex` | 把 `%FIG: Dk` 换成 `\begin{center}\input{figs/Dk}\end{center}`；`%%TITLE%%` 替换为 `<course> Final Review — <name>`；自动修 Unicode 标点 |
| `tex`（assemble 内） | 脚本 | tectonic → `tex/<tex>.pdf` + `pg*.png` | `compile_tex`；检查页数 |
| `audit` | Gemini（```markdown 源） | `tex/<tex>.tex` 正文 + 图 → 自动按 ≤15.6K 字符分块 → `audit_p<k>.md` → `audit<k>.md` → 合并 `audit.md` | 逐公式/推导/符号/数值/表/图；`## A. Definitely wrong` / `## B. Imprecise, worth fixing` / `## F. Figures`；每条 Source（逐字单行）/Why/Corrected；无错写 `NO ERRORS`；其他分块未展示，不报缺失引用 |
| `fix` | Gemini | `audit.md` + 源 → `gem/fix*.md` → `.out.md` | 每 8 条一组；```text 块内 `OLD:` / `NEW:` 对（OLD 逐字唯一），结尾 `DONE-DONE`；只在恰好命中一次时替换；打印 applied x/y；重编译 |

PDF 检查：`work/<ID>/tex/pg*.png` 逐页看图（无空页/溢出/缺字）。

## 5. Web 阶段（`python pipe.py <ID> story webtext widgets build webaudit webfix`）

| 阶段 | 执行者 | 输入→输出 | 要点 |
|---|---|---|---|
| `story` | Gemini（```markdown 源） | `outline.md` + `templates/design_rules.md`（设计规则摘要）→ `web/story_p.md`（≤17.5K 字符）→ `web/story.md` | 只输出分镜（≤ ~2,600 词，要容纳 spine + 每节分镜 + 完整 widget 规格）：`## 1. Narrative spine`（5–8 句）、`## 2. Section storyboard`（`### S1. Title`：开场问题/关键结论/要点与 pitfalls/自测题+答案/词数/widget）、`## 3. Widgets`（`### W1.` 给小型编码模型的完整规格：控件、公式、绘制、初始状态、数值验收用例、720px 宽 ×≤360px 高、无库）、`## 4. Guardrails` |
| `webtext` | Gemini | `web/gem/S<k>.md` → `S<k>.out.md`（```html 代码块） | 复用 `templates/web_header.md` 的文章头规则（`pipe.py` 替换课程/主题）；代码与位串放 `<code>`（转义），TeX 内 `\lt`/`\gt`；表格 ≤4 列短列；widget 引导句只提规格里有的控件 |
| `widgets` | Qoder DeepSeek（默认；`WIDGET_MODEL=glm` 则先试 GLM，慢/超时回退 DS） | `web/widgets/<k>.spec.md` + `p<k>.txt` → `W<k>.html` | 模板 `templates/widget_prompt.txt`；并发 3；文本极简；720px 与 343px 无标签重叠；核对数值验收用例；默认 `ds`；设 `WIDGET_MODEL=glm` 时单次超 `WIDGET_TIMEOUT`（默认 900s）或失败自动用 `q.js ds` 重试 |
| `build` | 脚本 | `templates/build.py` 改标题/副标题/section 数 → `web/build.py` → `web/page.html` | 把 `gem/S*.out.md` 与 `widgets/W*.html` 组装成完整页面（Times New Roman、MathJax SVG、details.check 揭示规则） |
| `webaudit` | Gemini（```markdown 源） | 全部 HTML 文本 + **widget 的渲染文本/控件/规格** → 自动按 ≤15.6K 字符分块 → `web/audit_p<k>.md` → `web/audit<k>.md` → 合并 `web/audit.md` | 审计每公式/推导/符号/数值/自测答案，以及每个 widget 的标签、显示数字、初始状态、控件与 spec 数值验收用例是否一致（widget JS 源码不交给审计；用 `wtext.cjs` 无头渲染取初始可见文本与控件清单）；格式同 PDF |
| `webfix` | Gemini | OLD/NEW 对修 `web/gem/S*.out.md`（和 `web/widgets/W*.html`）后重建 | 同 PDF `_fix` |

## 6. 二轮独立审核（NO ERRORS 门禁）

```bash
python verify.py pdf <key> work/<ID>/tex/<tex>.tex --figs work/<ID>/tex/figs --topic "<course topic>"
python verify.py web <key> <ID> <n_sections> --topic "<course topic>"
# 例：python verify.py pdf CS170-GRAPH-PDF work/CS170-GRAPH/tex/S01.tex --figs work/CS170-GRAPH/tex/figs --topic "CS170 graphs"
```

- 环境变量：`SITE=gemini`（默认，也是唯一选项；`ALLOW_GPT=1` 才允许 `gpt`）；`TAG` 输出后缀。
- 审核规则：只报「确实错误或会误导考试」的陈述/公式/数字/代码/图内容；重新推导数值例子；不报缺少 caveat、风格、常规课程简化；每条 `### A1. item/section — title` + Source（逐字单行）/Why/Corrected；**无错误时必须精确回答 `NO ERRORS`**。
- 分片：Gemini ≤15,600 字符/片（连同提示词仍 < 17.5K 硬上限；模型上限 ~20K）；GPT ≤40,000。结果写 `work/verify/<key>[.<i>][TAG].audit.md` 与合并版 `<key>[TAG].audit.md`；最后打印 `GATE PASS/FAIL`。
- 不是 `NO ERRORS` 的问题：A 类（确定错误）必须修并重跑该片；修的时候优先 `pipe.py fix` 或直接最小编辑，再 `python verify.py ...` 用 `TAG` 区分重审产物；改完要先删掉该片旧的 `work/verify/<key>.<i>[...].audit.md`（`pipe.chat()` 见到已有输出会直接跳过），再重跑。

## 6b. 一键闭环（run_all.py）

```bash
python run_all.py <ID> pdf          # PDF 半场：outline..fix → verify
python run_all.py <ID> web          # Web 半场：story..webfix → verify → deploy_build → check_page
python run_all.py <ID> all          # 全流程（默认）
# 选项：--max-rounds N（verify 失败后自动修复重审的轮数，默认 2）；--no-deploy（跳过 deploy/QA）
```

- 按顺序执行各阶段；每步已有产物自动跳过（`pipe.chat` 缓存），中途被杀后重跑同一命令即可续跑。
- `verify` 返回 FAIL 时，`run_all.py` 收集失败分片的 `### A/B` 条目 → 交给 Gemini 出 OLD/NEW 修复（`gem/vfix<r>_*.md`）→ 改源（PDF：tex；Web：`S*.out.md` + `W*.html`）/重编译或重建 → 删掉失败分片旧产物 → 重审；最多 `--max-rounds` 轮，仍失败则以非 0 退出并列出失败分片（若失败分片里没有结构化条目，如拒答，则停止并提示删掉该分片产物再跑）。
- web 通过后自动 `deploy_build.py` → `check_page.cjs`（截图 `shots/<slug>/`，结果 `work/<ID>/qa.json`）；QA 失败同样非 0 退出。
- 退出码 0 只在 `GATE PASS`（且 QA PASS）时出现。

## 7. 组装（deploy_build.py）

- 读取 `configs/*.json` 中带 `deploy` 块的条目：
  - 生成 `deploy/<course>/<slug>.html`：去掉 `Final Review — S0x ` 编号；副标题后插 `Download PDF · All topics` 链接；加 MathJax 宽公式样式；`restyle.convert` 转成 `hub.css`/`hub.js` 外观（beats 逐块、question-first、滚动揭示），并打印 `TEXT SAME/DIFFERS`、beats 数、残留 S0x 编号；
  - 复制 PDF 为 `deploy/<course>/<course>-<slug>.pdf`；
  - 生成 `deploy/<course>/index.html` 与 `.htaccess`（`Require all granted`）；
  - 可选 `configs/_deploy_extras.json` 追加其他文件（如 `practice.html`）。
- 复制 `hub.css`/`hub.js` 由 `deploy_build.py` 自己完成（如缺失会报错；确认 starter 里有）。

## 8. 真实浏览器 QA（check_page.cjs）

```bash
node check_page.cjs deploy/<course>/<slug>.html --pdf deploy/<course>/<course>-<slug>.pdf --shots shots/ --json qa.json
```

- 检查：实际渲染字体（Times New Roman）、MathJax（`mjx-container` > 0 且无残留 `$...$`）、`.beat` ≥ 3、桌面 1280 与手机 390 无横向溢出、question-first 初始 0 个 `.ans.shown`/`.in-el.on`、滚到底全部揭示、**widget 冒烟**（逐个 `.widget` 把 range 控件拉到 min/mid/max、点按钮，不能抛错且应重渲染，`widgets_smoke`）、`js_errors`/`pageerror`/`badResponses` 为 0、无占位符、PDF 存在且大小合理。
- 依赖 Playwright（默认 `%LOCALAPPDATA%/GeminiBridge/mcp/node_modules/playwright`）与 Chromium（`CHROME_EXE` 环境变量或默认 `D:/devcache/ms-playwright/chromium-1248/chrome-win64/chrome.exe`）；按本机修改即可。
- 人工看 `shots/` 截图：60px 目检纸色/accent/密度/无重叠。

## 9. 发布（门禁通过后）

```bash
scp -o BatchMode=yes -r deploy/<course> <user>@ssh.ocf.berkeley.edu:public_html/
ssh -o BatchMode=yes <user>@ssh.ocf.berkeley.edu 'chmod -R a+rX public_html/<course>'
curl -s -o /dev/null -w "%{http_code} live\n" https://www.ocf.berkeley.edu/~<user>/<course>/index.html
```

- 没有用户明确授权不发布；本地验证通过、不 push GitHub 是测试默认约定。

## 10. 已知坑与约定

- **Gemini 模型选择失败**（`no model picker` / `no menu item /Neon/` / `no effort slider`）：Gemini 页面改版时会出现；典型症状是菜单项文本粘连成 `Deeper analysisNeon` 导致旧 `picks: [/\bNeon\b/]` 匹配失败。`pipe.chat()` 遇到这些报错会自动加 `--no-model` 重发（直接用页面当前模式）；也可以用 `WEB_CHAT_JS` 指向一份把 picks 改成 `[/Neon/]` 的 `web_chat.js` 副本（不必改全局那份）。
- **Google 限流（`google.com/sorry`）**：发送过于密集时 `web_chat.js` 返回 `NOT_READY https://www.google.com/sorry/index?...`，重试只会更糟。`pipe.chat()` 看到 `/sorry/` 会立刻抛 `Gemini is rate-limited by Google ...` 并建议等 30–60+ 分钟后重跑同一条命令（已完成产物会自动跳过）；不要换 GPT。
- **残留锁 `.lock-gemini`**：后台/子进程被强杀会留下锁目录，旧版会让下次运行干等 90 分钟。现在锁目录里写有 PID，下次运行发现 PID 已死会自动回收（并打印 `stale lock ... reclaiming`）；仍可在确认无进程运行时手动删除 `.lock-*`。
- **Gemini UI 标签污染**：复制出来的回复偶发夹带 `Show code` / `Gemini said` 两行，`pipe.chat()` 会先清掉再落盘（`verify` 的 chunk 里曾出现过 `Gemini said` 紧贴 `NO ERRORS`）。
- **widget 的审计边界**：`webaudit` / `verify.py web` 审的是 widget 的渲染可见文本（`wtext.cjs` 无头加载各 `W*.html` 取初始状态）+ 控件清单 + spec 数值验收用例，**不把 JS 源码交给 Gemini**；行为正确性靠 `check_page.cjs` 的 `widgets_smoke` + 生成 prompt 的自检 + 截图目检。若审计指出 widget 显示文本错误，`gem/fix` 的 OLD/NEW 可能对不上 JS 渲染出的文本（MISS），需要手工改 `W*.html` 后重审该分片。
- **widget 生成默认走 DeepSeek-Flash**：实测 GLM-5.3-Flash 可能 10+ 分钟才回一条或 20 分钟无输出（白等 23 分钟），而 DeepSeek-Flash 并发 3 约 24 分钟出齐 4 个并过审计 / QA；所以 `widgets` 默认 `WIDGET_MODEL=ds`。想试 GLM 就 `WIDGET_MODEL=glm`：单次超 `WIDGET_TIMEOUT`（默认 900s）或失败自动回退 `q.js ds`。
- **长跑被超时杀**：别把整条流水线塞进一条后台命令跑超过 1 小时；按阶段分次跑（PDF 一段、verify 一段、Web 一段）；中途被杀就重跑同一条命令，已有产物 `pipe.chat()` 会跳过（注意删残留锁，见上）。
- **story 过长**：`story.md` 目标是 ≤ ~2,600 词（要容纳 7 节分镜 + 4 个完整 widget 规格，原 1,400 词目标实测不现实）；超了 `pipe.py` 会打印 warning（它会被塞进每条 webtext prompt，总 prompt 仍必须 < 17.5K 上限）。超限时手删 §4 Guardrails 里的重复句即可。
- **不用 GPT**：ChatGPT 无额度。`pipe.py`/`verify.py` 默认 Gemini-only；不要设 `ALLOW_GPT=1` / `NO_GPT=0`。`pipe.py` 会把 outline/audit/story/webaudit 发给 Gemini 并要求 ```markdown 围栏输出，再自动去围栏（保留标题和公式源）。
- **Gemini 输入上限 ~20K 字符**：会拒绝；`pipe.py` 对 outline/story prompt 设 17.5K 硬上限（超了报错，需压缩 `notes00.md` 到 ~10K 字符 / `outline.md` 到 ~1,100 词），对 audit/webaudit 自动按 ≤15.6K 字符分块；`verify.py` 分片 ≤15.6K（都保证整条 prompt < 17.5K）。
- **Gemini 普通拒绝/报错**：`pipe.chat()` 最多重试 4 次（间隔 25s）；仍失败读 `.log` 排查（超长 / 页面状态 / 限流），不要改走 GPT。
- **Qoder 配额**：日志出现 403 → 报 `Qoder quota (403)`，停止该 lane，稍后再跑。
- **tectonic**：`TECTONIC` 可指定；缓存用 `TECTONIC_CACHE_DIR`（默认 `D:/tectonic_cache`）。
- **不要覆盖 raw/**：唯一原始事实来源；蒸馏笔记、审计、页面都可重生成。
- **公开 vs 私人**：公开材料不出现 `USER #n`、chat 语气、个人信息、学习进度、职业拓展。
- **原始考题**保持原文；考试约定（cheat sheet、计算器、考纲范围）以当年官方为准，官方没写就别写死。
- **每次给数字都说明假设**。
- **不要把「教材生产进度」当学习进度**；不要无限抛光，达到停止条件就停。
- **Windows/Git Bash**：Python 用 `C:/...`、`D:/...` 路径（不认 `/d/...`）；带空格/中文/长命令建议后台跑；JSON 里的正则经 shell heredoc 易被转义破坏——写成脚本文件再运行。

## 11. 泛化：换调度 Agent / 换强 Chat / 换本地模型

流水线只认三个**角色**，不认厂商；默认实现只是作者的环境。换角色只改配置或写一个薄适配器，不改 `pipe.py` / `verify.py` 的逻辑。

| 角色 | 负责 | 默认实现 | 可换成 |
|---|---|---|---|
| 调度 Agent | 读 skill、跑脚本、看日志与截图、修版式、决定何时停 | Qoder（`qoderclicn`） | Claude Code、Codex CLI、Cursor、Cline、Aider、Gemini CLI……任何能读文件、跑命令、看截图的 agent |
| 强 Chat | 所有要发表的句子 + 结构化阶段（outline / audit / story / webaudit / verify） | Gemini 网页版（`web_chat.js`，CDP 9222） | 豆包专家模式、Claude、ChatGPT、Kimi、DeepSeek 网页版，或任意 API |
| 本地模型 | TikZ 图（`figs`）、交互 widget（`widgets`）、杂活 | Qoder CLI 的 DeepSeek-Flash（`ds`）/ GLM-5.3-Flash（`glm`） | 任何 CLI 模型（Claude Code、Codex、Gemini CLI、Ollama……） |

### 11.1 换强 Chat：`WEB_CHAT_JS` 适配器契约

`pipe.chat(site, prompt, out, title)` 对每个 chat 阶段的调用都是：

```
node <WEB_CHAT_JS> send <site> <prompt-file> <out-file> --timeout <minutes> [--title <t> | --delete] [--no-model]
```

| 项 | 约定 |
|---|---|
| 输入 | `<prompt-file>`（UTF-8 文本，可能以 `.gem.md` / `.pad.md` 结尾，都是普通 prompt 文件）；`<site>` 是通道名：`gemini` = 正文/审计通道，`gpt` = 结构化 Markdown 通道（outline / audit / story / webaudit / verify） |
| 输出 | 把模型回复写进 `<out-file>`（UTF-8），stdout 打印一行含 `SAVED` 即成功 |
| 失败 | 退出码非 0 或没写 `<out-file>` = 该次失败（`pipe.chat()` 会按次数重试，重试用尽抛 `RuntimeError`） |
| 可选参数 | `--delete`（用完删会话）、`--title <t>`（会话命名）、`--no-model`（用页面默认模型）、`--timeout <minutes>`（建议超时）——不支持的直接忽略 |
| site 语义 | 适配器**可以无视 site** 固定转发给同一个模型（如豆包专家模式）；也可以按 site 路由给两个模型。`ALLOW_GPT=0`（默认）时 `pipe` 会把 `gpt` 也路由到 `gemini`，并在 prompt 末尾要求 `~~~markdown` 围栏，落盘前 `unfence()` 自动剥掉——`unfence()` 只在发现围栏时才剥，所以不遵守 fenced 输出的模型也没问题 |
| 输出格式契约 | 这些写在 prompt 里，与厂商无关：outline 要 `## <L>1. Title`；audit/verify 要 `### A1.` 条目、无错时精确写 `NO ERRORS`；fix 要 `OLD: …` / `NEW: …` 对；sections 用 ` ```latex ` 代码块。任何听话的模型都能遵守 |

最小适配器骨架（任意 API / 网页自动化都适用；豆包专家模式 = 用你的方式把 prompt 发到专家模式再把回答写回文件）：

```js
// my_chat_adapter.js — WEB_CHAT_JS=/abs/path/my_chat_adapter.js python pipe.py <ID> outline
const fs = require('fs');
const [, , cmd, site, promptFile, outFile] = process.argv;  // --timeout/--delete/--title/--no-model 可忽略
const prompt = fs.readFileSync(promptFile, 'utf8');
(async () => {
  const reply = await callYourModel(prompt, site);   // 豆包 API / Playwright 打开豆包网页选「专家」模式取回答 / 任意模型
  fs.writeFileSync(outFile, reply, 'utf8');
  console.log('SAVED ' + outFile);
})();
```

- **Gemini 专用逻辑**：`clean_reply()`（去 `Show code` / `Gemini said`）、`google.com/sorry` 限流识别、picker 失败自动加 `--no-model` 都是给默认 Gemini 适配器留的；你的适配器遇到验证码/限流/登录失效就退出非 0 并在 stderr 说明（`pipe.chat()` 会记录日志并重试）。
- **输入上限随模型改**：`MAX_PROMPT = 17500`、`split_chunks(..., 15600)`（`pipe.py`）与 `verify.py` 里的 `15600` 是按 Gemini 网页版 ~20K 字符上限设的；新模型上限更小就调小，更大可不动。`notes00.md ≤ ~10K 字符`、`outline ≤ ~1,100 词`、`story ≤ ~2,600 词` 是篇幅约定，不用改。
- **单模型也能跑**：只有一个模型时，让它同时当强 Chat（适配器直接包它的 CLI/API）和本地模型（`q.js` 指过去），流水线不要求强 Chat 一定是网页版。
- 若 `ALLOW_GPT=1` 且 `site == 'gpt'` 带 `--title`，默认实现会保留会话并用 `dump.js` 抓回全文——用别的适配器时保持 `ALLOW_GPT=0` 即可走通用的 `gemini` 通道。

### 11.2 换本地模型：`q.js` 契约

```
node q.js <lane> <prompt-file> [workdir]      # stdout 输出模型答案
```

- 默认 lane：`ds` → `QODER_MODEL_DS`（默认 `DeepSeek-Flash`），`glm` → `QODER_MODEL_GLM`（默认 `GLM-5.3-Flash`）；**其它名字原样作为模型 id 传给 CLI**（`{ds,glm}[m] || m`）。
- `QODERCLICN` 指定 CLI 可执行文件（默认 `~/.qoder-cn/bin/qoderclicn/qoderclicn.exe`）；`QODER_TIMEOUT`（毫秒，默认 1800000）在 `q.js` 里作为子进程超时。
- `pipe.qoder()` 看退出码：0 = 成功（stdout 即答案），非 0 重试（默认 2 次），日志含 `403` 直接抛 `Qoder quota (403)`。
- 换别的 CLI 就重写 `q.js` 这 10 行 wrapper（保持命令行契约即可），例如 Claude Code `-p`、Codex `exec`、Gemini CLI `-p`、Ollama。`WIDGET_MODEL=ds|glm|<模型 id>`、`WIDGET_TIMEOUT`（秒，GLM 超时回退 `ds`）控制 widget 用哪条 lane。

### 11.3 换调度 Agent

Skill 是标准 Agent Skill 目录（`SKILL.md` + `references/` + `assets/` + `scripts/`）；所有命令都是普通 shell / Python / Node。

| Agent | 安装 / 引用方式 |
|---|---|
| Qoder | 复制到 `~/.qoder-cn/skills/review-harness/`（`qoderclicn skills list` 可见） |
| Claude Code | 复制到 `~/.claude/skills/review-harness/`（同一套 `SKILL.md` 格式） |
| Codex / Cursor / Cline / Aider / Gemini CLI 等 | 在项目根 `AGENTS.md`（或对应 rules 文件）写明「做复习资料 / Session 前先读 `skill/review-harness/SKILL.md`」，并按需替换 `q.js` 里的 CLI 调用 |

- `hx.js`（ChatGPT 会话分发/归档）是可选工具：官方材料冷启动（流程 D）或换用别的聊天工具时不需要它。
- 各 agent 都按同一套「铁律」工作：Chat Thinks, Agent Executes；发布前必须 `verify` 全部 `NO ERRORS` + `check_page` 全项 PASS；不用 `/sorry` 硬刚限流。
