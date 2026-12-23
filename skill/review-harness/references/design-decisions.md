# 设计决策：为什么是现在这个样子

这套东西不是一开始就设计好的。它是一次次在期末复习现场「被逼出来」的——
几乎每一条规则背后，都有一个踩过的坑。这里把决策和理由记下来，方便你改的时候知道哪些能改、哪些不能。

## 一、学习战略：先搞清楚「为什么学」

### 1. 以点带面：课是入口，能力是主线

不要把「复习四门课」当成四件互不相干的事。把它们串成主干：

| 课程 | 顺势连到的方向 | 学到什么程度 |
|---|---|---|
| 数据结构（61B） | 算法设计、算法题、面试 | 深入掌握 |
| 计算机组成（61C） | 操作系统、GPU、AI Infra | 面试级 + 工程直觉 |
| 机器学习（182） | ML、Transformer、LLM、RL | 专业级 |
| 离散数学与概率（CS70/170） | 算法、概率统计、随机算法 | 查漏补缺 |
| 计算机网络 | 暂时搁置 | 遇到 NCCL/RDMA 再学 |

但「以点带面」很容易变成「无限扩张」。所以加两条硬约束：

> **考纲是覆盖约束，真实问题是叙事主线，职业能力是长期出口，自主推导是教学方式。**

考纲之外再有意思的东西，也不能抢走期末复习的时间；吃不下的大饼放进「寒假 Backlog」。

### 2. 优先级：P0 到 P4

时间不够的时候，不是所有东西都同等重要：

- **P0** 考纲覆盖、建立完整框架
- **P1** 核心原理、公式、典型题、独立纸笔解题
- **P2** 综合解题、真题、面试迁移
- **P3** Hard Mathematics、复杂证明、手撕实现（选择性延期）
- **P4** 超纲知识与研究（寒假再说）

### 3. 三轮复习：把「覆盖」和「深度」在时间上解耦

- **Coverage（把书读薄）**：按 Session 推进，建知识地图、理解核心思想、打通连接。允许有些地方只是 Covered。
- **Consolidation（把书读厚）**：只剩时间才启动专项工单，攻复杂数学和薄弱点。
- **Exam Preparation**：PDF、Cheat Sheet、真题，恢复记忆和解题熟练度。

没有时间就**直接从第一轮跳进第三轮**。生成的 PDF 可以补 coverage，但补不了独立解题——考前必须做真题。

### 4. 双轨分级：L1–L3 与 D1–D4

| 维度 | 分级 | 回答的问题 |
|---|---|---|
| 教学深度 | **L1** 快速激活 / **L2** 迁移与陌生问题 / **L3** 深度自主推导 | 这一次我要花多少精力？ |
| 掌握深度 | **D1** 了解 / **D2** 独立解释 / **D3** 手撕·独立实现 / **D4** 工程应用 | 最终要学到什么程度？ |

两者正交：目标高 ≠ 成本高。已经会写的东西可以 D3 目标却用 L1 跳过；一直没搞懂的难点值得为它花一次 L3。

### 5. 认知资源止损

自主推导是高耗能活动，不是默认教学方式：

- 每个 Session 最多 1–2 次 L3；
- 已会不重复验证；
- 普通卡住 3 分钟给提示，非核心证明 5 分钟直接讲解；
- 疲劳时切低耗能模式；
- 追求的是**单位精力的学习收益**，不是每道题的学习收益。

### 6. 自动三分与降级

每次 Session 结束自动给 **Mastered / Covered / Deepening Backlog**，不要求用户自己总结。
Session 完成 ≠ 全部掌握，但也不必等全部掌握才允许 Session 完成。

期末临近时要敢于降级：职业拓展与 Harness 建设全部冻结；一句话——
「寒假是用来把书读厚的，期末这几天是用来把考试考完的。」

---

## 二、REVIEW-HARNESS：极简的个人知识资产系统

### 1. 定位

不是自动化教学系统，而是**个人学习的知识资产生产系统**。
教学发生在用户与 AI 的真实交互中；Harness 只负责教学前的组织，以及教学后的回收、整理、审核与发布。

### 2. 核心原则：One Session, One Chat, One Archive

一个 Session = 一个独立教学对话 = 一个独立知识资产单元。

### 3. 四个角色

Master Chat（全局规划、工单）→ 独立教学 Chat（一场一个对话）→ Local Coding Agent（归档、蒸馏、生成、审核、发布）→ Review Hub（私人资产 / 交互式 HTML / PDF）。

### 4. 状态机与三个核心资产

`sessions.json` 唯一状态源：`planned → dispatched → studied → archived → distilled → published`。

核心只有三个：`sessions.json`（学了什么）、`routing.json`（什么任务交给谁）、`prompts/`（每类任务的执行规范）。
其余都是目录：`work-orders/`、`raw/`（只读）、`work/<ID>/`、`deploy/`。

### 5. 九阶段流水线

Dispatch → Learning → Archive → Map（弱模型）→ Reduce（强模型）→ Design → Build → Verify → Publish。

### 6. 模型路由哲学

- 确定性任务用程序；
- 批量阅读、初步提取用弱模型；
- 教学、复杂推理、综合、审核用强模型；
- 前端与交互用专项模型；
- 浏览器与本地文件操作交给 Agent；
- **高价值知识必须能回查原文，不能只依赖弱模型摘要**。

不建动态调度器、模型竞赛、评分系统或自动进化。V2 的静态路由（具体工具可替换）：

| 任务 | 角色 |
|---|---|
| 分发 / 归档 / 编译 / 验证 / 部署 | 脚本 |
| 大纲、结构、叙事分镜、数学审核 | 强模型（ChatGPT High；不可用时回退 Gemini） |
| 全部学生可见正文 | 写作模型（Gemini） |
| 分块笔记、LaTeX 修复、TikZ 图、杂活 | 快模型（Qoder CLI DeepSeek-Flash） |
| HTML 前端 / 交互 widget | 前端模型（Qoder CLI GLM） |
| 收集、调度、转发、浏览器测试、证据 | 本地 Agent（只做这些，不重度写作） |

### 7. 内容与脱敏

- 学生可见文本不提及对话或 `USER #n`；学生困惑写成通用 Pitfall；
- `USER #n` 引用只留在私人笔记；
- 超出对话/材料范围的补充用 `[+]` 标记；
- 不编造轮次与出处；原始考题保持原文。

---

## 三、70hub：产品形态与设计宪法

70hub 是更大的课程级产品（Student Mode + Developer Mode + 证据系统）。它的设计宪法被完整复用到每张 Review 页上：

- **Backend richness, frontend simplicity**；Return on Time；Exploitation over Exploration（复用真题与熟悉对象）；Human-Centered Learning（不制造落后感、每个任务都庆祝、可随时停止）；Honest Estimates；Less, but Better；Motion With Meaning；Respect Student Agency。
- **字体不变量**：正文与标题统一 Times New Roman；数学统一 MathJax SVG，不混排 Unicode/LaTeX 近似。
- **Question-First + Scroll-to-Reveal**：先完整呈现问题；向下再滚 ≥28vh（手机 24vh）且答案顶部越过视口 62% 时揭示一次；不用固定大段空白；向上滚不重复动画；reduced-motion 瞬间显示；打印前全部展开。
- 协作协议：**Chat Thinks, Agent Executes**；Agent 不得自行发明学生可见文案；改共享设计系统后必须真实浏览器复检，指标不变好就回滚（`ds_fix.py`）。
- 有停止规则：数学正确、学习目标达成、交互可靠、视觉达标、无重大回归——就停。

完整版见 `docs/LIVING_DESIGN_PHILOSOPHY.md`。

---

## 四、实现层的经验（都写进了脚本）

- **`raw/` 永不覆盖**：`hx.js` 在对话分支变化时保留旧归档；
- **PDF 流水线**：`outline`（强模型）→ `sections`（Gemini 逐节写 LaTeX）→ `figs`（快模型画 TikZ）→ `assemble` + tectonic → `audit`（强模型，A 确定错误 / B 值得修正 / F 图）→ `fix`（Gemini 按 OLD/NEW 最小修复）；
- **Web 流水线**：`story`（强模型分镜）→ `webtext`（Gemini 逐节写 HTML）→ `widgets`（GLM 写无依赖 widget，720px 宽、附数值验收）→ `build` → `webaudit` → `webfix`；
- **独立二轮审核 `verify.py`**：只报「确实错误或会误导考试」的内容；无错必须精确回答 `NO ERRORS`；默认走 Gemini，避免二次消耗 ChatGPT；
- **发布门禁**：所有 `work/verify/*.audit.md` 含 `NO ERRORS` 才 `deploy_build.py` → 上传 → `curl` 检查 200；
- **模型调用细节**：Gemini 输入 > ~20K 字符会拒 → 按 section 拆、只发精炼笔记；ChatGPT 6–20K 字符可能超时 → pad 或粘贴，回复用 `dump.js` 回读 API 拿干净公式；Gemini 页面没有模型选择器时加 `--no-model`；Qoder CLI 403 = 配额到了。
- **省访问（防限流）**：合并提示词、按上限而不是按小节拆、不反复轮询状态、不重复审核、给精炼笔记而不是原文。

---

## 五、踩过的坑（别重蹈覆辙）

1. **建设进度 ≠ 掌握进度**。花了好几天做出 DAG、90 个模块、双模式的巨型 Hub，自己却几乎没消费过。工具服务于学习，不是反过来。
2. **Selection bias**。第一场总选最熟的模块，后面的新模块会慢 2–3 倍；规划要留余量。
3. **没有停止规则**就会无限抛光。先写停止条件，达标就停。
4. **不脱敏**就会把私人对话和进度写进公开页面。
5. **不给证据**的成功声明不算数：审计文件、真实浏览器 QA、`curl 200` 才是证据。
