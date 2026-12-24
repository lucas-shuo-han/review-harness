---
name: review-harness
description: 个人复习知识资产 Harness（One Session, One Chat, One Archive）。用于规划期末复习 Session 工单、向 ChatGPT 分发/归档教学对话（chatgpt.com/c/…）、蒸馏 raw 对话或官方课程材料为知识资产、按 70hub 设计规范生成审核并发布复习 HTML/PDF（Review Sheet + Interactive Review Page），以及复用 review-harness / final70 / 61C / 182 / 61B / CS70 流水线。当用户说「开一个复习 session」「归档这个 ChatGPT 对话」「整理/蒸馏复习资料」「把某门课做成 review sheet / 复习页」「发布到 review hub」时触发。
---

# Review Harness

个人学习知识资产流水线：Master Chat 规划 → 独立 Session Chat 教学（或官方材料冷启动）→ 本地 Agent 归档/蒸馏/生成/审核/发布。

## 铁律

1. **One Session, One Chat, One Archive**：一个 Session = 一个独立教学对话 = 一个知识资产单元。
2. **`raw/` 无损且不可被覆盖**：原始对话是唯一事实来源；分析只能读它，不能改它；分支变化时保留旧归档。
3. **极简 Harness**：核心配置只有 `sessions.json`、`routing.json`、`prompts/`；不建调度器/评分系统；先跑通一个真实 Session 再扩展。
4. **不要让建设工具取代学习**：期末临近时冻结 Harness 迭代；先覆盖（把书读薄），有时间才深化（把书读厚）。
5. **deterministic 优先**：能用脚本做的，不调用模型；脚本 > 弱模型 > 强模型 > 专项模型；高价值知识必须能回查原文，不能只靠弱模型摘要。
6. **Chat Thinks, Agent Executes**：教学设计与数学判断交给强模型；Agent 只做收集、调度、集成、测试、证据；最终学生可见文案由强 Chat 模型写（默认 Gemini；可换，见「泛化」），Agent 不自行发明。
7. **发布前必须过审计门禁**：PDF 和 Web 本轮的所有分片都含 `NO ERRORS` 才可部署。只看各自当前 key 和 `TAG` 对应的结果。报告证据，不声明成功。
8. **公开材料脱敏**：公开 Review Hub 不出现个人信息、私人对话、学习进度；把学生困惑写成通用 Pitfall；`USER #n` 引用只留在私人笔记。
9. **省访问（防限流）**：网页版 Gemini 调用要贵在精——`web_chat.js check` 全程最多查一次；不做无意义的重试、轮询或重复审核；提示词按输入上限拆（Gemini ≤ ~17.5K 字符：`pipe.py` 自动分块 audit/webaudit，verify 分片 ≤ 15.6K，连提示词仍 < 17.5K）；只发精炼笔记/大纲，不发原始长文。**限流**：日志出现 `google.com/sorry` 就是 Google 已经拦了（人机验证），立刻停手等 30–60 分钟再续跑，不要循环重试、不要换 GPT；已完成产物会自动跳过。**选择器改版**：手工发若报 `no model picker` / `no menu item /Neon/`（菜单文本变成 `Deeper analysisNeon` 这类粘连形式），加 `--no-model` 重发（`pipe.py` / `verify.py` 会自动回退 `--no-model`；也可自备 `WEB_CHAT_JS` 把 picks 改成 `[/Neon/]`）。
10. **不用 GPT（ChatGPT 无额度）**：所有「chat」一律走 Gemini——大纲、审计、分镜、verify 全部由 Gemini 回答（`pipe.chat('gpt', …)` 内部自动改走 Gemini，并以 `~~~markdown` 源格式返回、自动去围栏）。**永远不要设 `ALLOW_GPT=1` 或 `NO_GPT=0`**，除非用户明确说 ChatGPT 可以用了。（铁律 9–10 是作者环境的默认实现；换豆包专家模式 / Claude / 别的 Chat 或 Agent 时见「泛化」一节。）

## 资产与脚手架

| 位置 | 内容 |
|---|---|
| 仓库 `starter/` | **可复制的脚手架**：`pipe.py`（PDF+Web 流水线）、`verify.py`（二轮审核）、`run_all.py`（一键闭环：生产 → verify 失败自动修 → 重审 → 组装 → 浏览器 QA）、`deploy_build.py`（组装）、`restyle.py`/`hub.css`/`hub.js`（70hub 外观运行时）、`hx.js`（分发/归档）、`chunk.py`、`q.js`、`extract_pdf.py`、`check_page.cjs`（真实浏览器 QA + widget 冒烟）、`wtext.cjs`（给审计用的 widget 无头渲染文本）、`templates/`、`configs/example.json`、`prompts/` |
| 仓库 `skill/review-harness/` | 本 skill；`references/pipeline.md`（逐阶段契约与命令）、`references/design-decisions.md`、`references/LIVING_DESIGN_PHILOSOPHY.md`、`assets/work-order-template.md`、`scripts/` |
| 仓库 `examples/cs170/` | 泛化测试样张（CS170 Graphs 的 PDF + 网页），测试经过与教训见 `docs/TESTING.md` |

**开工方式**：把 `starter/` 复制到工作目录（`cp -r starter/* <workdir>/`），每个 Session 写一个 `configs/<ID>.json`（字段见 `configs/example.json` 与 `references/pipeline.md`）。`pipe.py` 自动读取 `configs/*.json`、模板在 `templates/`、脚本按路径自定位，不需要改代码。

外部依赖（都可替换，见下方「泛化」）：Python（PyMuPDF、beautifulsoup4）、Node（Playwright 或 puppeteer、Playwright Chromium）、tectonic（LaTeX）、Qoder CLI（`qoderclicn`，默认本地模型）、专用 Chrome CDP 9222（已登录 chatgpt.com 与 gemini.google.com）与 `web_chat.js` 发送器（`~/.qoder-cn/skills/chat/web_chat.js`，或环境变量 `WEB_CHAT_JS` 换成任意强 Chat 适配器）。

## 流程 A：归档一条 ChatGPT 对话（chatgpt.com/c/<id>）

1. **首选（无损）**：专用 Chrome 9222 已登录 ChatGPT 时运行本 skill 的脚本：
   ```
   node <skill>/scripts/fetch_chat_json.cjs <conversation-id> out.json
   node <skill>/scripts/render_chat.cjs out.json out.md
   ```
   脚本连接 CDP 9222，在已登录页面里用 `/api/auth/session` 的 token 调 `/backend-api/conversation/<id>`，不走页面 DOM 虚拟列表，内容完整。
2. **已在 review-harness 登记**：`node hx.js archive <ID|all>` → `raw/<ID>.md` + `.json`。
3. **降级（仅 Qoder browser connector）**：打开对话页，滚动 `.thread-scroll-container` 到顶触发加载更早消息，再按 `[data-turn-key]` 采集 `textContent`；页面虚拟化，可能截断长消息，仅作备选。
4. 归档后把设计决策写入 `design-decisions.md` 类文档；原始 JSON 与可读全文一并保存。

## 流程 B：Session 全生命周期（hx.js）

前置：专用 Chrome 以 `--remote-debugging-port=9222` 运行并已登录 chatgpt.com；`sessions.json` 是唯一状态源。

```bash
node hx.js status
node hx.js add 61C-S05 "Cache & Virtual Memory"     # status: planned
# 写 work-orders/61C-S05.md（模板：assets/work-order-template.md；工单前附 MASTER 规范原文）
node hx.js dispatch 61C-S05                         # 新建 ChatGPT 对话 [61C-S05] topic，发送工单，记录 chat_url
node hx.js link 61C-S05 <chat_url>                  # 或关联已存在的对话
# 用户亲自与教学 Chat 交互（约 90 分钟）
node hx.js archive 61C-S05                          # raw/61C-S05.md + .json；旧归档保留
```

状态：`planned → dispatched → studied → archived → distilled → published`。进度以真实 `sessions.json` / 原始对话为准，不要用教材生产进度冒充个人掌握进度。

## 流程 C：raw → 蒸馏 → 复习页/PDF → 审核 → 组装

1. **Map（弱模型）**：`python chunk.py <ID> "<label>"` 切块生成 `p0k.txt`；并行 `node q.js ds work/<ID>/p0k.txt <workdir>` → `notes0k.md`（只写块内内容、引用 `USER #n`、中文讨论译英、不编造）。outline 阶段自动合并为 `work/<ID>/notes_all.md`。
2. **注册**：写 `configs/<ID>.json`（`id/course/cdesc/topic/name/sub/L/tex/pages/words/secs/nfig/wsecs/wwords/nw/story/extra/deploy`）；`extra` 必须列出薄弱点（每个配 worked example）与官方考试约定（只写官方写明的）。
3. **PDF**：`python pipe.py <ID> outline sections figs assemble audit fix`（Gemini 大纲 → Gemini 逐节写 LaTeX → DeepSeek 画 TikZ → tectonic 编译 → Gemini 分段审计（`pipe.py` 自动按 ≤15.6K 字符分块）→ Gemini 以 OLD/NEW 对做最小修复）。
4. **Web**：`python pipe.py <ID> story webtext widgets build webaudit webfix`（Gemini 分镜（输入 = 精简 `outline.md` + `templates/design_rules.md`）→ Gemini 写 HTML → DeepSeek 写 widget（默认；`WIDGET_MODEL=glm` 先试 GLM，很慢或超时自动回退 DS）→ build → Gemini 分段审计 → Gemini 修复）。
5. **独立二轮审核**：
   ```bash
   python verify.py pdf <ID>-PDF work/<ID>/tex/<tex>.tex --figs work/<ID>/tex/figs --topic "<course topic>"
   python verify.py web <ID>-WEB <ID> <n_sections> --topic "<course topic>"
   ```
   PDF 和 Web 使用不同的 key，避免审稿记录互相覆盖。旧版脚本还可能误用同一路径下的审稿结果。改稿后如需保留旧记录，可换用新的 `TAG` 或 key 再审。
   PDF 和 Web 各自本轮的每个分片 `work/verify/<key>.<i>[TAG].audit.md` 都必须含 `NO ERRORS`（`SITE=gemini`，Gemini-only，可选 `TAG`）。`webaudit` / `verify web` 会带上各 widget 的渲染文本、控件与 spec（不含 JS），一并审计。
   **一键闭环**：`python run_all.py <ID> all`（或 `pdf` / `web` 分段）按序跑完整条流水线；verify 失败时自动收集失败分片 → Gemini 修复 → 重编译/重建 → 删旧分片 → 重审（`--max-rounds`，默认 2 轮）→ `deploy_build.py` → `check_page.cjs`；退出码 0 才表示全部门禁通过，中途被杀重跑同一命令即可续跑。
6. **组装**：`python deploy_build.py` 读取 `configs/*.json` 里有 `deploy` 块的条目 → `deploy/<course>/<slug>.html`、`<course>-<slug>.pdf`、`index.html`。
7. **真实浏览器 QA**：`node check_page.cjs deploy/<course>/<slug>.html --pdf deploy/<course>/<course>-<slug>.pdf --shots <dir> --json <out.json>`（字体/ MathJax / question-first 揭示 / 390px 溢出 / JS 错误 / PDF 大小 / widget 冒烟：逐个拉 range、点按钮不报错且重渲染），必须全 PASS。
8. **发布**（用户授权后）：门禁通过才上传（如 OCF：`scp -r deploy/<course> <user>@ssh.ocf.berkeley.edu:public_html/` → `chmod -R a+rX` → `curl` 200）。

## 流程 D：官方材料冷启动（没有教学对话 / 没有 raw）

用户给的是「某门课某主题的官方材料 + 照这个 skill 做成 Review」，没有教学对话时：

1. **准备材料**：官方 PDF 放 `source/`（或用户给的目录）；`python <skill>/scripts/extract_pdf.py <source_dir> work/<ID>/src_txt` 抽取逐页文本。文字抽取读不出来的图/图题/表格：用 PyMuPDF `page.get_pixmap(dpi=110).save(...)` 渲染成 PNG 再读图核对（必要时裁切放大）。
2. **材料蒸馏**：读官方材料（可用 `node q.js ds` 分块提取辅助，但关键定义/定理/数字要自己对照原文）后写 `work/<ID>/notes00.md`——**必须是精炼 digest：≤ ~10K 字符（~1,500 词）**，因为 outline 阶段会把它整段发给 Gemini（17500 字符上限，超了 `pipe.py` 直接报错；详细长版可另存 `notes_full.md` 备查）；outline 阶段自动合并其他 `notes0?.md` 成 `notes_all.md`：考纲范围（来自 index / schedule / policies）、每个主题的定义/定理/算法/复杂度、worked numeric examples（逐步计算核对）、常见坑、官方考试规则（**只写官方写明的**；没写就说明未说明，不要编造 cheat sheet / 计算器规则）。每条标出处（Lec x / Disc x / HW x / policies）。
3. **注册**：写 `configs/<ID>.json`（字段同上；`cdesc` 写课程名，`topic` 写主题，`extra` 写官方范围、重点、易错点、要排除的内容）。
4. **生产**：同流程 C 的 3–7（PDF → Web → 二轮审核 → 组装 → 浏览器 QA）。门禁全过才算完成；未过就修，不嘴硬。
5. **冷启动注意**：`outline.md` 要 ≤ ~1,100 词、`story.md` ≤ ~2,600 词（story 阶段会把 outline 整段发给 Gemini，总 prompt ≤ 17.5K）；不要照抄旧课程的标题/副标题/section 数（都在 `configs/<ID>.json` 与模板占位里）；先把 `templates/` 里旧课程名替换逻辑确认一遍（`pipe.py` 会自动替换 `web_header.md` / `widget_prompt.txt` / `build.py` 的占位串）；如果文本抽取里公式乱码，优先读讲义的渲染图而不是瞎猜。

## 模型与工具路由（静态，改 `routing.json`；下表是默认实现，可换）

| 任务 | 工具 | 调用 |
|---|---|---|
| 确定性：分发/归档/编译/验证/部署/检测 | 脚本 | `hx.js`、`pipe.py`、`verify.py`、`deploy_build.py`、`check_page.cjs` |
| 复习规划、工单设计、全局把控 | Master Chat（强模型） | 用户与 Master Chat 对话 |
| 大纲/结构/叙事分镜/数学与内容审核 | **Gemini**（fenced Markdown 源格式） | `pipe.chat('gpt', …)` 自动改走 `web_chat.js send gemini <prompt> <out> --timeout 10 --delete`；输出在 ```markdown 代码块内，`pipe.py` 自动去围栏 |
| 全部学生可见正文（每一句） | Gemini（Neon / Thinking / Chat） | 由 `pipe.chat()` 发出：`send gemini <prompt> <out> --timeout 10`（页面有 picker 会选 Neon；报 `no model picker` 自动加 `--no-model`）；输入 ≤ ~17.5K 字符，按 section 拆、只发精炼笔记不发 raw |
| 分块笔记、LaTeX 修复、TikZ 图、文件杂活 | Qoder CLI DeepSeek-Flash | `node q.js ds <prompt-file> [workdir]` |
| HTML 前端 / 交互 widget | Qoder CLI DeepSeek-Flash（默认；GLM-5.3-Flash 可 `WIDGET_MODEL=glm` 先试） | `node q.js ds <prompt-file> [workdir]`；拆小块、可并行；`WIDGET_MODEL=glm` 时 GLM 超时（默认 900s）自动回退 `q.js ds` |
| 调度、转发、浏览器测试、部署、终检 | 本地 Agent（Qoder/Claude/Codex/…） | 只做这些，不做重度写作 |

- **只用 Gemini**：`pipe.py` / `verify.py` 的 `ALLOW_GPT` 默认 0，ChatGPT 永不被调用；`gpt` 阶段（outline/audit/story/webaudit）自动改走 Gemini，要求 `~~~markdown` 源格式并由 `pipe.py` 去围栏。
- **Gemini 输入上限 ~20K 字符**：`outline_prompt` / `story_p` 超过 17.5K 会直接报错（压缩 `notes00.md` 到 ~10K 字符、`outline.md` 到 ~1,100 词）；`audit` / `webaudit` 自动按 ≤15.6K 分块逐片发送；`verify.py` 分片 ≤15.6K（连提示词仍 < 17.5K）。
- **限流 / 残留锁 / UI 标签**：`google.com/sorry` → 等 30–60 分钟再跑（`pipe.chat()` 会直接报清楚的限流错，不再盲目重试）；被杀掉的进程留下的 `.lock-gemini` 会在下次运行时按 PID 自动回收（也可手动删）；Gemini 回复里夹带的 `Show code` / `Gemini said` 会被 `pipe.chat()` 自动清掉。
- **长跑分段**：流水线按阶段分次运行（PDF 一段、Web 一段、verify 单独跑），单条后台命令别跑过 1 小时；中途被杀就重跑同一条命令，已有产物自动跳过。
- Qoder 403 = 配额问题，停那条线；Gemini 普通拒绝/报错 → 重试一次；`no model picker` → 加 `--no-model`。
- **省访问**：`check` 一次就够；不要为了看状态多开 tab；失败的调用先读日志再重试；同一个文件已存在（`out` 非空）`pipe.chat()` 会跳过不再发——不要无故删掉已成功产物重跑。

## 泛化：换 Agent / 换 Chat / 换本地模型

流水线只认**三个角色**（调度 Agent / 强 Chat / 本地模型），不认厂商；上面的路由表是默认实现。换角色只改配置或写一个薄适配器，完整契约见 `references/pipeline.md` §11：

- **换调度 Agent**：skill 是标准 Agent Skill 目录。Qoder 放 `~/.qoder-cn/skills/review-harness/`，Claude Code 放 `~/.claude/skills/review-harness/`，Codex / Cursor / Cline / Aider / Gemini CLI 等在项目根 `AGENTS.md`（或 rules）里指向 `SKILL.md`。命令都是普通 shell / Python / Node；`hx.js` 只是可选的 ChatGPT 归档工具（官方材料冷启动不需要）。
- **换强 Chat**（如豆包专家模式、Claude、ChatGPT、任意 API）：`WEB_CHAT_JS` 指向一个适配器，契约 `node <adapter> send <site> <prompt-file> <out-file> --timeout <min> [--title t | --delete] [--no-model]` → 把回复写进 `<out-file>` 并在 stdout 打印含 `SAVED` 的行。适配器可无视 `site`（`gemini` 正文通道 / `gpt` 结构化通道）固定转发；不支持的参数忽略。换模型后按新输入上限调整 `pipe.py` 的 `MAX_PROMPT`（默认 17500）与分片 15600。
- **换本地模型**：`q.js` 契约 `node q.js <lane> <prompt-file> [workdir]` → stdout 输出答案。环境变量 `QODERCLICN`（CLI 可执行文件）、`QODER_MODEL_DS` / `QODER_MODEL_GLM`（`ds` / `glm` lane 的模型 id，默认 `DeepSeek-Flash` / `GLM-5.3-Flash`；其它名字原样传给 CLI）、`QODER_TIMEOUT`（毫秒）；或用别的 CLI 重写 `q.js`。`WIDGET_MODEL` / `WIDGET_TIMEOUT` 控制 widget。
- **只有一个模型也能跑**：让它同时当强 Chat 与本地模型（适配器包 CLI/API，`q.js` 指过去），流水线不要求强 Chat 是网页版。

## 内容与设计规范（必须遵守）

- 设计宪法：`references/LIVING_DESIGN_PHILOSOPHY.md`（或 `starter/templates/LIVING_DESIGN_PHILOSOPHY.md`；先读后做）；复用 `hub.css`/`hub.js` 与已批准 UI，不重新设计。
- 字体：Times New Roman；数学：统一 MathJax SVG；正文桌面 18px / 移动 17px / 1.5 行高。
- Question-first + 滚动揭示：先完整呈现问题；向下再滚 ≥28vh（手机 24vh）且答案顶部越过视口 62% 时揭示一次；不用固定大段空白；向上滚不重复动画；`prefers-reduced-motion` 直接显示；`beforeprint` 全部展开。
- One focus at a time；不制造人工留白；信息密度对齐参考实现；动效服务数学关系；移动端无横向溢出。
- 内容：按真实课程/考试结构组织而非聊天顺序；考试约定以当年官方材料为准；给数字必须写明假设；星标标出 cheat-sheet 候选；公开文本不提及对话/`USER #n`；超出对话/材料的补充用 `[+]` 标记；不编造轮次与出处；原始考题保持原文。
- 审计格式：`### A1.` 确定错误 / `### B1.` 值得修正；每条给 Source（原文逐字单行）、Why、Corrected；无错时必须精确写 `NO ERRORS`。

## 教学 Harness 速查（写 work-order / 做规划时用）

- 教学深度 **L1–L3**：L1 快速激活（已会则跳过）→ L2 迁移/陌生问题 → L3 选择性深度自主推导（每个 Session ≤2 次）；掌握目标 **D1–D4**：了解 / 独立解释 / 独立实现（手撕）/ 工程应用。两者正交，由 AI 完成 Interview Calibration。
- 认知止损：已会不重复验证；普通卡住 3 分钟给提示、非核心证明 5 分钟直接讲解；疲劳时切低耗能模式；陌生知识可直接简洁教学。
- 优先级：P0 考纲覆盖 → P1 独立纸笔解题 → P2 综合/真题/面试迁移 → P3 Hard Mathematics/复杂证明（可延期）；期末临近时冻结职业拓展与 Harness 建设。
- 三轮复习：Coverage（读薄）→ Consolidation（读厚，可选）→ Exam Prep（PDF、Cheat Sheet、真题）；覆盖与深度时间解耦。
- 自动三分：**Mastered / Covered / Deepening Backlog**；Session 完成 ≠ 全部掌握，但不必等掌握才结束 Session。

## 资源

- `references/pipeline.md`：逐阶段契约、命令、冷启动流程、坑；§11 泛化（换 Agent / Chat / 本地模型的适配器契约）。
- `references/design-decisions.md`：设计决策归档（为什么是现在这样）。
- `references/LIVING_DESIGN_PHILOSOPHY.md`：70hub 设计宪法。
- `assets/work-order-template.md`：Session 工单模板。
- `scripts/extract_pdf.py`：把官方 PDF 目录抽成逐页文本（冷启动用）。
- `scripts/check_page.cjs`：真实浏览器 QA（= starter/check_page.cjs）。
- `scripts/fetch_chat_json.cjs`、`scripts/render_chat.cjs`：单条 ChatGPT 对话无损归档。
