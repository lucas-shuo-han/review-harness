(() => {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const els = [...document.querySelectorAll(".in-el")], beats = [...document.querySelectorAll(".beat")];
  const items = [...document.querySelectorAll(".ans")].map(a => ({ a, q: document.getElementById(a.dataset.q), y0: null, done: false }));
  if (!reduce) document.documentElement.classList.add("m");
  else { const s = document.createElement("style"); s.textContent = ".ans:not(.shown){visibility:hidden}"; document.head.append(s); }
  // each block appears when it is reached, one after another in reading order
  let next = 0;
  const show = e => { if (e.classList.contains("on") || e.dataset.w) return; e.dataset.w = 1;
    const now = performance.now(); next = Math.max(now, next + 110); if (next - now > 900) next = now + 900;
    setTimeout(() => e.classList.add("on"), next - now); };
  // question first: the answer keeps its place and appears after a further 28vh (24vh on phones) of scrolling
  const tick = () => {
    const H = innerHeight, need = H * (innerWidth <= 600 ? .24 : .28);
    items.forEach(it => { if (it.done) return;
      const q = it.q.getBoundingClientRect(), a = it.a.getBoundingClientRect();
      const vis = Math.min(q.bottom, H) - Math.max(q.top, 0);
      if (it.y0 === null && vis >= Math.min(q.height, H) * .5) it.y0 = scrollY;
      if ((it.y0 !== null && scrollY - it.y0 >= need && a.top <= H * .62) || a.bottom < 0 ||
          (it.y0 !== null && scrollY > 0 && scrollY + H >= document.documentElement.scrollHeight - 4)) { it.done = true; it.a.classList.add("shown"); } });
    els.forEach(e => { if (e.dataset.w) return; const p = e.closest(".ans"); if (p && !p.classList.contains("shown")) return;
      if (e.getBoundingClientRect().top < H * .88) show(e); });
    beats.forEach(b => b.classList.toggle("past", b.getBoundingClientRect().bottom < H * .3));
  };
  let raf = 0; const ask = () => { raf = raf || requestAnimationFrame(() => { raf = 0; tick(); }); };
  addEventListener("scroll", ask, { passive: true }); addEventListener("resize", ask); addEventListener("load", ask); tick();
  document.addEventListener("focusin", e => { const x = e.target.closest(".in-el"); if (x) x.classList.add("on"); });
  addEventListener("beforeprint", () => { items.forEach(i => { i.done = true; i.a.classList.add("shown"); }); els.forEach(e => e.classList.add("on")); });
})();
