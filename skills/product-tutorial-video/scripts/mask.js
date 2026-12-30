// Loaded before any page script. Hides private things BEFORE they are drawn, and draws a large visible cursor.
// Edit CFG for each video. Always check the takes afterwards with leakcheck.py.
(() => {
  const CFG = {
    hosts: ["app.example.com"],                  // the mask only works on these hosts
    keep: "demo-",                               // table rows without this text are hidden
    rowPages: ["/projects", "/settings/tokens"],  // pages with lists of real things
    hideLinks: ["/users", "/admin", "/billing"],  // menu entries that viewers should not see
    hideText: [/^(super )?admin$/i, /^\d+ row\(s\) total$/, /^Page \d+ of \d+$/, /\$\s?\d/],
    blurText: [/\b(sk|pk|ghp|xox[abp])[-_][\w-]{8,}/, /\beyJ[\w-]+\.[\w-]+\.[\w-]+/, /[\w.+-]+@[\w-]+\.\w+/, /\b\d{1,3}(\.\d{1,3}){3}\b/],  // key prefixes, web tokens, emails, IP addresses: add the formats of your product
    secretFields: "input[type=password],#api-key",  // fields where a person pastes a secret
  };
  const on = CFG.hosts.includes(location.hostname), css = document.createElement("style");
  css.textContent = (on ? CFG.hideLinks.map(h => `a[href="${h}"]`).join(",") + ",[data-cv-hide]{display:none!important}" : "") + `[data-cv-blur]{filter:blur(9px)!important}
    #cv-cur{position:fixed;left:0;top:0;width:26px;height:26px;z-index:2147483647;pointer-events:none;filter:drop-shadow(0 2px 3px rgba(0,0,0,.45))}
    .cv-ring{position:fixed;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;border:4px solid #e8590c;z-index:2147483646;pointer-events:none;animation:cvr .55s ease-out forwards}
    @keyframes cvr{from{transform:scale(.3);opacity:1}to{transform:scale(1.25);opacity:0}}`;
  const sweep = () => {
    if (!document.body) return;
    if (on && CFG.rowPages.includes(location.pathname)) document.querySelectorAll("tbody tr").forEach(r => r.toggleAttribute("data-cv-hide", !r.textContent.includes(CFG.keep)));
    const w = document.createTreeWalker(document.body, 4); let n;
    while ((n = w.nextNode())) {
      if (CFG.blurText.some(r => r.test(n.nodeValue))) n.parentElement.setAttribute("data-cv-blur", "");
      if (on && CFG.hideText.some(r => r.test(n.nodeValue.trim()))) n.parentElement.style.visibility = "hidden";
    }
    document.querySelectorAll("input,textarea").forEach(i => { if (CFG.blurText.some(r => r.test(i.value))) i.setAttribute("data-cv-blur", ""); });
  };
  const start = () => {
    document.documentElement.appendChild(css);
    const c = document.createElement("div"); c.id = "cv-cur";
    c.innerHTML = '<svg viewBox="0 0 24 24" width="26" height="26"><path d="M4 2l15 12-6.6.8L9 21z" fill="#fff" stroke="#0a1628" stroke-width="1.6" stroke-linejoin="round"/></svg>';
    document.documentElement.appendChild(c);
    const put = (x, y) => c.style.transform = `translate(${x - 4}px,${y - 2}px)`; put(...JSON.parse(sessionStorage.getItem("cv") || "[640,400]"));
    addEventListener("mousemove", e => { put(e.clientX, e.clientY); sessionStorage.setItem("cv", JSON.stringify([e.clientX, e.clientY])); }, true);
    addEventListener("mousedown", e => { const r = document.createElement("div"); r.className = "cv-ring"; r.style.left = e.clientX + "px"; r.style.top = e.clientY + "px"; document.documentElement.appendChild(r); setTimeout(() => r.remove(), 600); }, true);
    // a pasted secret is blurred before it lands in the field
    for (const k of ["paste", "input"]) addEventListener(k, e => { if (e.target.matches?.(CFG.secretFields)) e.target.setAttribute("data-cv-blur", ""); }, true);
    new MutationObserver(sweep).observe(document.documentElement, { childList: true, subtree: true, characterData: true }); sweep();
  };
  document.documentElement ? start() : new MutationObserver((_, o) => { if (document.documentElement) { o.disconnect(); start(); } }).observe(document, { childList: true });
})();
