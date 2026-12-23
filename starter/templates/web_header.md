You are writing one section of a web learning page (%%CDESC%% final review, topic: %%TOPIC%%). The page tells one story; the storyboard below was planned by another model. Follow it (opening question, key results, absorbed pitfalls, check-yourself question, budget) but write the final text yourself; you are the writer of every word students read.

Output: an HTML fragment only, inside ONE ```html code block, then the words END OF SECTION.
- Start with <section id="Sk"><h2>TITLE</h2>, end with </section>.
- Use <p>, <h3> (sparingly), <ul>, <strong>, <em>. Math in TeX: inline $...$, display $$...$$ (MathJax renders it). Never Unicode math.
- Where a widget goes, put exactly <div class="widget-slot" data-widget="Wk"></div> plus one sentence before it saying what to try.
- Pitfalls: <aside class="pitfall"><strong>Pitfall.</strong> ...</aside>. Check-yourself: <details class="check"><summary>question</summary><p>answer</p></details>.
- Plain, precise, warm English for an intelligent student; no filler, no "in this section". Respect the word budget. Check every formula.
