# CS170 泛化测试样张（Graphs）

一个只见过 `review-harness` skill、装着 `starter/` 的新会话，只拿 CS170 Fall 2026 官方材料（无教学对话）做出来的东西。完整过程、时间线与教训见 [`../../docs/TESTING.md`](../../docs/TESTING.md)。

| 文件 | 说明 |
|---|---|
| `cs170-graphs.pdf` | 4 页双栏 Review Sheet。PDF 半场走完了 audit（Gemini 发现并修 7 处）→ verify（`NO ERRORS`）门禁 |
| `graphs.html` | 交互复习页（7 节、4 个 widget；`deploy_build.py` restyle 后 45 beats）。**内容未过 webaudit / verify**——试跑在那一阶段被 Google 限流打断，之后没有为产出样张继续消耗配额 |
| `outline.md` | Gemini 生成的结构大纲（G1–G7 + Diagram plan + Coverage gaps） |
| `qa.json` | `check_page.cjs` 真实浏览器 QA 结果（已去掉本机路径）：全项 PASS（字体 / MathJax / beats / 1280 与 390 无溢出 / question-first 0→7 揭示 / 0 JS 错 / 0 console 错 / 0 坏请求 / PDF 大小） |
| `screenshots/` | 桌面顶部、桌面底部、手机 390 顶部截图 |

> 请注意：这不是一份「审核通过可以发布」的 CS170 复习资料，而是「skill + starter 能跑出什么形态」的样张。真正发布前必须补完 `webaudit → webfix → verify.py web` 且全部 `NO ERRORS`。
