# Review Harness 使用说明书

> 写给那个在期末周同时要复习 61B、61C、CS70、182，还忍不住想把复习做成一个教育产品的人。

## 写在前面：这不是又一个学习 App

先说一个我们亲眼见过的笑话：

我们花了好几天，做出了一个极其庞大的 CS70 Review Hub——有 DAG、有 90 个模块、有学生模式、有开发者模式。然后发现：作为这个教育产品的第一位消费者，本人还没怎么消费过。进度条有两条，一条是"复习基础设施建设"，一条是"脑子里真正会了的东西"，第一条走得很远，第二条原地踏步。

所以这套东西从一开始就只做三件事：

1. **学习前**：把「今天学什么、学到什么程度、怎么学」写成一张工单，递给一个独立的 AI 对话；
2. **学习后**：把那段真实的教学对话无损收回来，提炼成知识资产；
3. **考前**：把知识资产变成你真能看、能读、能带进考场的复习材料（Review Sheet PDF 和可滚动的 Interactive Review Page）。

它不替你学习。它只是让每一个认真学习过的小时，不要学完就散掉。

这句话是整套系统的核心，背下来：

**One Session, One Chat, One Archive.**
一个 Session，一个对话，一份归档。

---

## 一、怎么规划：先把书读薄，再决定哪里读厚

### 1. 以点带面：课是入口，能力是主线

别把「复习 61B、61C、182、CS70」当成四件互不相干的事。把它们串成三条主干：

| 课程 | 顺势连到的方向 | 学到什么程度 |
|---|---|---|
| CS 61B | CS 170、算法题、数据结构面试 | 深入掌握 |
| CS 61C | 操作系统、GPU、AI Infra | 面试级 + 工程直觉 |
| EECS 182 | ML、Transformer、LLM、RL | 专业级 |
| CS 70 | CS 170、概率统计、随机算法 | 查漏补缺 |
| 计算机网络 | 暂时搁置 | 遇到 NCCL/RDMA 再学 |

但「以点带面」很容易变成「无限扩张」。所以加一条硬约束：

> **以考纲为覆盖约束，以真实问题为叙事主线，以职业能力为长期出口，以自主推导为教学方式。**

考纲之外的东西再有意思，也不能抢走期末复习的时间；吃不下的大饼放进「寒假 Backlog」。

### 2. 优先级：P0 到 P3

时间不够的时候，不是所有东西都同等重要：

- **P0 考纲覆盖、建立完整框架** —— 必须完成
- **P1 核心原理、公式、典型题、独立纸笔解题** —— 必须完成
- **P2 综合解题、真题、面试迁移** —— 优先完成
- **P3 Hard Mathematics、复杂证明、手撕实现** —— 选择性延期
- **P4 超纲知识、研究** —— 寒假再说

考试前一周如果还在纠结 P3，说明规划错了。

### 3. 三轮复习：把「覆盖」和「深度」在时间上解耦

- **第一轮 · Coverage（把书读薄）**：按 Session 推进，建知识地图、理解核心思想、打通连接。允许有些地方只是「Covered」。
- **第二轮 · Consolidation（把书读厚）**：只剩时间才启动专项工单，攻复杂数学和薄弱点。
- **第三轮 · Exam Preparation**：PDF、Cheat Sheet、真题，恢复记忆和解题熟练度。

没有时间就**直接从第一轮跳进第三轮**。生成的 PDF 可以补 coverage，但补不了独立解题——所以考前必须做真题。

### 4. 一张 Session 工单里应该有什么

一个 Session 大约 90 分钟，对应一个完整知识模块（比如 Search Trees、Hashing、Graphs、Attention）。工单里写清这些（模板在 skill 的 `assets/work-order-template.md`）：

- **Mission**：这场要干什么，为什么干（考试 + 迁移 + 知识资产）
- **Source of Truth**：当年官方课程网站 / 考纲 / HW / Discussion / 历年真题
- **会话范围与已知薄弱点**：从哪来到哪去；诊断暴露出来的薄弱点必须配 worked example
- **Teaching Harness**：L1/L2/L3 规则（见下）
- **Interview Calibration**：每个知识点要到 D1 还是 D3（见下）
- **Deliverables**：结束时自动给出 Mastered / Covered / Deepening Backlog
- **停止条件**：别把复习做成生产教材；别升级 Harness；别无限扩张

### 5. 双轨分级：L1–L3 与 D1–D4

这是两件正交的事，别混：

| 维度 | 分级 | 回答的问题 |
|---|---|---|
| 教学深度 | **L1** 快速激活 / **L2** 迁移与陌生问题 / **L3** 深度自主推导 | 这一次我要花多少精力？ |
| 掌握深度 | **D1** 了解 / **D2** 独立解释 / **D3** 手撕·独立实现 / **D4** 工程应用 | 最终要学到什么程度？ |

例子：BST 的目标可以是 D3（手撕），但如果你已经会写，教学上直接 L1 跳过；红黑树只需要 D2，但如果你一直不理解旋转和变色，就值得为它花一次 L3。**目标高 ≠ 成本高**。

### 6. 认知资源要止损

自主推导是**高耗能活动**，不是默认教学方式：

- 每个 Session 最多安排 **1–2 次** L3；
- 已经会的东西不重复验证；
- 普通问题卡住 **3 分钟** → 给提示；非核心证明卡住 **5 分钟** → 直接讲解；
- 累了就切低耗能模式：听主线、看解题、建立连接，不必一直主动输出；
- 你不需要自己写复盘——教学对话里什么都有，让分析 AI 去提取；
- 追求的是**单位精力的学习收益**，不是每道题的收益。

### 7. 考前降级规则

时间不够的时候，策略要变：

- 完全陌生的知识：AI 直接教，别强迫自己「发现」；
- 已经理解的知识：快速过；
- 复杂数学与困难例题：PDF 兜底；
- 职业拓展、Harness 建设：全部冻结。

一句话记住：**寒假是用来把书读厚的，期末这几天是用来把考试考完的。**

### 8. 三十秒规划模板

1. 今天几号，距离第一门考试还有几天，后面还有几门？
2. 把每门课切成 N 个 90 分钟的 Session（例如 61B 6 个、61C 6 个、182 6 个、CS70 3 个）。
3. 每个 Session 标一个 P0/P1/P2 和一句「为什么是现在」。
4. 给今天的每个 Session 写一张工单（或让 Master Chat 写）。
5. 每天最多 2–3 个 Session，留出真题、Cheat Sheet 和休息。

---

## 二、怎么复习：一场 Session 的完整流程

### 1. 开始前（5 分钟）

- 让 Master Chat 写好本场工单并放进 `work-orders/<ID>.md`（ID 像 `61C-S05`，标题像 `[61C-S05] Cache & Virtual Memory`）。
- 分发到一个**全新的独立对话**里，不要在当前总管对话里直接学。
- 工单自带完整规范（把 MASTER 规范原文贴在最前面），新对话不需要记得以前聊过什么。

### 2. 学习中

- AI 先给本 Session 的**知识地图**，然后每次只推进一个认知步骤；
- 先快速诊断，已经会的内容直接跳过；
- 不会的地方可以要提示、要讲解，没什么丢人的；
- 不要求自己硬撑满 90 分钟——提前学完就关掉；
- 不需要记笔记、写总结，你的任务只是**学进去**。

### 3. 结束后

负责教学的 AI 自动给出：

- **Mastered**：已经能独立解释/解题，不用再学；
- **Covered**：理解了基本思想，但还没验证深度掌握——用 PDF 低成本巩固；
- **Deepening Backlog**：复杂证明、手撕实现、困难例题，寒假或有余力再攻；
- 考纲覆盖进度、实际消耗、必须补救的薄弱点。

Session 完成不等于全部掌握，但**也不必等全部掌握才允许 Session 完成**。

### 4. 三个常见的坑

- **Selection bias**：第一场总是选自己最熟的模块（比如 Search Trees），学得快不代表后面的模块也快。后面的新知识可能要慢 2–3 倍，规划时要留出空间。
- **用学习工具逃避学习**：设计 Harness 比学习本身轻松多了，也容易上瘾。规则是：Harness 先冻结，跑完一个真实 Session 再说。
- **把「生产了教材」当「自己学会了」**：教材生产进度和个人掌握进度是两回事，不要拿前者安慰自己。

---

## 三、怎么搭建 Harness：极简三件套

### 1. 四个角色

```
Master Chat（规划、工单、进度）
      │
      ▼
独立教学 Chat（61C-S05、182-S03 …… 一个 Session 一个对话）
      │
      ▼
Local Coding Agent（归档、蒸馏、生成、审核、发布）
      │
      ▼
Review Hub（PDF / 网页 / 个人知识资产）
```

### 2. 核心只有三个配置文件

| 文件 | 管什么 |
|---|---|
| `sessions.json` | 学了什么、状态如何、对话链接 |
| `routing.json` | 什么任务交给哪个工具/模型 |
| `prompts/` | 每类任务的执行规范 |

剩下都是：`work-orders/`（给对话的工单）、`raw/`（原始归档，**永远不修改**）、`work/<ID>/`（中间产物）、`deploy/`（可发布产物）。

### 3. 状态机

```
planned → dispatched → studied → archived → distilled → published
```

每次只允许往前走一步；`raw/` 到了 archived 就冻结，后面的分析只读不写。

### 4. 从零搭建的步骤

**获取脚手架**：仓库里的 `starter/` 就是最小可跑脚手架——`pipe.py`（PDF + Web 流水线）、`verify.py`（二轮审核）、`deploy_build.py`（组装）、`restyle.py` / `hub.css` / `hub.js`（70hub 外观）、`hx.js`（分发/归档）、`chunk.py`、`q.js`、`extract_pdf.py`、`check_page.cjs`（真实浏览器 QA）、`templates/`、`configs/example.json`。复制到工作目录即可用，不需要改代码；每个 Session 写一个 `configs/<ID>.json`。

**准备环境**

- 一个**专用 Chrome** 开着 `--remote-debugging-port=9222`，登录好 ChatGPT / Gemini（网页脚本通过 CDP 连它）；
- Qoder CLI（`qoderclicn`，提供 DeepSeek-Flash / GLM 等模型）与 Python（PyMuPDF、BeautifulSoup）、tectonic（LaTeX 编译）、Playwright（真实浏览器测试）；
- 可选：OCF / GitHub Pages 之类的静态托管，用来发布。

**建目录**

```
review-harness/
  sessions.json
  routing.json
  prompts/map.md
  configs/<ID>.json
  work-orders/<ID>.md
  raw/<ID>.md|.json
  work/<ID>/{notes,tex,web,...}
  deploy/
```

**跑一个真实 Session 的闭环**

1. `node hx.js add 61C-S05 "Cache & Virtual Memory"` → 写 `work-orders/61C-S05.md`
2. `node hx.js dispatch 61C-S05` → 自动开新对话、发送工单、改标题、记录 URL
3. 你自己去和那个对话学习
4. `node hx.js archive 61C-S05` → 拉回完整对话，写 `raw/61C-S05.md`
5. 蒸馏 → 生成 → 审核（见下节 / `references/pipeline.md`）
6. 过门禁后发布

**路由的哲学**（别搞动态调度器）

- 程序负责确定性：文件管理、归档、编译、验证、部署
- 弱模型负责吞吐量：大段阅读、分块提取、初步分类
- 强模型负责判断力：结构、教学设计、综合、审核
- 专项模型负责产出：前端、交互 widget
- 你负责目标和学习

最重要的一条：**能用确定性程序完成的事，就不要调用模型。**

### 5. 搭建时不要做的事

- 不要一上来就做「自动化教学系统」；它不是，它只是知识资产流水线；
- 不要做评分系统、模型竞赛、自动进化；
- 不要在没有跑通一个真实 Session 前就扩张；
- 不要为了升级 Harness 而推迟复习——这是最容易犯的错。

---

## 四、怎么用这个 Skill

仓库里的 `skill/review-harness/` 就是把上面那套东西打包成 skill 的样子：

```
skill/review-harness/
  SKILL.md                     ← 给 Qoder 看的总说明（触发词在这里）
  references/
    pipeline.md                ← 逐阶段命令、契约、冷启动流程、坑
    design-decisions.md        ← 设计决策（为什么是现在这样）
    LIVING_DESIGN_PHILOSOPHY.md ← 70hub 设计宪法
  assets/work-order-template.md
  scripts/
    extract_pdf.py             ← 官方 PDF → 逐页文本（冷启动用）
    check_page.cjs             ← 真实浏览器 QA
    fetch_chat_json.cjs, render_chat.cjs  ← 单条 ChatGPT 对话无损归档
```

### 1. 安装与触发

- **Qoder**：把 `skill/review-harness/` 放到 `~/.qoder-cn/skills/review-harness`（或项目级 `.qoder/skills/`），用 `qoderclicn skills list` 确认它在列表里；重启会话或 `/skills reload`；
- **Claude Code**：放到 `~/.claude/skills/review-harness/`（同一套 `SKILL.md` 格式）；
- **Codex / Cursor / Cline / Aider / Gemini CLI 等**：在项目根 `AGENTS.md`（或对应 rules）里写明「做复习资料 / Session 前先读 `skill/review-harness/SKILL.md`」，能跑 Python / Node 脚本、看截图即可（详见本章第 7 节「泛化」）；
- 以后直接说人话就会触发：
  - 「开一个 CS61C 的复习 session」
  - 「把这个 ChatGPT 对话归档一下：https://chatgpt.com/c/...」
  - 「把 raw 里的 182-S04 蒸馏成 review 页并审核」
  - 「帮我规划 CS170 的期末复习并做成 review sheet」

### 2. 四条流程

**A. 归档一条 ChatGPT 对话（无损）**

```bash
node <skill>/scripts/fetch_chat_json.cjs <conversation-id> out.json
node <skill>/scripts/render_chat.cjs out.json out.md
```

> 走专用 Chrome 9222 的已登录会话调 ChatGPT 后端 API，拿到完整分支；比在页面上滚动抓 DOM 可靠（页面会虚拟化截断长回复）。若已登记在 `sessions.json`，直接 `node hx.js archive <ID>` 即可。

**B. Session 全生命周期**

```bash
node hx.js status
node hx.js add CS170-S02 "Graphs"
# 写 work-orders/CS170-S02.md
node hx.js dispatch CS170-S02
# ……你去上课……
node hx.js archive CS170-S02
```

**C. raw → 蒸馏 → Review → 审核 → 组装**

1. `python chunk.py <ID> "<label>"` → 每块生成 `p0k.txt`；
2. 并行 `node q.js ds work/<ID>/p0k.txt work/<ID>` → `notes0k.md`；outline 阶段自动合并为 `notes_all.md`；
3. 写 `configs/<ID>.json` 注册该 Session；
4. PDF：`python pipe.py <ID> outline sections figs assemble audit fix`；
5. Web：`python pipe.py <ID> story webtext widgets build webaudit webfix`；
6. 二轮独立审核：
   ```bash
   python verify.py pdf <ID>-PDF work/<ID>/tex/<tex>.tex --figs work/<ID>/tex/figs --topic "<course topic>"
   python verify.py web <ID>-WEB <ID> <n_sections> --topic "<course topic>"
   ```
   PDF 和 Web 使用不同的 key，避免审稿记录互相覆盖。旧版脚本还可能误用同一路径下的审稿结果。改稿后如需保留旧记录，可换用新的 `TAG` 或 key 再审。
   必须全是 `NO ERRORS`；
7. `python deploy_build.py` 组装 `deploy/<course>/`；`node check_page.cjs deploy/<course>/<slug>.html --pdf deploy/<course>/<course>-<slug>.pdf --shots shots/ --json qa.json` 浏览器验收；门禁通过再发布。

（完整字段、提示词契约、已知坑都在 `references/pipeline.md`。）

**D. 官方材料冷启动（没有教学对话 / 没有 raw）**

比如 CS170：还没学过、也没有 chat 对话，只有官方材料：

```bash
cp -r starter/* <workdir>/ && cd <workdir>
python <skill>/scripts/extract_pdf.py <source_dir> work/CS170-GRAPH/src_txt
# 读材料（乱码/图就渲染 PNG 核对）→ 写 work/CS170-GRAPH/notes00.md（精炼 ≤ ~10K 字符，每条标出处；官方没写的规则绝不编造）
# 写 configs/CS170-GRAPH.json（范围/薄弱点/官方约定写在 extra）
python pipe.py CS170-GRAPH outline sections figs assemble audit fix
python pipe.py CS170-GRAPH story webtext widgets build webaudit webfix
python verify.py pdf CS170-GRAPH-PDF work/CS170-GRAPH/tex/S01.tex --figs work/CS170-GRAPH/tex/figs --topic "CS170 graphs"
python verify.py web CS170-GRAPH-WEB CS170-GRAPH 5 --topic "CS170 graphs"
python deploy_build.py
node check_page.cjs deploy/cs170/graphs.html --pdf deploy/cs170/cs170-graphs.pdf --shots shots/ --json qa.json
```

之后的 outline → sections → audit → fix → verify → QA 与传统流程完全一样（全流程只用 Gemini：outline/audit/story/verify 也由 Gemini 回答；audit 自动按 ≤15.6K 字符分块，连提示词仍 < 17.5K）。仓库的 `examples/cs170/` 就是这条路跑出来的样张。

想少敲命令就直接跑闭环：`python run_all.py CS170-GRAPH all`（或 `pdf` / `web` 分段）——按序执行全部阶段，verify 一旦 FAIL 就自动把失败分片的意见交给 Gemini 出 OLD/NEW 修复、重编译或重建、删旧分片、重审（最多 `--max-rounds 2` 轮），全过之后自动 `deploy_build.py` → `check_page.cjs`；**退出码 0 才表示闭环走完**。中途被杀掉就重跑同一条命令，已完成产物会自动跳过。

### 3. 模型与工具怎么分工（也是省钱/防限流指南）

| 任务 | 交给谁 |
|---|---|
| 全局规划、工单设计 | Master Chat（强模型） |
| 大纲/结构/叙事分镜/数学审核 | Gemini（`pipe.py` 自动以 fenced Markdown 发出） |
| **所有学生可见的最终文字** | Gemini（Neon / Thinking / Chat 模式） |
| 分块笔记、LaTeX 修复、TikZ 图、杂活 | Qoder CLI DeepSeek-Flash（`node q.js ds`） |
| 前端 HTML / 交互 widget | Qoder CLI DeepSeek-Flash（默认，`node q.js ds`），拆小块并行；想先试 GLM-5.3-Flash 就 `WIDGET_MODEL=glm`，太慢/超时（900s）自动回退 DS |
| 确定性任务 | 脚本（`hx.js` / `pipe.py` / `verify.py` / `deploy_build.py` / `check_page.cjs`） |

> 表里是默认实现，不是硬绑定：`q.js` 的模型可用 `QODER_MODEL_DS` / `QODER_MODEL_GLM` 改，强 Chat 可用 `WEB_CHAT_JS` 换成豆包专家模式 / Claude / 任意 API，调度 Agent 换成 Claude Code / Codex 等也照样跑——见本章第 7 节「泛化」。

**省访问的几个习惯**（网页版会限流）：

- `web_chat.js check` 整个任务最多做一次；别反复轮询登录状态；
- 手工给 Gemini 发送若报 `no model picker` 或 `no menu item /Neon/`（选择器改版，例如菜单文本粘连成 `Deeper analysisNeon`），加 `--no-model` 重发（跳过选模型；`pipe.py` / `verify.py` 遇到模型选择失败会自动回退）；
- **看到 `google.com/sorry` 就停手**：这是 Google 的人机验证/限流页，不是脚本坏了。等 30–60 分钟再重跑同一条命令（已完成产物会自动跳过）；千万别循环重试，更别换 GPT；
- 合并提示词：能一次让 Gemini 写完的不要拆成十次；按 section 拆是为了不超 ~20K 字符上限，不是为了多聊天；
- 精简输入：给 Gemini 发精炼 notes / 大纲，不发原始长对话；
- `pipe.chat()` 已有 `out` 就跳过、不重发；不要删掉成功产物重跑；
- `verify.py` 默认走 Gemini，分片 ≤15.6K 字符（连提示词 < 17.5K，上限 20K 留边际），别把同一个东西审两遍；
- **只用 Gemini**：ChatGPT 无额度，`pipe.py` / `verify.py` 默认 Gemini-only（`ALLOW_GPT` 默认 0，不会调用 ChatGPT）；
- **Gemini 输入上限 ~20K 字符**：`notes00.md` 要精炼到 ≤ ~10K 字符（outline 会整段发它），`outline.md` ≤ ~1,100 词；audit / webaudit 自动分块（≤15.6K），verify 分片 ≤15.6K；
- Qoder CLI 报 403 就是配额到了，停掉那条线，过一会再跑。

### 4. 从一门新课冷启动时的注意事项

- 官方材料里的图、表格、公式常常抽不出来或乱码：渲染成 PNG 看原图，不要靠猜；
- 考试规则（cheat sheet 大小、计算器、考纲范围）只写官方写明的；**没写就注明未说明**；
- 范围要收：用户说「Lec 10 和 HW 5 里跟 MST 相关的部分」，就只要 MST，不要顺手把 Huffman 也做了；
- 不要把旧课程的标题/副标题/section 数带进新页面——它们都在 `configs/<ID>.json` 与模板占位里。

### 5. 常见坑速查

- **Gemini 模型选择失败**（`no model picker` / `no menu item /Neon/`）→ 加 `--no-model` 重发（`pipe.py` 自动回退；或 `WEB_CHAT_JS` 指向把 picks 改成 `[/Neon/]` 的副本）；
- **`google.com/sorry` 限流** → 停手等 30–60 分钟再续跑；`pipe.chat()` 会直接抛清楚的限流错，不会傻重试；
- **残留锁 `.lock-gemini`** → 被强杀的后台任务会留下锁；新版按 PID 自动回收死锁（也可确认无进程后手删 `.lock-*`）；
- **别把整条流水线塞进一条后台命令跑超过 1 小时** → 分阶段跑（PDF 一段、verify 一段、Web 一段），被杀后重跑同一命令会跳过已完成产物；
- **widget 默认走 DeepSeek-Flash**（实测 GLM-5.3-Flash 10+ 分钟/条甚至 20 分钟无输出，DS 并发 3 约 24 分钟出齐 4 个且过审计/QA）→ 想试 GLM 设 `WIDGET_MODEL=glm`，单次超时（默认 900s）自动回退 DS；
- **Gemini 回复夹带 `Show code` / `Gemini said`** → `pipe.chat()` 已自动清掉；
- **story.md 超过 ~2,600 词** → `pipe.py` 会打印 warning（原 1,400 词目标装不下 7 节分镜 + 4 个 widget 规格），它会被整段塞进每条 webtext prompt，太长就精简 Guardrails；
- **widget 的审计边界** → `webaudit`/`verify web` 审 widget 的渲染可见文本 + 控件 + spec 数值验收用例（不把 JS 源码发给 Gemini）；行为正确性靠 `check_page.cjs` 的 `widgets_smoke`；若审计指出 widget 显示文本有错而 OLD/NEW 对不上（MISS），就手改 `W*.html` 后删掉那一片 verify 产物重审；
- **不要用 GPT**：不要设 `ALLOW_GPT=1` / `NO_GPT=0`；ChatGPT 不可用不影响流程；
- **Gemini 输入 > ~20K 字符会拒绝** → 按 section 拆、发精炼笔记；
- **tectonic** 用 `TECTONIC` / `TECTONIC_CACHE_DIR` 指定（默认找 `D:/miniconda/Library/bin/tectonic.exe`，找不到就用 PATH 里的 `tectonic`）；
- **raw 永不覆盖**：分支变了就留旧档（`hx.js` 会自己改名保留）；
- **公开版脱敏**：不出现个人信息、私人对话、学习进度、`USER #n`；学生困惑写成通用 Pitfall；
- **审核门禁**：`work/verify/*.audit.md` 全部 `NO ERRORS` 才发布；没通过就修，不要嘴硬；改完记得删掉旧的分片产物（`pipe.chat()` 见到已有输出会跳过）再重审。

### 6. 一次实测的教训（CS170 泛化测试）

这套流程不是纸上设计出来的——真让一个「只见过 skill」的新会话去做 CS170 Graphs，踩了这些坑，然后都补进了脚本和文档：

- **GPT 突然没额度了** → 全流程改成 Gemini-only（`ALLOW_GPT=0`；大纲/审计/分镜也由 Gemini 用 fenced Markdown 回答）。不再有「备用模型」。
- **Gemini 页面改版让选模型的旧正则失效**（菜单文本变成 `Deeper analysisNeon`）→ 选择失败自动 `--no-model` 重发。
- **输入太长会被拒** → 给 outline/story 设 17.5K 硬上限并直接报错，audit/verify 自动分块。
- **后台任务被超时杀掉留下锁，下一轮干等** → 锁记 PID，死锁自动回收。
- **发送太密被 Google 拦进 `google.com/sorry`** → 立刻停手等冷却，不循环重试。
- **GLM 生 widget 太慢** → `widgets` 默认改走 DeepSeek-Flash（`WIDGET_MODEL=glm` 可先试 GLM，超时自动回退）。
- **Gemini 回复里混进 `Show code` / `Gemini said`** → 落盘前清洗。
- **agent 亲自改了一句 LaTeX**（G5.2 上界收紧）→ 记在测试记录里：能走 `pipe.py fix` 就交给 Gemini，手工最小编辑只作兜底。
- **闭环没闭上**（verify FAIL 要人接手、widget 不在审计里、QA 不点控件）→ 补了 `run_all.py`（verify 失败自动修→重审→组装→QA，最多 2 轮）、`webaudit`/`verify web` 纳入 widget 渲染文本/控件/规格（`wtext.cjs`）、`check_page.cjs` 增加 `widgets_smoke`（拉 range、点按钮不许报错且应重渲染）。

完整记录（每轮做了什么、卡在哪、改了什么）见 `docs/TESTING.md`。

### 7. 泛化：换 Agent、换 Chat、换本地模型

流水线只认**三个角色**，不认厂商。默认配置是作者的环境，但换掉任何一个都只改配置或换一个薄适配器，不动 skill 和流水线逻辑：

| 角色 | 干什么 | 默认实现 | 可以换成 |
|---|---|---|---|
| 调度 Agent | 读 skill、跑脚本、看日志与截图、修版式 | Qoder | Claude Code、Codex CLI、Cursor、Cline、Aider、Gemini CLI…… |
| 强 Chat | 所有要发表的句子 + 结构化阶段（outline / audit / story / webaudit / verify） | Gemini 网页版 + `web_chat.js` | 豆包专家模式、Claude、ChatGPT、Kimi、DeepSeek 网页版，或任意 API |
| 本地模型 | TikZ 图、交互 widget、杂活 | Qoder CLI + `q.js`（DeepSeek-Flash / GLM） | 任何 CLI 模型，写个 10 行 wrapper |

**换强 Chat（以豆包专家模式为例）**：`WEB_CHAT_JS` 指向你的适配器即可。适配器只要做到——把 `<prompt-file>` 发给模型，把回复写进 `<out-file>`，stdout 打印一行含 `SAVED`：

```
node <adapter> send <site> <prompt-file> <out-file> --timeout <min> [--title t | --delete] [--no-model]
```

- `<site>`：`gemini` = 正文/审计通道，`gpt` = 结构化 Markdown 通道（outline / audit / story / webaudit / verify）。默认 `ALLOW_GPT=0` 时管道把两者都路由到 `gemini` 并要求 `~~~markdown` 围栏（自动剥）；适配器**可以无视 site** 固定转发给豆包专家模式，也可以按 site 路由给两个不同模型。
- `--delete` / `--title` / `--no-model` 不支持的参数忽略即可；退出码非 0 或没写文件 = 失败（管道会重试或报错）。
- 模型输入上限不同就调 `pipe.py` 顶部的 `MAX_PROMPT`（默认 17500）与 `split_chunks(..., 15600)`，`verify.py` 分片也是 15600；上限更大可以不动。
- 最小骨架：

```js
// my_chat_adapter.js — WEB_CHAT_JS=/abs/path/my_chat_adapter.js python pipe.py CS170-GRAPH outline
const fs = require('fs');
const [, , cmd, site, promptFile, outFile] = process.argv;
const prompt = fs.readFileSync(promptFile, 'utf8');
(async () => {
  const reply = await callYourModel(prompt, site);   // 豆包 API，或 Playwright 打开豆包网页选「专家」模式取回答
  fs.writeFileSync(outFile, reply, 'utf8');
  console.log('SAVED ' + outFile);
})();
```

**换本地模型**：`node q.js <lane> <prompt-file> [workdir]` → stdout 输出答案。`ds` / `glm` 两条 lane 分别取 `QODER_MODEL_DS` / `QODER_MODEL_GLM`（默认 `DeepSeek-Flash` / `GLM-5.3-Flash`），别的名字原样当模型 id 传给 CLI；`QODERCLICN` 指定 CLI 可执行文件，`QODER_TIMEOUT`（毫秒）设超时。换 CLI（Claude Code / Codex / Gemini CLI / Ollama）就把 `q.js` 这 10 行 wrapper 重写一下；`WIDGET_MODEL` / `WIDGET_TIMEOUT` 控制 widget。

**换调度 Agent**：skill 里全是普通 shell / Python / Node 命令，不依赖 Qoder 专有能力；`hx.js`（ChatGPT 会话分发/归档）是可选的，官方材料冷启动不需要它。

完整契约（`site`、`SAVED`、格式约定、边界）见 `skill/review-harness/references/pipeline.md` §11。

---

## 五、我们的产品形态

### 1. 两层产物

**私人知识资产（不公开）**

- 原始教学对话 `raw/`
- 蒸馏笔记 `notes*.md`（带 `USER #n` 引用、理解障碍、worked examples）
- 学习状态：Mastered / Covered / Deepening Backlog
- 职业方向拓展与完整研究记录

**公开 Review（可以给同学/学弟学妹看）**

- 只保留经核验、适合分享的教学叙事与知识结构

### 2. 三种公开形态

**① Review Sheet（PDF）**

- 双栏、10pt、短条目、可直接打印/手抄
- 星标 `★` 标出 cheat-sheet 候选
- `Pitfall / Why / Example` 标签
- 小而清楚的黑白 TikZ 图
- 由强模型出结构 + Gemini 写正文 + Qoder DeepSeek 画图 + tectonic 编译 + 强模型审计 + Gemini 最小修复

**② Interactive Review Page（HTML）**

- 一条叙事线的滚动学习页——不是幻灯片，也不是刷题 App
- 字体 Times New Roman；数学统一 MathJax SVG；正文 18px / 移动 17px / 1.5 行高
- **Question-first + 滚动揭示**：先看到完整问题；向下再滚 ≥28vh（手机 24vh）且答案顶部越过视口 62% 时揭示一次；不用大段空白；向上滚不重复动画；`prefers-reduced-motion` 直接显示
- `beat` 逐块出现，动效服务数学关系
- 可交互 widget：720px 宽以内、无第三方库、每个都有教学目的和数值验收用例
- 390px 移动端无横向溢出；0 JS 错误；真实浏览器验证（`check_page.cjs`）

**③ Review Hub（70hub 形态）**

更大的产品形态，用于一整个学期的课程：

- **Student Mode**：4 步 onboarding → 诊断 → 个性化路径 → 首页只显示当前 Work Order → 完成庆祝 → Depth Offer → 自适应重规划
- 课程内容：Master Quiz（17 主题 × L1–L3 = 51 关）、Genesis、Capability Bank、Connection Bank、Formal Proof、Synthesis
- **Developer Mode**：9 个标签页（Overview、Registry、DAG、Work Orders、Prompts、Planner、Specs、Evidence、Export）
- **证据系统**：opt-in 三档（none / local / share），append-only、SHA-256 哈希链、每日快照与 manifest
- 设计哲学与视觉验收见 `docs/LIVING_DESIGN_PHILOSOPHY.md`

### 3. 产品流水线（一图流）

```
Master Chat 工单（或官方材料冷启动）
  → 独立教学 Chat（用户 + 强模型）→ Archive（hx.js 无损归档 raw/）
  → Map（DeepSeek-Flash 分块笔记 / 官方材料蒸馏）
  → Outline / Storyboard（Gemini）
  → Sections（Gemini 写全部学生可见正文）
  → Figures / Widgets（Qoder DeepSeek / GLM）
  → Assemble + tectonic / build.py
  → Audit + Fix（强模型审计 + Gemini 最小修复）
  → Verify（独立二轮，必须 NO ERRORS）
  → deploy_build.py → check_page.cjs 真实浏览器 QA → Review Page / PDF
```

### 4. 已经上线的实例

- **CS61C**：<https://www.ocf.berkeley.edu/~lucashan/cs61c/>
  number-representation · c-memory · risc-v · datapath-pipeline · cache-virtual-memory · parallelism · cheat-sheet
- **EECS 182**：<https://www.ocf.berkeley.edu/~lucashan/cs182/>
  optimization · training-practice · architecture · attention · post-training · generative-models · practice
- **CS61B**：<https://www.ocf.berkeley.edu/~lucashan/cs61b/>
  search-trees · hashing-tries · sorting
- **CS70 Final Review Hub（70hub）**：<https://lucas-shuo-han.github.io/cs70/>
  Student Mode + Developer Mode + 证据系统；M1 通过创意总监终审 28/30
- **CS170（skill 泛化测试样张）**：<https://lucas-shuo-han.github.io/cs170/>
  样张与完整记录见仓库 `examples/cs170/` 与 `docs/TESTING.md`

### 5. 质量红线

- 内容只有两种审计结论：`NO ERRORS` 或者继续修
- 不编造：引用 `USER #n` / 官方材料必须有出处
- 公开脱敏；私人材料不放出去
- 真实浏览器验证（字体、MathJax、动画、移动端、无报错）
- 不回归：已有页面/资产不被新改动破坏
- 停止规则：数学正确、学习目标达成、交互可靠、视觉达标、无重大回归——就停，不无限抛光

---

## 附录 A：15 分钟做出第一张 Review（清单）

- [ ] 选一个你刚学完的模块（先别选最难的）
- [ ] 有 1–2 份真实材料：课程讲义/HW/你自己的一段教学对话
- [ ] 写下 3–5 条你确实没弄懂的薄弱点
- [ ] 跑完整闭环：材料 → 笔记 → 大纲 → sections → audit → fix → verify
- [ ] 打开页面读一遍，检查：字体、公式、问题是否先于答案、手机宽度、有没有错
- [ ] 记下次要改的地方 → 改 skill/流程，而不是临时手动修

## 附录 B：术语表

| 术语 | 意思 |
|---|---|
| Session | 一次约 90 分钟的完整学习单元，一个独立对话 |
| 工单（work order） | 发给教学对话的完整任务说明 |
| raw | 原始教学对话归档，只读 |
| L1–L3 | 教学深度：快速激活 / 迁移问题 / 深度推导 |
| D1–D4 | 掌握深度：了解 / 解释 / 独立实现 / 工程应用 |
| Mastered / Covered / Deepening Backlog | 学完后的自动三分 |
| verify | 独立二轮审核，输出 `NO ERRORS` 才能发布 |
| deploy | 组装好、可发布的静态目录（HTML + PDF + index） |

## 附录 C：FAQ

**Q：我只想要一份 PDF 复习小抄，也要搞这么多东西吗？**
A：不用。只做「材料 → 大纲 → sections → audit → fix → verify」这条最短路径，10 分钟也能出第一版。

**Q：没有教学对话（比如 CS170 还没开始学）能用吗？**
A：能。把官方 PDF 当输入做材料蒸馏（见第四节 流程 D）。

**Q：为什么一定要单独开对话？**
A：一个 Session 一个对话，天然就是独立的知识资产单元；不用事后从几十万字的巨型对话里猜边界。

**Q：我能不能把所有东西都丢给最强的模型一步生成？**
A：那就变成普通 AI 写作了。这套流程的价值在于：结构由强模型判断、正文由 Gemini 写、图/代码由专项模型做、每一步都有独立审计，而且原始记录可追溯。

**Q：为什么说「不要让 Harness 建设取代复习」？**
A：因为我们真的这么干过。而且差点在考前一天还在调渲染。
