#!/usr/bin/env python3
"""Assemble page.html from gem/S{k}.out.md sections and widgets/Wk.html."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
GEM = ROOT / "gem"
WIDGETS = ROOT / "widgets"
OUT = ROOT / "page.html"

TITLE = "%%TITLE%%"
SUBTITLE = "%%SUBTITLE%%"

FENCE_RE = re.compile(r"```html[^\n]*\r?\n(.*?)```", re.S)
LABEL_RE = re.compile(r"^[ \t]*(?:HTML|Code snippet)[ \t]*:?[ \t]*\r?\n", re.I)
SLOT_RE = re.compile(
    r'<div\s+class="widget-slot"\s+data-widget="(W\d+)"\s*>\s*</div>'
)

CSS = """
*, *::before, *::after { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  font-family: "Times New Roman", Times, serif;
  font-size: 18px;
  line-height: 1.5;
  color: #1a1a1a;
  background: #fff;
}
main {
  max-width: 720px;
  margin: 0 auto;
  padding: 24px 16px;
}
h1 { font-size: 28px; line-height: 1.25; margin: 0 0 4px; }
p.subtitle { margin: 0 0 28px; font-size: 16px; color: #555; }
h2 { font-size: 22px; font-weight: bold; margin: 36px 0 12px; }
h3 { font-size: 19px; margin: 24px 0 8px; }
aside.pitfall {
  border-left: 3px solid #1f4e79;
  background: #f6f8fa;
  padding: 8px 12px 8px 12px;
  padding-left: 12px;
  margin: 16px 0;
}
details.check {
  border: 1px solid #ccc;
  padding: 8px 12px;
  margin: 16px 0;
}
details.check summary { font-weight: bold; cursor: pointer; }
section > table { border-collapse: collapse; width: 100%; font-size: 16px; margin: 16px 0; }
section > table th, section > table td { border-bottom: 1px solid #ccc; padding: 6px 8px; text-align: left; vertical-align: top; }
@media (max-width: 640px) { section > table { display: block; overflow-x: auto; } }
code, pre { font-family: Consolas, "Courier New", monospace; font-size: 0.86em; }
section > pre, aside pre, details pre { background: #f6f8fa; border: 1px solid #ddd; padding: 10px 12px; overflow-x: auto; line-height: 1.4; }
pre code { font-size: 1em; }
code { overflow-wrap: anywhere; }
.widget { margin: 20px 0; }
.widget-pending { margin: 0; font-size: 14px; color: #999; font-style: italic; }
mjx-container[display="true"] { overflow-x: auto; overflow-y: hidden; }
@media (max-width: 640px) { mjx-container:not([display="true"]) { display: inline-block; max-width: 100%; overflow-x: auto; overflow-y: hidden; vertical-align: middle; } }
@media (max-width: 640px) {
  body { font-size: 17px; }
}
@media (prefers-reduced-motion: no-preference) {
  details.check.auto-revealed > :not(summary) {
    animation: check-reveal 0.25s ease-out;
  }
  @keyframes check-reveal {
    from { opacity: 0; transform: translateY(-2px); }
    to { opacity: 1; transform: none; }
  }
}
"""

MATHJAX_CONFIG = """
window.MathJax = {
  tex: {
    inlineMath: [['$', '$'], ['\\\\(', '\\\\)']],
    displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']],
    processEscapes: true
  },
  options: {
    skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'],
    ignoreHtmlClass: 'widget'
  },
  svg: { fontCache: 'global' }
};
"""

REVEAL_JS = """
(function () {
  var checks = Array.prototype.slice.call(document.querySelectorAll('details.check'));
  if (!checks.length) return;

  var enteredAt = new Map();

  function viewportH() {
    return window.innerHeight || document.documentElement.clientHeight;
  }
  function minScrollDelta() {
    var vh = viewportH();
    return (window.innerWidth < 640 ? 0.24 : 0.28) * vh;
  }
  function scrollTop() {
    return window.scrollY || window.pageYOffset || 0;
  }
  function reveal(d) {
    if (d.open) return;
    d.classList.add('auto-revealed');
    d.open = true;
  }

  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      var changed = false;
      entries.forEach(function (entry) {
        if (entry.isIntersecting && !enteredAt.has(entry.target)) {
          // scroll position at which the element first crossed the viewport bottom
          var crossing = scrollTop() + entry.boundingClientRect.top - viewportH();
          enteredAt.set(entry.target, Math.max(0, crossing));
          changed = true;
        }
      });
      if (changed) onScroll();
    }, { threshold: 0 });
    checks.forEach(function (d) { io.observe(d); });
  } else {
    checks.forEach(function (d) { enteredAt.set(d, 0); });
  }

  function onScroll() {
    var vh = viewportH();
    checks.forEach(function (d) {
      if (d.open || !enteredAt.has(d)) return;
      if (d.getBoundingClientRect().top > 0.62 * vh) return;
      if (scrollTop() - enteredAt.get(d) >= minScrollDelta()) reveal(d);
    });
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll, { passive: true });
  window.addEventListener('load', onScroll);
  onScroll();

  checks.forEach(function (d) {
    d.addEventListener('toggle', function () {
      if (!d.open && d.classList.contains('auto-revealed')) d.open = true;
    });
  });
})();
"""


def extract_section(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    text = LABEL_RE.sub("", text, count=1)
    match = FENCE_RE.search(text)
    if match:
        return match.group(1)
    return text.split("END OF SECTION")[0]


def replace_slots(html):
    stats = {"filled": 0, "pending": 0}

    def sub(match):
        wid = match.group(1)
        widget_path = WIDGETS / (wid + ".html")
        if widget_path.is_file():
            inner = widget_path.read_text(encoding="utf-8", errors="replace")
            stats["filled"] += 1
            return '<div class="widget" data-widget="%s">\n%s\n</div>' % (wid, inner)
        stats["pending"] += 1
        return (
            '<div class="widget-slot" data-widget="%s">'
            '<p class="widget-pending">Widget %s pending.</p></div>'
        ) % (wid, wid)

    return SLOT_RE.sub(sub, html), stats


def build():
    sections = []
    totals = {"filled": 0, "pending": 0}
    found = []
    for k in range(1, %%NSEC%% + 1):
        path = GEM / ("S%d.out.md" % k)
        if not path.is_file():
            continue
        section = extract_section(path)
        if not section.strip():
            continue
        section, stats = replace_slots(section)
        sections.append(section.strip())
        found.append(k)
        totals["filled"] += stats["filled"]
        totals["pending"] += stats["pending"]

    body = "\n".join(sections)
    page = "".join([
        "<!DOCTYPE html>\n",
        '<html lang="en">\n<head>\n<meta charset="utf-8">\n<link rel="icon" href="data:,">\n',
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n',
        "<title>%s</title>\n" % TITLE,
        "<script>%s</script>\n" % MATHJAX_CONFIG,
        '<script src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-svg.js" defer></script>\n',
        "<style>%s</style>\n" % CSS,
        "</head>\n<body>\n<main>\n",
        "<h1>%s</h1>\n" % TITLE,
        '<p class="subtitle">%s</p>\n' % SUBTITLE,
        body,
        "\n</main>\n",
        "<script>%s</script>\n" % REVEAL_JS,
        "</body>\n</html>\n",
    ])
    OUT.write_text(page, encoding="utf-8")
    print("page.html written: sections=%s widgets_filled=%d widgets_pending=%d"
          % (found or "none", totals["filled"], totals["pending"]))


if __name__ == "__main__":
    build()
