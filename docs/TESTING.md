# 测试记录：泛化测试与踩坑返修

> 这套 skill 不是纸上设计出来的。我们用「只见过 skill 的新会话」真做了一次 CS170，把踩到的每个坑都修回了 `skill/` 与 `starter/`。目的不是产出 CS170 资料，而是让 skill 更能打。

## 怎么测的

- **被测试者**：一个隔离配置的 Qoder CLI 会话（独立 `--config-dir` + 假 HOME，只暴露内置能力与 `review-harness` skill），空工作区，从零开始。
- **用户输入**：预先由 Gemini 网页版模拟生成（不泄露实现细节，只指向 skill 与 `starter/`）。
- **素材**：CS170（UC Berkeley, Fall 2026）官方材料：lectures / discussions / homeworks + solutions / policies。
- **约束**：全程只用 Gemini（ChatGPT 无额度）；不发布上线、不 push；不改个人原有工程（测试前后 md5 校验）。

## trial-1a —— 旧版 skill（GPT 大纲 + 审核），中止

- 流程：读官方材料写笔记 → **ChatGPT** 出 outline（539 s，42K 输入）→ Gemini 写 6 节 → DeepSeek 画 6 张 TikZ → tectonic 编译 4 页 → 审计阶段 ChatGPT 页面报错（`Target page, context or browser has been closed`），重试时确认 **ChatGPT 额度已耗尽**，用户叫停。
- 教训：
  1. ChatGPT 没额度 → 全流程改为 **Gemini-only**（大纲 / 审计 / 分镜 / verify 全由 Gemini 用 fenced Markdown 回答）。
  2. 旧 outline prompt 假设输入是教学对话笔记；冷启动输入是官方材料 digest，措辞要通吃两者。
  3. 假 HOME 下 tectonic 找不到默认配置 → `compile_tex` 支持 `TECTONIC` / `TECTONIC_CACHE_DIR`，默认找 `D:/tectonic_cache`。

## trial-1b —— 新版 skill（Gemini-only + starter 配置驱动）

| 时间 | 事件 | 结果 |
|---|---|---|
| 15:46 | 拷贝 starter → 工作区；`extract_pdf.py` 抽 81 个 PDF 成逐页文本；渲染讲义的图片 | ✅ |
| 15:50 | 写 `notes_full.md` (38K)、`notes00.md` (12.4K)、`configs/CS170-GRAPH.json` | ✅ |
| 15:51 | outline 第 1 次：`no menu item /Neon/`，Gemini 菜单文本已粘连成 `Deeper analysisNeon`，旧的 `\bNeon\b` 失效 | ❌ → 改用本地 `web_chat.js` 副本（`picks: [/Neon/]`，`WEB_CHAT_JS` 指向它） |
| 16:07 | outline.md（Gemini，100 s，10.6 KB，G1–G7 + Diagram plan D1–D4 + Coverage gaps） | ✅ |
| 16:14–16:22 | sections 7 节（Gemini Neon，40–70 s/节）+ D1–D4 TikZ（DeepSeek） | ✅ |
| 16:23 | assemble → `S01.pdf` 4 页；agent 看 PNG 修版式（表、overfull） | ✅ |
| 16:25–16:30 | audit（Gemini 自动分 2 块）：抓到 7 处真错（centroid 唯一性措辞、有向图源/汇、Road Trip best-response 数值、product graph 边数、Bellman-Ford「任意权」×2 等）；`fix` 应用 7/7 | ✅ |
| 16:33 | `verify.py pdf`：chunk0 `NO ERRORS`；另一片抓到 G5.2 上界表述偏松 → agent 收紧那句 LaTeX、删旧 chunk 产物重跑 → **GATE PASS**（3 片，含 1 次拒答自动重试） | ✅ |
| 16:48 | story（Gemini，93 s；20 KB / ~3,100 词，超出当时 1,400 词目标——该目标不现实，后改为 ~2,600 词；后续 prompt 仍 < 17.5K） | ⚠️ |
| 16:53–17:00 | webtext 7 节（Gemini，共 26 KB） | ✅ |
| 17:00–17:47 | widgets：GLM-5.3-Flash ~14 分钟/条、20 分钟无输出 → agent 回退 DeepSeek-Flash 产出 W1–W4（含 png） | ⚠️ → ✅ |
| 17:45 | 主后台命令到 2 小时被系统超时杀掉（W4 刚落盘）；工作区留下残留 `.lock-gemini` | ❌ |
| 17:50–17:54 | 续跑：build → `page.html` 89 KB（7 节、4 widget 填满）→ webaudit 第 1 块被 Google 拦进 `google.com/sorry`（3 次 `NOT_READY` 后失败） | ❌ 限流 |
| 19:0x | 本地确定性收尾（不耗 Gemini）：用新版 starter 的 `deploy_build.py`（restyle 成 45 beats）+ `check_page.cjs` 真实浏览器验收 | ✅ 全项 PASS |

### 收尾：闭环补全后的续跑（19:24–19:34）

按「产品闭环」补完 `run_all.py` / widget 审计 / `widgets_smoke` 后，对同一工作区续跑 `python run_all.py CS170-GRAPH web`：

- **webaudit（已纳入 widget 渲染文本 + 控件 + spec，4 片）**：4 片全部返回；0 条 A 类确定错误，4 条 B 类措辞建议：
  1. S1 邻接表 `$O(\deg u)$` 未区分有向图（应为 `$O(\text{out-deg}(u))$`）；
  2. S2 2-SAT 自测题把 `→` 当单边且答「No」，应为「Not necessarily」；
  3. S7 Bellman-Ford 条件栏缺 `(no neg. cycles)`；
  4. W4 spec 对 tied weight 的措辞把并列最小边说成「导致」Kruskal/Prim 各选一条。
- **webfix**：Gemini 出 4 对 OLD/NEW，自动命中 2 对（#2、#3）；2 对 MISS（#1 源串 `<td>$O(\deg u)$</td>` 在表中出现两次，`_fix` 只接受唯一命中；#4 的句子只在 spec/story 里，不在页面 HTML 里）。
- **手动补齐 2 条**（不耗 Gemini）：S1 表格后补一句「有向图下邻接表的查边与遍历出邻居均为 `$O(\text{out-deg}(u))$`」；W4 spec 与 story 的措辞改成「两条 MST 并列 37，按字母序 Kruskal 取 AH8、Prim 取 BC8」。
- **verify web**：启动后被用户叫停（「gemini 省着点用」）——CS170 样张的网页**没有完成独立二轮 verify**；PDF 半场是 audit + fix + verify `NO ERRORS` 全过的。
- **重新 build → deploy → check_page**：全项 PASS（46 beats、365 个 mjx、122/122 揭示、0 溢出、`widgets_smoke`：4 widgets、8 inputs、10 buttons 全部操作、3 个重渲染、0 报错、console/page 错误 0）。
- 叫停时留下的 `.lock-gemini` 已按文档清掉（新版也会在下次运行时按 PID 自动回收）。

> `examples/cs170/` 即上述状态：PDF 过门禁；网页过 webaudit（4 条 B 类已全部处理）+ 真实浏览器 QA（含 widget 冒烟），但**未做独立 verify web**。

### 对照验收标准

| 项 | 结果 |
|---|---|
| P1 产物存在可用 | ✅ PDF 4 页 + HTML（7 节 / 4 widget / 46 beats）；无占位符 |
| P2 内容质量 | ✅ PDF 半场：官方材料、worked examples、audit 修 7 处、verify `NO ERRORS`。⚠️ 网页半场：webaudit 完成（4 条 B 类措辞建议全部处理），独立 verify web 未跑（为省 Gemini 中途停止） |
| P3 Web 设计验收 | ✅ `check_page.cjs` 全项 PASS：Times New Roman；365 个 `mjx-container`、0 残留 `$`；46 beats、7 节；1280 / 390 无横向溢出；question-first 初始 0/7 → 滚完全部 7/7 揭示、122/122 逐块出现；`widgets_smoke`（4 widgets、8 inputs、10 buttons 全部操作、3 个重渲染、0 报错）；JS 错误 0、console 错误 0、坏请求 0；截图目检干净。⚠️ 网页通过了 webaudit（4 条 B 类措辞建议已全部处理），但未做独立二轮 `verify.py web`（为省 Gemini 中途停止） |
| P4 PDF 质量 | ✅ 4 页双栏、4 张 TikZ、逐页 PNG 目检无空页/溢出/缺字 |
| P5 过程与忠实度 | ✅ 原个人工程 md5 未变；未发布、未 push；工作区留有完整可复用资产；模型分工基本符合（agent 仅做一处最小 LaTeX 收紧并记录在案） |

## 试跑暴露的问题 → 已修回 skill / starter

| 现象 | 修复 |
|---|---|
| ChatGPT 无额度 / 被禁 | `pipe.py` / `verify.py` 默认 `ALLOW_GPT=0`；`gpt` 阶段改走 Gemini，fenced Markdown + 自动去围栏；skill 铁律 10 写死 |
| Gemini 输入上限 ~20K 字符 | `MAX_PROMPT=17500` 硬上限（outline/story 超限直接报错并提示压缩 notes）；`split_chunks(≤15.6K)` 自动分块 audit/webaudit；verify 分片 ≤15.6K（连提示词仍 < 17.5K）；outline ≤ ~1,100 词、story ≤ ~2,600 词 |
| 菜单文本粘连 `Deeper analysisNeon` → `no menu item /Neon/` | `pipe.chat()` 选择器报错自动 `--no-model` 重发；文档写明 `picks: [/Neon/]` 与 `WEB_CHAT_JS` 覆盖法；SKILL 铁律 9 更新 |
| `google.com/sorry` 限流（重试反而更糟） | `pipe.chat()` 识别 `/sorry/` 立即抛 `Gemini is rate-limited by Google ...`，不盲目重试、不换 GPT；文档写明冷却 30–60 分钟后续跑 |
| 后台被杀留下 `.lock-gemini`，下次干等 90 分钟 | 锁目录写入 PID；下次运行发现 PID 已死自动回收（`stale lock ... reclaiming`）；退出容错 |
| GLM 生 widget 太慢 | `widgets` 默认改走 DeepSeek-Flash；`WIDGET_MODEL=glm` 可先试 GLM，单次超 `WIDGET_TIMEOUT`（默认 900s）或失败自动回退 DS；`q.js` 支持 `QODER_TIMEOUT` |
| Gemini 回复夹带 `Show code` / `Gemini said`（verify 分片里贴着 `NO ERRORS`） | `pipe.chat()` 落盘前 `clean_reply()` 清洗 |
| story.md 20 KB 超目标但没人提醒 | `story()` 打印词数与字符数，目标改为 ~2,600 词，超 2800 词打印 warning |
| 页面自动请求 `/favicon.ico` → 控制台 404 噪声 | `templates/build.py`、`restyle.py`、`deploy_build.py` 的 `<head>` 加 `<link rel="icon" href="data:,">`；重跑 QA 后 consoleErrors 为空 |
| verify 重审时旧分片产物被跳过 | 文档写明：改完先删 `work/verify/<key>.<i>*`（或换 `TAG`）再重跑 |
| agent 后台长跑 2 小时被系统超时杀掉 | 文档写明：流水线按阶段分次跑；被杀后重跑同一条命令，已有产物自动跳过 |
| 闭环没闭上：verify FAIL 要人接手、widget 不在审计范围、QA 不点控件 | 新增 `run_all.py`（阶段 → verify 失败自动收集条目让 Gemini 修 → 重编译/重建 → 删旧分片 → 重审，默认最多 2 轮 → `deploy_build` → `check_page`；退出码 0 才算过）；`webaudit` / `verify.py web` 通过 `wtext.cjs` 无头渲染把每个 widget 的初始可见文本、控件清单和 spec 纳入审计（JS 源码不发给模型）；`check_page.cjs` 增加 `widgets_smoke`（range 拉到 min/mid/max、点按钮，不许抛错且应重渲染） |
| OLD/NEW 修复两处 MISS：同一单元格出现两次、句子只存在于 spec/JS 渲染文本 | `run_all`/`_fix` 打印 MISS 不阻塞；重复单元格改为在表后补一句说明；spec/story 措辞手改；本样张 4 条 B 类全部闭环（2 自动 + 2 手工） |
| `widgets_smoke` 初次把嵌套 `.widget` 数成 8 个 | 只取顶层 `.widget`（`!w.parentElement.closest('.widget')`），实际 4 个 widget、8 inputs、10 buttons |

离线回归（`tests/tools/test_starter_units.py`，不在公开仓库）：15 项通过，新增 widget 分块边界与 `widget_text` 空目录检查；`wtext.cjs` 与 `check_page.cjs` 在本机 headless Chromium 实测通过。

## 性能账本（trial-1b 实测）

Gemini 网页版调用（不含被限流/拒答重试、verify web 被掐掉的 1 次）：

| 阶段 | 次数 | 输入字符 | 输出字符 | 单次耗时 |
|---|---|---|---|---|
| outline | 1 | 16.0K | 10.6K | 100 s |
| sections | 7 | 23.8K（合计） | 18.7K | 40–63 s |
| PDF audit | 2 | 26.1K | 5.0K | 120–131 s |
| PDF fix | 1 | 5.0K | 1.3K | 40 s |
| PDF verify | 3 | 27.8K | ~50 | 60–90 s |
| story | 1 | 17.0K | 19.9K | 93 s |
| webtext | 7 | 46.4K | 26.2K | 40–63 s |
| webaudit（含 widget） | 4 | 42.9K | 4.7K | 50–112 s |
| webfix | 1 | 4.7K | 1.4K | 30 s |

- **合计 27 次调用 / ~209K 输入字符 / ~87K 输出字符**（约 5–7 万 tokens）；纯模型等待 ≈ 28 分钟（平均 ~65 s/次），加上每次开标签/选模型/删会话的 ~8–12 s 浏览器开销，Gemini 这段约 33–38 分钟。
- **本地模型是更大的时间头**：TikZ 画图 1 次 DeepSeek ~6 分钟；widgets 阶段 GLM 空转 23 分钟无产出 + 回退 DeepSeek 24 分钟（W1–W3 约 5–8 分钟出来，W4 拖到 ~17 分钟）→ 共 47 分钟；本地确定性步骤（tectonic、deploy_build、check_page、wtext）合计 < 30 秒。
- **主要浪费与处理**：
  1. picker 失效 + 等残留锁（15:51–16:05，~14 分钟）→ 已修：自动 `--no-model` 回退、死锁按 PID 回收。
  2. Google 限流（17:51–17:54 三次 NOT_READY）→ 已修：见 `/sorry` 立即停手；为省配额最后停掉了 verify web（差 1 阶段没闭环）。
  3. GLM 空转 23 分钟 → `widgets` 默认改走 DeepSeek-Flash（`WIDGET_MODEL=glm` 可先试 GLM，超 `WIDGET_TIMEOUT` 900 s 自动回退）。
  4. 分块偏保守：13K/12K 上限让同样的文本多拆了 3 次调用（PDF verify 3→2、web audit 4→3、web verify 4→3）→ 已把 audit/webaudit/verify 分块上限调到 **15.6K**（整条 prompt 仍 < 17.5K 硬上限），本样张 QA 调用 15→12 次（-20%，约省 3–4 分钟、~35K 输入字符）。
  5. story 输出 19.9K 字符（~3,100 词）是当时 1,400 词目标的 2.2 倍 → 目标已放宽到 ~2,600 词，`story()` 打印词数字符数并在 >2,800 词时 warning。
  6. 每条 prompt 都重复固定上下文（webtext 每条都带 spine + guardrails[:3500]；sections 每条都带 diagram plan），合计约 30–40K 输入字符（总输入的 ~15%）；削减会牺牲一致性，暂留。
  7. 双审（audit + verify）占内容 QA 调用的全部（PDF 5 次 / Web 7 次，约占全部调用一半）——这是有意的质量门：audit 抓到 7 处真错、verify 又抓到 1 处，不建议砍。

## 样张（`examples/cs170/`）

在线样张：<https://lucas-shuo-han.github.io/cs170/>（试跑结束后由作者发布；上文「不发布上线」是当时试跑的约束）。

- `cs170-graphs.pdf` —— 4 页 Review Sheet（PDF 半场过了 audit + verify `NO ERRORS`）
- `graphs.html` —— `deploy_build.py` restyle 的交互复习页（7 节、4 widget、46 beats；过 webaudit 与真实浏览器 QA 含 widget 冒烟；未做独立 verify web）
- `outline.md` —— Gemini 产出的结构大纲；`qa.json` —— `check_page.cjs` 结果（已去掉本机路径）；`screenshots/` —— 桌面与手机截图
