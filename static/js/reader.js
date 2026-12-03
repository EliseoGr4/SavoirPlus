/* Savoir+ — lecteur PDF intégré (pdf.js) avec suivi des pages lues (« % lu »). */
const S = window.SAVOIR || {};

async function initReader(root) {
  const pagesBox = root.querySelector("[data-pages]");
  const info = root.querySelector("[data-page-info]");
  const recordUrl = root.dataset.record;
  const seen = new Set((root.dataset.seen || "").split(",").filter(Boolean).map(Number));
  const pending = new Set();
  let total = 0, current = Math.max(1, parseInt(root.dataset.start, 10) || 1), lastSent = 0;

  let pdfjs;
  try {
    pdfjs = await import(root.dataset.lib);
    pdfjs.GlobalWorkerOptions.workerSrc = root.dataset.worker;
  } catch (e) { return fallback(); }

  let doc;
  try {
    doc = await pdfjs.getDocument({ url: root.dataset.url, withCredentials: true }).promise;
  } catch (e) { return fallback(); }
  total = doc.numPages;

  function fallback() {
    pagesBox.hidden = true;
    root.querySelector("[data-fallback]").hidden = false;
    if (info) info.textContent = "";
  }

  const first = await doc.getPage(1);
  const base = first.getViewport({ scale: 1 });
  const width = () => Math.min(pagesBox.clientWidth - 32, 900);
  const holders = [];
  for (let n = 1; n <= total; n++) {
    const holder = document.createElement("div");
    holder.className = "page";
    holder.dataset.page = n;
    const w = width();
    holder.style.width = w + "px";
    holder.style.height = Math.round(w * base.height / base.width) + "px";
    const num = document.createElement("span"); num.className = "num"; num.textContent = n + " / " + total;
    holder.appendChild(num);
    pagesBox.appendChild(holder);
    holders.push(holder);
  }

  async function render(holder) {
    if (holder.dataset.rendered) return;
    holder.dataset.rendered = "1";
    const page = await doc.getPage(Number(holder.dataset.page));
    const ratio = window.devicePixelRatio || 1;
    const scale = width() / page.getViewport({ scale: 1 }).width;
    const viewport = page.getViewport({ scale: scale * ratio });
    const canvas = document.createElement("canvas");
    canvas.width = viewport.width; canvas.height = viewport.height;
    canvas.style.width = "100%"; canvas.style.height = "100%";
    canvas.setAttribute("role", "img");
    canvas.setAttribute("aria-label", "Page " + holder.dataset.page);
    holder.insertBefore(canvas, holder.firstChild);
    await page.render({ canvasContext: canvas.getContext("2d"), viewport }).promise;
  }

  const renderObserver = new IntersectionObserver((entries) => {
    entries.forEach((e) => { if (e.isIntersecting) render(e.target); });
  }, { root: pagesBox, rootMargin: "600px 0px" });

  // Page courante = la plus visible. Une page est « lue » quand ≥ 60 % de sa hauteur reste visible une seconde.
  const timers = new Map(), ratios = new Map();
  const readObserver = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      const n = Number(e.target.dataset.page);
      ratios.set(n, e.intersectionRatio);
      if (e.intersectionRatio >= 0.6) {
        if (!seen.has(n) && !timers.has(n)) {
          timers.set(n, setTimeout(() => { seen.add(n); pending.add(n); timers.delete(n); update(); }, 1000));
        }
      } else if (timers.has(n)) { clearTimeout(timers.get(n)); timers.delete(n); }
    });
    let best = current, bestRatio = -1;
    ratios.forEach((r, n) => { if (r > bestRatio) { best = n; bestRatio = r; } });
    if (bestRatio > 0) { current = best; if (info) info.textContent = "Page " + current + " / " + total; }
  }, { root: pagesBox, threshold: [0, 0.25, 0.5, 0.6, 0.75, 1] });

  holders.forEach((h) => { renderObserver.observe(h); readObserver.observe(h); });

  function percent() { return total ? Math.min(100, Math.round(seen.size * 100 / total)) : 0; }
  function update() {
    document.querySelectorAll("[data-reading-label]").forEach((el) => { el.textContent = percent() + " %"; });
    document.querySelectorAll("[data-reading-meter]").forEach((el) => { el.style.width = percent() + "%"; });
    if (Date.now() - lastSent > 2500) send();
  }
  function payload() {
    const data = new FormData();
    data.append("pages", Array.from(pending).join(","));
    data.append("last", current);
    data.append("count", total);
    data.append("csrfmiddlewaretoken", S.csrf);
    return data;
  }
  function send(beacon) {
    if (!recordUrl || (!pending.size && !beacon)) return;
    lastSent = Date.now();
    const data = payload();
    pending.clear();
    if (beacon && navigator.sendBeacon) { navigator.sendBeacon(recordUrl, data); return; }
    fetch(recordUrl, { method: "POST", body: data, credentials: "same-origin", headers: { "X-CSRFToken": S.csrf } }).catch(() => {});
  }
  if (recordUrl) {
    setInterval(() => send(), 5000);
    window.addEventListener("pagehide", () => send(true));
    document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") send(true); });
  }

  // Position d'une page dans la zone de défilement (indépendante du parent de positionnement).
  const topOf = (h) => h.getBoundingClientRect().top - pagesBox.getBoundingClientRect().top + pagesBox.scrollTop - 8;
  // Aller à la page de départ (dernière page lue, ou page citée par l'assistant).
  const start = holders[Math.min(current, total) - 1];
  if (start && current > 1) requestAnimationFrame(() => { pagesBox.scrollTop = topOf(start); });
  if (info) info.textContent = "Page " + Math.min(current, total) + " / " + total;

  // Navigation clavier : PageUp / PageDown dans la zone des pages.
  pagesBox.addEventListener("keydown", (e) => {
    if (e.key === "PageDown" || e.key === "PageUp") {
      e.preventDefault();
      const target = holders[Math.max(0, Math.min(total - 1, current - 1 + (e.key === "PageDown" ? 1 : -1)))];
      pagesBox.scrollTop = topOf(target);
    }
  });
  window.savoirReaderGoto = (n) => {
    const target = holders[Math.max(0, Math.min(total - 1, n - 1))];
    if (target) pagesBox.scrollTop = topOf(target);
  };
}

document.querySelectorAll("[data-reader]").forEach((root) => { initReader(root); });
