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

## 里面有什么

| 路径 | 内容 |
|---|---|
| `MANUAL.md` | **说明书**：怎么规划、怎么复习、怎么搭 Harness、怎么用 skill、产品形态长什么样 |
| `skill/review-harness/` | 可安装的 Qoder / Claude Agent Skill（`SKILL.md` + references + assets + scripts） |
| `starter/` | 最小可跑脚手架：分发/归档/蒸馏/审核/组装/浏览器验收脚本与设计系统（`hub.css`/`hub.js`） |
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

# 2. 读说明书
#    MANUAL.md：第一章规划，第二章复习，第三章搭 Harness，第四章用 skill，第五章产品形态

# 3. 直接说人话触发
#    「开一个 CS61C 的复习 session」
#    「把这个 ChatGPT 对话归档：https://chatgpt.com/c/...」
#    「把 CS170 的 Graphs 做成 review sheet + 网页版，走审核」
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
