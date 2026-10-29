import os
import json
from pathlib import Path

dest_ref = Path(r"e:\KLTN-ADAS\reference\adas_review_2_presentation.html")
dest_root = Path(r"e:\KLTN-ADAS\adas_review_2_presentation.html")

# Template parts
HTML_HEAD = """<!DOCTYPE html>
<html lang="vi">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>FA26AI50 — KLTN ADAS Review 2 Defense Presentation</title>

  <!-- Google Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link
    href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600;700&family=Outfit:wght@400;600;700;800&display=swap"
    rel="stylesheet">

  <!-- KaTeX -->
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"></script>

  <style>
    :root {
      --bg-dark: #050811;
      --bg-card: rgba(13, 20, 38, 0.85);
      --bg-card-hover: rgba(22, 33, 58, 0.95);
      --border-card: rgba(56, 189, 248, 0.25);
      --border-card-active: rgba(0, 229, 255, 0.85);

      --cyan-neon: #00e5ff;
      --cyan-glow: rgba(0, 229, 255, 0.35);
      --blue-accent: #38bdf8;
      --purple-accent: #a78bfa;
      --emerald-safe: #10b981;
      --amber-warn: #f59e0b;
      --rose-alert: #f43f5e;

      --text-main: #f8fafc;
      --text-muted: #94a3b8;
      --text-sub: #64748b;

      --font-main: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
      --font-heading: 'Outfit', sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      background-color: var(--bg-dark);
      color: var(--text-main);
      font-family: var(--font-main);
      overflow: hidden;
      height: 100vh;
      width: 100vw;
      user-select: none;
      background-image:
        radial-gradient(circle at 10% 15%, rgba(0, 229, 255, 0.08) 0%, transparent 45%),
        radial-gradient(circle at 90% 85%, rgba(167, 139, 250, 0.08) 0%, transparent 45%),
        linear-gradient(to bottom, rgba(30, 41, 59, 0.3) 1px, transparent 1px),
        linear-gradient(to right, rgba(30, 41, 59, 0.3) 1px, transparent 1px);
      background-size: 100% 100%, 100% 100%, 36px 36px, 36px 36px;
    }

    #topProgressBar {
      position: fixed;
      top: 0; left: 0; height: 4px;
      background: linear-gradient(90deg, var(--cyan-neon), var(--purple-accent));
      width: 0%; z-index: 1000;
      transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
      box-shadow: 0 0 12px var(--cyan-neon);
    }

    header.hud-header {
      position: fixed;
      top: 4px; left: 0; right: 0; height: 50px;
      display: flex; align-items: center; justify-content: space-between;
      padding: 0 24px;
      background: rgba(5, 8, 17, 0.90);
      backdrop-filter: blur(14px);
      border-bottom: 1px solid rgba(255, 255, 255, 0.08);
      z-index: 100;
    }

    .hud-title-group { display: flex; align-items: center; gap: 12px; }
    .badge-topic {
      background: rgba(0, 229, 255, 0.15);
      color: var(--cyan-neon);
      border: 1px solid rgba(0, 229, 255, 0.4);
      padding: 3px 8px; border-radius: 4px;
      font-family: var(--font-mono); font-size: 12px; font-weight: 700;
    }
    .hud-main-title {
      font-family: var(--font-heading); font-size: 15px; font-weight: 700;
      color: #ffffff; letter-spacing: 0.5px;
    }
    .hud-actions { display: flex; align-items: center; gap: 8px; }
    .btn-hud {
      background: rgba(15, 23, 42, 0.8);
      border: 1px solid rgba(255, 255, 255, 0.12);
      color: var(--text-main);
      padding: 5px 11px; border-radius: 6px;
      font-family: var(--font-main); font-size: 12px; font-weight: 600;
      cursor: pointer; display: flex; align-items: center; gap: 6px;
      transition: all 0.2s ease;
    }
    .btn-hud:hover {
      border-color: var(--cyan-neon); color: var(--cyan-neon);
      box-shadow: 0 0 10px rgba(0, 229, 255, 0.2);
    }
    .btn-hud.active {
      background: var(--cyan-neon); color: #060913; font-weight: 700;
      border-color: var(--cyan-neon);
    }
    .slide-counter {
      font-family: var(--font-mono); font-size: 13px; color: var(--text-muted);
      padding: 0 8px;
    }
    .slide-counter span { color: var(--cyan-neon); font-weight: 700; }

    #viewport {
      position: absolute; top: 54px; left: 0; right: 0; bottom: 36px;
      overflow: hidden; display: flex; align-items: center; justify-content: center;
    }
    .slide {
      position: absolute; width: 96%; max-width: 1540px; height: 95%; max-height: 870px;
      background: var(--bg-card); backdrop-filter: blur(18px);
      border: 1px solid var(--border-card); border-radius: 14px;
      padding: 22px 30px; display: none; flex-direction: column;
      opacity: 0; pointer-events: none;
      transform: translateY(14px) scale(0.99);
      transition: opacity 0.25s ease, transform 0.25s cubic-bezier(0.16, 1, 0.3, 1);
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.1);
      overflow-y: hidden;
    }
    .slide.active {
      display: flex; opacity: 1; pointer-events: auto; transform: translateY(0) scale(1);
    }

    .slide-header {
      display: flex; justify-content: space-between; align-items: flex-start;
      margin-bottom: 12px; border-bottom: 1px solid rgba(255, 255, 255, 0.08);
      padding-bottom: 6px; flex-shrink: 0;
    }
    .slide-title-wrap { display: flex; flex-direction: column; gap: 2px; }
    .slide-num-badge {
      font-family: var(--font-mono); font-size: 11px; font-weight: 700;
      color: var(--cyan-neon); text-transform: uppercase; letter-spacing: 1px;
    }
    .slide-title {
      font-family: var(--font-heading); font-size: clamp(20px, 1.7vw, 25px);
      font-weight: 700; color: #ffffff; line-height: 1.2;
    }
    .slide-subtitle { font-size: clamp(12.5px, 0.95vw, 14px); color: var(--text-muted); }
    .slide-tag {
      font-family: var(--font-mono); font-size: 11px; padding: 4px 10px;
      border-radius: 12px; background: rgba(255, 255, 255, 0.06);
      border: 1px solid rgba(255, 255, 255, 0.12); color: var(--text-muted);
    }

    .slide-body {
      flex: 1; display: flex; flex-direction: column; gap: 12px;
      min-height: 0; justify-content: space-between;
    }

    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; flex: 1; min-height: 0; }
    .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; flex: 1; min-height: 0; }
    .grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; flex: 1; min-height: 0; }

    .card {
      background: rgba(15, 23, 42, 0.65); border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 10px; padding: 14px 18px; display: flex; flex-direction: column;
      gap: 10px; transition: all 0.2s ease; position: relative;
    }
    .card:hover {
      border-color: var(--border-card-active); background: var(--bg-card-hover);
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
    }
    .card.track-lane { border-top: 3px solid #38bdf8; }
    .card.track-det { border-top: 3px solid #10b981; }
    .card.track-depth { border-top: 3px solid #f59e0b; }

    .card-title {
      font-family: var(--font-heading); font-size: clamp(15px, 1.2vw, 18px);
      font-weight: 700; color: #ffffff; display: flex; align-items: center; gap: 8px;
    }

    .bullet-list { list-style: none; display: flex; flex-direction: column; gap: 6px; }
    .bullet-list li {
      font-size: clamp(12.5px, 0.95vw, 13.5px); color: #cbd5e1;
      line-height: 1.45; position: relative; padding-left: 16px;
    }
    .bullet-list li::before {
      content: '▹'; position: absolute; left: 0; color: var(--cyan-neon); font-size: 13px;
    }

    .metric-box {
      display: grid; grid-template-columns: 1fr 1fr; gap: 8px;
      margin-top: auto; padding-top: 8px; border-top: 1px solid rgba(255, 255, 255, 0.08);
    }
    .metric-item {
      background: rgba(0, 0, 0, 0.25); border-radius: 6px; padding: 6px 8px;
      border: 1px solid rgba(255, 255, 255, 0.05); text-align: center;
    }
    .metric-val {
      font-family: var(--font-mono); font-size: clamp(14px, 1.1vw, 17px);
      font-weight: 700; color: var(--cyan-neon);
    }
    .metric-lbl { font-size: 10.5px; color: var(--text-muted); text-transform: uppercase; margin-top: 1px; }

    table.hud-table {
      width: 100%; border-collapse: collapse; font-size: clamp(12px, 0.9vw, 13px);
    }
    table.hud-table th {
      background: rgba(30, 41, 59, 0.7); color: var(--cyan-neon);
      font-family: var(--font-heading); font-weight: 600; text-align: left;
      padding: 6px 8px; border-bottom: 1px solid rgba(0, 229, 255, 0.3);
    }
    table.hud-table td {
      padding: 5px 8px; border-bottom: 1px solid rgba(255, 255, 255, 0.06);
      color: #e2e8f0; vertical-align: middle;
    }
    table.hud-table tr:hover td { background: rgba(56, 189, 248, 0.05); }

    .badge-safe { background: rgba(16, 185, 129, 0.2); color: #10b981; border: 1px solid #10b981; padding: 2px 7px; border-radius: 4px; font-weight: bold; font-size: 11.5px; }
    .badge-warn { background: rgba(245, 158, 11, 0.2); color: #f59e0b; border: 1px solid #f59e0b; padding: 2px 7px; border-radius: 4px; font-weight: bold; font-size: 11.5px; }
    .badge-alert { background: rgba(244, 63, 94, 0.2); color: #f43f5e; border: 1px solid #f43f5e; padding: 2px 7px; border-radius: 4px; font-weight: bold; font-size: 11.5px; }

    /* Footer */
    footer.hud-footer {
      position: fixed; bottom: 0; left: 0; right: 0; height: 36px;
      display: flex; align-items: center; justify-content: space-between;
      padding: 0 24px; background: rgba(5, 8, 17, 0.95);
      border-top: 1px solid rgba(255, 255, 255, 0.06); font-size: 11px;
      color: var(--text-muted); z-index: 100;
    }
    .hud-status-items { display: flex; gap: 16px; align-items: center; }
    .hud-status-item { display: flex; align-items: center; gap: 6px; font-family: var(--font-mono); }
    .dot-pulse {
      width: 7px; height: 7px; border-radius: 50%;
      background: var(--emerald-safe); box-shadow: 0 0 6px var(--emerald-safe);
    }

    /* Speaker Notes */
    #notesDrawer {
      position: fixed; top: 54px; right: -560px; width: 540px; bottom: 36px;
      background: rgba(8, 14, 28, 0.98); backdrop-filter: blur(24px);
      border-left: 1px solid var(--border-card-active);
      box-shadow: -12px 0 45px rgba(0, 0, 0, 0.7); z-index: 200;
      transition: right 0.3s cubic-bezier(0.16, 1, 0.3, 1);
      display: flex; flex-direction: column; padding: 18px 20px;
    }
    #notesDrawer.open { right: 0; }
    .drawer-header {
      display: flex; align-items: center; justify-content: space-between;
      margin-bottom: 10px; border-bottom: 1px solid rgba(255, 255, 255, 0.1); padding-bottom: 6px;
    }
    .drawer-title {
      font-family: var(--font-heading); font-size: 15px; font-weight: 700;
      color: var(--cyan-neon); display: flex; align-items: center; gap: 8px;
    }
    .drawer-body {
      flex: 1; overflow-y: auto; font-size: 13px; line-height: 1.55; color: #cbd5e1; padding-right: 6px;
    }
    .drawer-body h4 {
      color: #ffffff; font-size: 14px; margin: 0 0 8px 0;
      border-left: 3px solid var(--cyan-neon); padding-left: 8px;
    }
    .notes-section {
      margin-top: 8px; background: rgba(255, 255, 255, 0.03);
      border-radius: 6px; padding: 8px 10px; border: 1px solid rgba(255, 255, 255, 0.06);
    }
    .notes-heading {
      font-size: 11px; font-weight: 700; letter-spacing: 0.5px;
      margin-bottom: 4px; text-transform: uppercase; font-family: var(--font-mono);
    }

    /* Overview Modal */
    #overviewModal {
      position: fixed; inset: 0; background: rgba(5, 8, 16, 0.95);
      backdrop-filter: blur(24px); z-index: 300; display: none;
      flex-direction: column; padding: 30px 44px; overflow-y: auto;
    }
    #overviewModal.open { display: flex; }
    .overview-grid {
      display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
      gap: 14px; margin-top: 16px;
    }
    .overview-card {
      background: var(--bg-card); border: 1px solid var(--border-card);
      border-radius: 8px; padding: 12px; cursor: pointer; transition: all 0.2s ease;
      display: flex; flex-direction: column; gap: 4px;
    }
    .overview-card:hover {
      border-color: var(--cyan-neon); transform: translateY(-2px);
      box-shadow: 0 8px 20px rgba(0, 229, 255, 0.25);
    }
    .overview-card.current {
      border: 2px solid var(--cyan-neon); background: rgba(0, 229, 255, 0.12);
    }
    .overview-card .num { font-family: var(--font-mono); font-size: 11px; color: var(--cyan-neon); font-weight: 700; }
    .overview-card .title { font-family: var(--font-heading); font-size: 12.5px; font-weight: 600; color: #ffffff; }

    /* SVG Chart elements */
    .chart-container {
      width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; position: relative;
    }
    svg.hud-chart { width: 100%; height: 100%; overflow: visible; }
  </style>
</head>

<body>
  <div id="topProgressBar"></div>

  <!-- HUD Header -->
  <header class="hud-header">
    <div class="hud-title-group">
      <span class="badge-topic">FA26AI50</span>
      <span style="color: var(--text-sub);">|</span>
      <span class="hud-main-title">DEFENSE REVIEW 2 • MULTI-TASK ADAS PERCEPTION &amp; REAL-TIME SAFETY</span>
    </div>
    <div class="hud-actions">
      <div class="slide-counter">SLIDE <span id="currSlideNum">01</span> / <span>28</span></div>
      <button class="btn-hud" id="btnPrev" title="Previous Slide (←)">◀ Prev</button>
      <button class="btn-hud" id="btnNext" title="Next Slide (→)">Next ▶</button>
      <button class="btn-hud" id="btnOverview" title="Overview Grid (O)">⊞ Grid</button>
      <button class="btn-hud" id="btnNotes" title="Speaker Notes (N)">📝 Notes</button>
      <button class="btn-hud" id="btnFullscreen" title="Fullscreen (F)">⛶</button>
    </div>
  </header>

  <main id="viewport">
"""

HTML_FOOTER = """
  </main>

  <!-- HUD Footer -->
  <footer class="hud-footer">
    <div class="hud-status-items">
      <div class="hud-status-item"><div class="dot-pulse"></div><span>PIPELINE ENGINE: ONLINE (FP16)</span></div>
      <div class="hud-status-item"><span>HARDWARE: 2 x TESLA T4 16GB</span></div>
      <div class="hud-status-item"><span>E2E LATENCY: 30.27ms (33.0 FPS)</span></div>
      <div class="hud-status-item"><span>DATA CONTRACT: FrameRecord v1.0</span></div>
    </div>
    <div class="hud-status-items">
      <span>Đề tài KLTN: FA26AI50 • Nhóm: GFA26AI09</span>
      <span>Review 2</span>
    </div>
  </footer>

  <!-- Speaker Notes Drawer -->
  <aside id="notesDrawer">
    <div class="drawer-header">
      <div class="drawer-title">📝 SPEAKER NOTES — HƯỚNG DẪN THUYẾT TRÌNH</div>
      <button class="btn-hud" id="btnCloseNotes">✕ Đóng</button>
    </div>
    <div class="drawer-body" id="notesContent">
      <!-- Dynamic notes loaded via JS -->
    </div>
  </aside>

  <!-- Overview Grid Modal -->
  <div id="overviewModal">
    <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 10px;">
      <h3 style="font-family: var(--font-heading); color: var(--cyan-neon); font-size: 20px;">DANH MỤC 28 SLIDE BÁO CÁO REVIEW 2</h3>
      <button class="btn-hud" id="btnCloseOverview">✕ Đóng (ESC)</button>
    </div>
    <div class="overview-grid" id="overviewGrid"></div>
  </div>

  <script>
    const totalSlides = 28;
    let currentSlide = 1;
    const slides = Array.from(document.querySelectorAll('.slide'));
    const progressBar = document.getElementById('topProgressBar');
    const currSlideNumEl = document.getElementById('currSlideNum');
    const notesDrawer = document.getElementById('notesDrawer');
    const notesContent = document.getElementById('notesContent');
    const overviewModal = document.getElementById('overviewModal');
    const overviewGrid = document.getElementById('overviewGrid');

    // Build Overview Grid Cards
    for (let i = 1; i <= totalSlides; i++) {
      const card = document.createElement('div');
      card.className = `overview-card ${i === 1 ? 'current' : ''}`;
      card.dataset.slide = i;
      const slideEl = document.getElementById(`slide-${i}`);
      const title = slideEl ? slideEl.querySelector('.slide-title').textContent : `Slide ${i}`;
      card.innerHTML = `
        <div class="num">SLIDE ${i.toString().padStart(2, '0')}</div>
        <div class="title">${title}</div>
      `;
      card.addEventListener('click', () => {
        goToSlide(i);
        closeOverview();
      });
      overviewGrid.appendChild(card);
    }

    function renderMathIfAvailable(targetEl) {
      if (window.renderMathInElement && targetEl) {
        renderMathInElement(targetEl, {
          delimiters: [
            { left: '$$', right: '$$', display: true },
            { left: '$', right: '$', display: false }
          ],
          throwOnError: false
        });
        return true;
      }
      return false;
    }

    function updatePresentation() {
      slides.forEach((slide, idx) => {
        const slideNum = idx + 1;
        if (slideNum === currentSlide) {
          slide.classList.add('active');
        } else {
          slide.classList.remove('active');
        }
      });

      const progressPercent = ((currentSlide - 1) / (totalSlides - 1)) * 100;
      progressBar.style.width = `${progressPercent}%`;
      currSlideNumEl.textContent = currentSlide.toString().padStart(2, '0');
      notesContent.innerHTML = speakerNotes[currentSlide] || '<p>Không có ghi chú cho slide này.</p>';

      const activeSlideEl = slides[currentSlide - 1];
      if (activeSlideEl && !activeSlideEl.dataset.mathRendered) {
        if (renderMathIfAvailable(activeSlideEl)) {
          activeSlideEl.dataset.mathRendered = "true";
        }
      }
      renderMathIfAvailable(notesContent);

      document.querySelectorAll('.overview-card').forEach(card => {
        if (parseInt(card.dataset.slide) === currentSlide) {
          card.classList.add('current');
        } else {
          card.classList.remove('current');
        }
      });
    }

    function nextSlide() { if (currentSlide < totalSlides) { currentSlide++; updatePresentation(); } }
    function prevSlide() { if (currentSlide > 1) { currentSlide--; updatePresentation(); } }
    function goToSlide(num) { if (num >= 1 && num <= totalSlides) { currentSlide = num; updatePresentation(); } }

    function toggleNotes() {
      notesDrawer.classList.toggle('open');
      document.getElementById('btnNotes').classList.toggle('active');
    }
    function toggleOverview() {
      overviewModal.classList.toggle('open');
      document.getElementById('btnOverview').classList.toggle('active');
    }
    function closeOverview() {
      overviewModal.classList.remove('open');
      document.getElementById('btnOverview').classList.remove('active');
    }
    function toggleFullscreen() {
      if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen().catch(err => alert(err.message));
      } else {
        document.exitFullscreen();
      }
    }

    document.getElementById('btnNext').addEventListener('click', nextSlide);
    document.getElementById('btnPrev').addEventListener('click', prevSlide);
    document.getElementById('btnNotes').addEventListener('click', toggleNotes);
    document.getElementById('btnCloseNotes').addEventListener('click', toggleNotes);
    document.getElementById('btnOverview').addEventListener('click', toggleOverview);
    document.getElementById('btnCloseOverview').addEventListener('click', closeOverview);
    document.getElementById('btnFullscreen').addEventListener('click', toggleFullscreen);

    window.addEventListener('keydown', (e) => {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
      if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') { e.preventDefault(); nextSlide(); }
      else if (e.key === 'ArrowLeft' || e.key === 'Backspace' || e.key === 'PageUp') { e.preventDefault(); prevSlide(); }
      else if (e.key === 'Home') { e.preventDefault(); goToSlide(1); }
      else if (e.key === 'End') { e.preventDefault(); goToSlide(totalSlides); }
      else if (e.key === 'n' || e.key === 'N') { e.preventDefault(); toggleNotes(); }
      else if (e.key === 'o' || e.key === 'O') { e.preventDefault(); toggleOverview(); }
      else if (e.key === 'f' || e.key === 'F') { e.preventDefault(); toggleFullscreen(); }
      else if (e.key === 'Escape') { closeOverview(); notesDrawer.classList.remove('open'); document.getElementById('btnNotes').classList.remove('active'); }
    });

    window.addEventListener('DOMContentLoaded', () => {
      updatePresentation();
      setTimeout(() => {
        const activeSlideEl = slides[currentSlide - 1];
        if (activeSlideEl && !activeSlideEl.dataset.mathRendered) {
          if (renderMathIfAvailable(activeSlideEl)) { activeSlideEl.dataset.mathRendered = "true"; }
        }
        renderMathIfAvailable(notesContent);
      }, 300);
    });
  </script>
</body>
</html>
"""

print("[+] Template frames configured.")
