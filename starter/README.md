# starter/ — minimal harness scaffold

A generic, config-driven version of the review-harness pipeline (extracted from the CS61C / 182 / 61B review runs).

- `hx.js` — dispatch / archive ChatGPT teaching sessions (needs a dedicated Chrome on CDP 9222 signed in)
- `chunk.py` + `q.js` — split raw chats and extract notes with Qoder CLI (DeepSeek-Flash)
- `pipe.py` — PDF stages (`outline sections figs assemble audit fix`) and Web stages (`story webtext widgets build webaudit webfix`)
- `verify.py` — independent second-pass audit (`NO ERRORS` gate)
- `deploy_build.py` — assemble `deploy/<course>/` with restyled pages + PDFs + index
- `restyle.py`, `hub.css`, `hub.js`, `vcode.py` — question-first scroll-reveal design runtime
- `check_page.cjs` — real-browser QA (fonts, MathJax, reveal, mobile overflow, JS errors, PDF sanity)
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
```

Notes:

- `notes0?.md` (up to 10 chunks, keep the digest compact: <= ~10K chars) are merged into `work/<ID>/notes_all.md` by `pipe.py outline`.
- **Gemini only**: `pipe.py` / `verify.py` never call ChatGPT (`ALLOW_GPT` defaults to 0); `gpt`-stage prompts (outline/audit/story/webaudit) are sent to Gemini as fenced Markdown and unfenced automatically.
- Gemini input limit ~20K chars: outline/story prompts are capped at 17.5K (the script raises if exceeded), audit/webaudit are auto-chunked at <=13K, verify chunks at <=12K.
- `pipe.chat()` reuses any non-empty output file and never re-sends it.
- Gemini requests pick Neon when the mode picker exists and fall back to `--no-model` otherwise (`pipe.chat()` handles this; the picker regex in your `web_chat.js` may need `[/Neon/]` after Gemini UI changes).
- **Rate limit**: when Google answers with `google.com/sorry`, `pipe.chat()` raises a clear "rate-limited" error instead of retrying blindly — wait 30–60+ min, then rerun the same command (finished outputs are skipped). Never switch to GPT.
- **Stale locks**: `.lock-<site>` holds the owner PID; a lock left by a killed/timed-out run is reclaimed automatically on the next run.
- Gemini replies lose UI labels (`Show code`, `Gemini said`) before saving.
- **Widgets**: GLM by default; if GLM fails or exceeds `WIDGET_TIMEOUT` seconds (default 900) the widget is regenerated with DeepSeek-Flash; set `WIDGET_MODEL=ds` to use DeepSeek directly. `QODER_TIMEOUT` (ms) caps a single `q.js` call.
- `verify.py` chunks Gemini input at <=12K chars (the web model refuses ~20K+) and prints `GATE PASS/FAIL`; delete a chunk's old `work/verify/<key>.<i>*.audit.md` before re-auditing it.
- Run long pipelines stage by stage (PDF, verify, Web) rather than one giant background command; a killed run resumes cleanly because finished outputs are skipped.
- `story.md` over ~1,600 words triggers a warning (it is embedded in every webtext prompt; keep it under ~1,400).

Requires: Python 3 with PyMuPDF + BeautifulSoup; Node + Playwright/puppeteer + a Chromium executable (`CHROME_EXE`, `PLAYWRIGHT_PATH` override the defaults); tectonic (`TECTONIC`, `TECTONIC_CACHE_DIR`); a dedicated Chrome on CDP 9222 signed in to gemini.google.com (and chatgpt.com for `hx.js` dispatch/archive) plus `web_chat.js` (`WEB_CHAT_JS`); Qoder CLI (`QODERCLICN`) for `q.js`.
