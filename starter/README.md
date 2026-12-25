# starter/ — minimal harness scaffold

A generic, config-driven version of the review-harness pipeline (extracted from the CS61C / 182 / 61B review runs).

- `hx.js` — dispatch / archive ChatGPT teaching sessions (needs a dedicated Chrome on CDP 9222 signed in)
- `chunk.py` + `q.js` — split raw chats and extract notes with Qoder CLI (DeepSeek-Flash)
- `pipe.py` — PDF stages (`outline sections figs assemble audit fix`) and Web stages (`story webtext widgets build webaudit webfix`)
- `verify.py` — independent second-pass audit (`NO ERRORS` gate); web mode also audits every widget's rendered text, controls and spec
- `run_all.py` — one-command closed loop: stages → verify → auto-fix verify findings & re-verify (`--max-rounds`, default 2) → `deploy_build.py` → `check_page.cjs`; exit 0 only when every gate passed
- `deploy_build.py` — assemble `deploy/<course>/` with restyled pages + PDFs + index
- `restyle.py`, `hub.css`, `hub.js`, `vcode.py` — question-first scroll-reveal design runtime
- `check_page.cjs` — real-browser QA (fonts, MathJax, reveal, mobile overflow, JS errors, PDF sanity, widget smoke: ranges/buttons exercised without errors)
- `wtext.cjs` — headless render of each widget's visible text + control inventory (used by the audits)
- `extract_pdf.py` — cold-start helper: extract text from official course PDFs
- `templates/` — LaTeX preamble/sheet base, TikZ diagram prompt, web section header, page builder, widget prompt, design philosophy
- `configs/*.json` — one config per session (copy `example.json`; `pipe.py` loads every `configs/*.json` that has an `id`)
- `prompts/` — work-order template + map (distill) prompt

Typical flow:

```bash
# 0) copy starter to your workdir, then per session write configs/<ID>.json and notes
python extract_pdf.py <source_dir> work/<ID>/src_txt        # cold start: official PDFs -> text
# read the material (render pages to PNG when text is garbled) -> write work/<ID>/notes00.md
# (raw-chat path instead: cp raw/<ID>.md raw/ && python chunk.py <ID> "<label>" && node q.js ds work/<ID>/p00.txt work/<ID>)
python pipe.py <ID> outline sections figs assemble audit fix
python pipe.py <ID> story webtext widgets build webaudit webfix
python verify.py pdf <key> work/<ID>/tex/<tex>.tex --figs work/<ID>/tex/figs --topic "<course topic>"
python verify.py web <key> <ID> <n_sections> --topic "<course topic>"
python deploy_build.py
node check_page.cjs deploy/<course>/<slug>.html --pdf deploy/<course>/<course>-<slug>.pdf --shots shots/ --json qa.json

# or let the closed loop do the gates for you (verify-fail -> auto-fix -> re-verify -> deploy -> QA):
python run_all.py <ID> all        # or: pdf | web   [--max-rounds 2] [--no-deploy]
```

Notes:

- **Pluggable roles** (full contract: `skill/review-harness/references/pipeline.md` §11): the pipeline only depends on three roles — a *strong chat* (default Gemini web via `WEB_CHAT_JS`), a *local model* (default Qoder CLI via `q.js`), and a *coding agent* (any agent that can run these scripts, e.g. Qoder, Claude Code, Codex, Cursor…). `hx.js` is optional (only for dispatching/archiving ChatGPT sessions).
- **Chat adapter**: `WEB_CHAT_JS` = any script implementing `node <adapter> send <site> <prompt-file> <out-file> --timeout <min> [--title t | --delete] [--no-model]` that writes the reply to `<out-file>` and prints a line containing `SAVED`. Swap in 豆包专家模式 / Claude / any API without touching `pipe.py`; ignore `site` or route on it (`gemini` = prose/audit lane, `gpt` = structured-Markdown lane). Prompt-size limits (`MAX_PROMPT`, chunk 15600) are tuned for Gemini's ~20K input cap — adjust for other models.
- **Local model**: `node q.js <lane> <prompt-file> [workdir]` prints the answer to stdout. Lanes `ds` → `QODER_MODEL_DS` (default `DeepSeek-Flash`), `glm` → `QODER_MODEL_GLM` (default `GLM-5.3-Flash`); any other lane name is passed through as a model id. `QODERCLICN` overrides the CLI binary, `QODER_TIMEOUT` (ms) the timeout — rewrite `q.js` as a tiny wrapper for any other CLI.
- **Bohrium 模型网关（无需 Gemini 网页自动化 / Qoder CLI）**：仓库自带 OpenAI 兼容适配器 `bohrium_api.js` 与 `bohrium_chat.js`，并把 `q.js` 接上了 `QODER_BACKEND=bohrium` 分支（不设时保持 Qoder CLI 行为完全不变）。
  - 环境变量：`BOHRIUM_API_KEY`（缺省回退到环境变量 `API_KEY`，请勿把密钥写进文件或提交进仓库）、`BOHRIUM_BASE_URL`（默认 `https://open.bohrium.com/openapi/model-gateway/v1`）、`BOHRIUM_MODEL`（默认 `deepseek-v4.1-flash`）、`BOHRIUM_MODEL_GEMINI` / `BOHRIUM_MODEL_GPT`（分别覆盖 site 为 `gemini` / `gpt` 时的模型）、`BOHRIUM_MODEL_DS` / `BOHRIUM_MODEL_GLM`（`q.js` 的 `ds` / `glm` lane，其它 lane 名原样作为模型 id）、`BOHRIUM_MAX_TOKENS`（可选；默认不传 `max_tokens` 与 `temperature`，避免推理模型 token 预算耗尽导致正文为空）。
  - 用法示例（把 `<repo>` 换成绝对路径）：
    - PowerShell：`$env:WEB_CHAT_JS="<repo>\starter\bohrium_chat.js"; $env:QODER_BACKEND="bohrium"; python pipe.py <ID> outline sections`
    - Bash：`WEB_CHAT_JS=/abs/path/starter/bohrium_chat.js QODER_BACKEND=bohrium python pipe.py <ID> outline sections`
  - 长度限制说明：`pipe.py` 仍保留 `MAX_PROMPT = 17500` 与 15600 的分块阈值，对 Bohrium 网关同样安全保守，可直接沿用。
- `notes0?.md` (up to 10 chunks, keep the digest compact: <= ~10K chars) are merged into `work/<ID>/notes_all.md` by `pipe.py outline`.
- **Gemini only**: `pipe.py` / `verify.py` never call ChatGPT (`ALLOW_GPT` defaults to 0); `gpt`-stage prompts (outline/audit/story/webaudit) are sent to Gemini as fenced Markdown and unfenced automatically.
- Gemini input limit ~20K chars: outline/story prompts are capped at 17.5K (the script raises if exceeded), audit/webaudit are auto-chunked at <=15.6K, verify chunks at <=15.6K (full prompt stays under 17.5K).
- `pipe.chat()` reuses any non-empty output file and never re-sends it.
- Gemini requests pick Neon when the mode picker exists and fall back to `--no-model` otherwise (`pipe.chat()` handles this; the picker regex in your `web_chat.js` may need `[/Neon/]` after Gemini UI changes).
- **Rate limit**: when Google answers with `google.com/sorry`, `pipe.chat()` raises a clear "rate-limited" error instead of retrying blindly — wait 30–60+ min, then rerun the same command (finished outputs are skipped). Never switch to GPT.
- **Stale locks**: `.lock-<site>` holds the owner PID; a lock left by a killed/timed-out run is reclaimed automatically on the next run.
- Gemini replies lose UI labels (`Show code`, `Gemini said`) before saving.
- **Widgets**: DeepSeek-Flash by default (`WIDGET_MODEL=ds`); set `WIDGET_MODEL=glm` to try GLM-5.3-Flash first — if GLM fails or exceeds `WIDGET_TIMEOUT` seconds (default 900) the widget is regenerated with DeepSeek-Flash. `QODER_TIMEOUT` (ms) caps a single `q.js` call.
- `verify.py` chunks Gemini input at <=15.6K chars (prompts stay under 17.5K; the web model refuses ~20K+) and prints `GATE PASS/FAIL`; delete a chunk's old `work/verify/<key>.<i>*.audit.md` before re-auditing it (`run_all.py` does this automatically after applying fixes).
- `webaudit` / `verify.py web` audit the article HTML **and** each widget's initial rendered text, control inventory and spec/numeric acceptance cases (rendered by `wtext.cjs`); widget JS source is not sent to the auditor — behaviour is covered by `check_page.cjs`'s `widgets_smoke` (ranges to min/mid/max, click buttons, must not throw and should re-render).
- Run long pipelines stage by stage (PDF, verify, Web) rather than one giant background command; a killed run resumes cleanly because finished outputs are skipped.
- `story.md` over ~2,800 words triggers a warning (it is embedded in every webtext prompt; keep it under ~2,600).

Requires (defaults; each is replaceable): Python 3 with PyMuPDF + BeautifulSoup; Node + Playwright/puppeteer + a Chromium executable (`CHROME_EXE`, `PLAYWRIGHT_PATH` override the defaults); tectonic (`TECTONIC`, `TECTONIC_CACHE_DIR`); a chat adapter on `WEB_CHAT_JS` (default: a dedicated Chrome on CDP 9222 signed in to gemini.google.com with `web_chat.js`, plus chatgpt.com for the optional `hx.js` dispatch/archive); a local-model CLI behind `q.js` (default: Qoder CLI, `QODERCLICN`).
