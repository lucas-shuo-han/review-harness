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

### Resuming a run

Old outputs without a matching `.cache` file are regenerated on the first run after upgrading. The cache follows prompt content, effective site, reply format and adapter scripts. Qoder also checks the model configuration, specifications and required assets. To force a refresh, remove the output's `.cache` file (`ds_figs.log.cache` for diagrams or `widgets/log<k>.txt.cache` for a widget).

When inputs match, edits to outlines, storyboards, section drafts, assembled TeX, figures and widgets survive reruns. A refresh saves one prior version as `.previous`. Audit and fix responses must still match the original reply.

Notes:

- **Pluggable roles** (full contract: `skill/review-harness/references/pipeline.md` §11): the pipeline only depends on three roles — a *strong chat* (default Gemini web via `WEB_CHAT_JS`), a *local model* (default Qoder CLI via `q.js`), and a *coding agent* (any agent that can run these scripts, e.g. Qoder, Claude Code, Codex, Cursor…). `hx.js` is optional (only for dispatching/archiving ChatGPT sessions).
- **Chat adapter**: `WEB_CHAT_JS` = any script implementing `node <adapter> send <site> <prompt-file> <out-file> --timeout <min> [--title t | --delete] [--no-model]` that writes the reply to `<out-file>` and prints a line containing `SAVED`. Swap in 豆包专家模式 / Claude / any API without touching `pipe.py`; ignore `site` or route on it (`gemini` = prose/audit lane, `gpt` = structured-Markdown lane). Prompt-size limits (`MAX_PROMPT`, chunk 15600) are tuned for Gemini's ~20K input cap — adjust for other models.
- **Local model**: `node q.js <lane> <prompt-file> [workdir]` prints the answer to stdout. Lanes `ds` → `QODER_MODEL_DS` (default `DeepSeek-Flash`), `glm` → `QODER_MODEL_GLM` (default `GLM-5.3-Flash`); any other lane name is passed through as a model id. `QODERCLICN` overrides the CLI binary, `QODER_TIMEOUT` (ms) the timeout — rewrite `q.js` as a tiny wrapper for any other CLI.
- `notes0?.md` (up to 10 chunks, keep the digest compact: <= ~10K chars) are merged into `work/<ID>/notes_all.md` by `pipe.py outline`.
- **Gemini only**: `pipe.py` / `verify.py` never call ChatGPT (`ALLOW_GPT` defaults to 0); `gpt`-stage prompts (outline/audit/story/webaudit) are sent to Gemini as fenced Markdown and unfenced automatically.
- Gemini input limit ~20K chars: outline/story prompts are capped at 17.5K (the script raises if exceeded), audit/webaudit are auto-chunked at <=15.6K, verify chunks at <=15.6K (full prompt stays under 17.5K).
- `pipe.chat()` checks cached responses before sending a request.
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

### Deployment checks

Run `python deploy_build.py --require-id <ID>` to require one specific session in the build. Its ID must be unique and both the source page and PDF must exist and be nonempty. Other unbuilt sessions (including the example) are skipped. Two buildable sessions cannot share an output path. Without `--require-id`, a previous deployment with missing inputs and no current producer causes an error.

For a session with a `deploy` block, `run_all.py` checks the deployment settings against the original session before building. Its inputs must match `work/<ID>/web/page.html` and `work/<ID>/tex/<tex>.pdf` byte for byte. Standalone builds accept custom sources. Browser QA requires a fresh passing `work/<ID>/qa.json` for the deployed page and a zero exit code. Omitting the block or passing `--no-deploy` skips both steps. Run `python -m unittest discover -s tests -p test_deploy.py` from `starter/` for offline checks.
