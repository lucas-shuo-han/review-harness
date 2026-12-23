# CS170 泛化测试样张（Graphs）

一个只见过 `review-harness` skill、装着 `starter/` 的新会话，只拿 CS170 Fall 2026 官方材料（无教学对话）做出来的东西。完整过程、时间线与教训见 [`../../docs/TESTING.md`](../../docs/TESTING.md)。

在线浏览：<https://lucas-shuo-han.github.io/cs170/>

| 文件 | 说明 |
|---|---|
| `cs170-graphs.pdf` | 4 页双栏 Review Sheet。PDF 半场走完了 audit（Gemini 发现并修 7 处）→ verify（`NO ERRORS`）门禁 |
| `graphs.html` | 交互复习页（7 节、4 个 widget；`deploy_build.py` restyle 后 46 beats）。已过 webaudit（含 widget 渲染文本/控件/规格；0 条确定错误、4 条措辞建议全部处理）和真实浏览器 QA（含 `widgets_smoke`）；**未做独立二轮 `verify.py web`** —— 跑闭环时为省 Gemini 中途停止 |
| `outline.md` | Gemini 生成的结构大纲（G1–G7 + Diagram plan + Coverage gaps） |
| `qa.json` | `check_page.cjs` 真实浏览器 QA 结果（已去掉本机路径）：全项 PASS —— 字体 / MathJax（365 个 `mjx-container`，0 残留 `$`）/ 46 beats / 1280 与 390 无横向溢出 / question-first 0→7 揭示、122/122 逐块出现 / `widgets_smoke`：4 widgets、8 inputs、10 buttons 全部操作、3 个重渲染、0 报错 / 0 JS 错 / 0 console 错 / 0 坏请求 / PDF 101 KB |
| `screenshots/` | 桌面顶部、桌面底部、手机 390 顶部截图 |

> 这不是一份「全部门禁通过、可直接发布」的 CS170 复习资料，而是「skill + starter 能跑出什么形态」的样张：PDF 半边已过完整门禁；网页半边过了内容审计（audit）与浏览器 QA，还差独立二轮 `verify web` 才算闭环。
