import os
from slides_content_5_to_16 import (
    SLIDE_05, SLIDE_06, SLIDE_07, SLIDE_08,
    SLIDE_09, SLIDE_10, SLIDE_11, SLIDE_12,
    SLIDE_13, SLIDE_14, SLIDE_15, SLIDE_16
)
from slides_content_17_to_27 import (
    SLIDE_17, SLIDE_18, SLIDE_19, SLIDE_20,
    SLIDE_21, SLIDE_22, SLIDE_23, SLIDE_24,
    SLIDE_25, SLIDE_26, SLIDE_27
)
from speaker_notes_all import SPEAKER_NOTES_JS

template_path = 'e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html'
with open(template_path, 'r', encoding='utf-8') as f:
    r1_content = f.read()

r1_lines = r1_content.splitlines(keepends=True)

# Exact 0-indexed line slices based on verified line numbers
# 1306: <!-- ================= SLIDE 1: TITLE ================= --> (index 1305)
# 1352: </section> (index 1351)
# 1354: <!-- ================= SLIDE 2: TEAM INFO ================= --> (index 1353)
# 1461: </section> (index 1460)
# 1463: <!-- ================= SLIDE 3: PROBLEM STATEMENT ================= --> (index 1462)
# 1601: </section> (index 1600)
# 1603: <!-- ================= SLIDE 4: RQ & GAP ================= --> (index 1602)
# 1646: </section> (index 1645)
# 2972: <!-- ================= SLIDE 17: THANK YOU & Q&A ================= --> (index 2971)
# 3036: </section> (index 3035)
# 3038: </main> (index 3037)

script_idx = None
for i, l in enumerate(r1_lines):
    if '<script>' in l and i > 3037:
        script_idx = i
        break

# 1. Head and Header Navigation (Lines 0 to 1304)
head_and_nav = "".join(r1_lines[:1305])
head_and_nav = head_and_nav.replace(
    '<div class="slide-counter"><span id="currSlideNum">01</span> / <span id="totalSlideNum">15</span></div>',
    '<div class="slide-counter"><span id="currSlideNum">01</span> / <span id="totalSlideNum">28</span></div>'
).replace(
    '<title>FA26AI50 — Real-Time Vision ADAS: Capstone Project Review 1 (English)</title>',
    '<title>FA26AI50 — Real-Time Vision ADAS: Capstone Project Review 2 (English)</title>'
)

# 2. 100% Verbatim Slides 1, 2, 3, 4
verbatim_slide1 = "".join(r1_lines[1305:1352]) + "\n"
verbatim_slide2 = "".join(r1_lines[1353:1461]) + "\n"
verbatim_slide3 = "".join(r1_lines[1462:1601]) + "\n"
verbatim_slide4 = "".join(r1_lines[1602:1646]) + "\n"

# 3. Slides 5 to 27
slides_5_to_27 = "".join([
    SLIDE_05, SLIDE_06, SLIDE_07, SLIDE_08,
    SLIDE_09, SLIDE_10, SLIDE_11, SLIDE_12,
    SLIDE_13, SLIDE_14, SLIDE_15, SLIDE_16,
    SLIDE_17, SLIDE_18, SLIDE_19, SLIDE_20,
    SLIDE_21, SLIDE_22, SLIDE_23, SLIDE_24,
    SLIDE_25, SLIDE_26, SLIDE_27
])

# 4. 100% Verbatim Final Slide (Review 1 Slide 17 -> Review 2 Slide 28)
verbatim_slide_final_raw = "".join(r1_lines[2971:3036]) + "\n"
verbatim_slide28 = verbatim_slide_final_raw.replace(
    '<!-- ================= SLIDE 17: THANK YOU & Q&A ================= -->',
    '<!-- ================= SLIDE 28: THANK YOU & Q&A ================= -->'
).replace(
    'id="slide-17" data-slide="17"',
    'id="slide-28" data-slide="28"'
).replace(
    'Slide 17 • Thank You & Q&A',
    'Slide 28 • Thank You & Q&A'
)

# 5. Footer and Drawers (between </main> and <script>)
footer_and_drawers = "".join(r1_lines[3037:script_idx])
footer_and_drawers = footer_and_drawers.replace(
    '15 SLIDES - CAPSTONE DEFENSE REVIEW 1',
    '28 SLIDES - CAPSTONE DEFENSE REVIEW 2'
)

# 6. JavaScript Presentation Engine with 28 slides and complete speaker notes
js_engine_code = """  <script>
""" + SPEAKER_NOTES_JS + """
    // Engine State
    let currentSlide = 1;
    const totalSlides = 28;

    const slides = document.querySelectorAll('.slide');
    const progressBar = document.getElementById('topProgressBar');
    const currSlideNumEl = document.getElementById('currSlideNum');
    const totalSlideNumEl = document.getElementById('totalSlideNum');
    const notesDrawer = document.getElementById('notesDrawer');
    const notesContent = document.getElementById('notesContent');
    const overviewModal = document.getElementById('overviewModal');
    const overviewGrid = document.getElementById('overviewGrid');

    totalSlideNumEl.textContent = totalSlides.toString().padStart(2, '0');

    // Build Overview Grid Cards for all 28 slides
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

      // Update progress bar
      const progressPercent = ((currentSlide - 1) / (totalSlides - 1)) * 100;
      progressBar.style.width = `${progressPercent}%`;

      // Update counter
      currSlideNumEl.textContent = currentSlide.toString().padStart(2, '0');

      // Update speaker notes content
      notesContent.innerHTML = speakerNotes[currentSlide] || '<p>No speaker notes for this slide.</p>';

      // Render math only once per slide (lazy on activation) and inside current notes
      const activeSlideEl = slides[currentSlide - 1];
      if (activeSlideEl && !activeSlideEl.dataset.mathRendered) {
        if (renderMathIfAvailable(activeSlideEl)) {
          activeSlideEl.dataset.mathRendered = "true";
        }
      }
      renderMathIfAvailable(notesContent);

      // Update overview active card
      document.querySelectorAll('.overview-card').forEach(card => {
        if (parseInt(card.dataset.slide) === currentSlide) {
          card.classList.add('current');
        } else {
          card.classList.remove('current');
        }
      });
    }

    function nextSlide() {
      if (currentSlide < totalSlides) {
        currentSlide++;
        updatePresentation();
      }
    }

    function prevSlide() {
      if (currentSlide > 1) {
        currentSlide--;
        updatePresentation();
      }
    }

    function goToSlide(num) {
      if (num >= 1 && num <= totalSlides) {
        currentSlide = num;
        updatePresentation();
      }
    }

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

    // Event Listeners
    document.getElementById('btnNext').addEventListener('click', nextSlide);
    document.getElementById('btnPrev').addEventListener('click', prevSlide);
    document.getElementById('btnNotes').addEventListener('click', toggleNotes);
    document.getElementById('btnCloseNotes').addEventListener('click', toggleNotes);
    document.getElementById('btnOverview').addEventListener('click', toggleOverview);
    document.getElementById('btnCloseOverview').addEventListener('click', closeOverview);
    document.getElementById('btnFullscreen').addEventListener('click', toggleFullscreen);

    // Keyboard Navigation
    window.addEventListener('keydown', (e) => {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;

      if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') {
        e.preventDefault();
        nextSlide();
      } else if (e.key === 'ArrowLeft' || e.key === 'Backspace' || e.key === 'PageUp') {
        e.preventDefault();
        prevSlide();
      } else if (e.key === 'Home') {
        e.preventDefault();
        goToSlide(1);
      } else if (e.key === 'End') {
        e.preventDefault();
        goToSlide(totalSlides);
      } else if (e.key === 'n' || e.key === 'N') {
        e.preventDefault();
        toggleNotes();
      } else if (e.key === 'o' || e.key === 'O') {
        e.preventDefault();
        toggleOverview();
      } else if (e.key === 'f' || e.key === 'F') {
        e.preventDefault();
        toggleFullscreen();
      } else if (e.key === 'Escape') {
        closeOverview();
        notesDrawer.classList.remove('open');
        document.getElementById('btnNotes').classList.remove('active');
      }
    });

    // Touch Swipe Navigation
    let touchStartX = 0;
    let touchEndX = 0;
    window.addEventListener('touchstart', e => { touchStartX = e.changedTouches[0].screenX; }, false);
    window.addEventListener('touchend', e => {
      touchEndX = e.changedTouches[0].screenX;
      if (touchEndX < touchStartX - 60) nextSlide();
      if (touchEndX > touchStartX + 60) prevSlide();
    }, false);

    // Initial Presentation render on load
    window.addEventListener('DOMContentLoaded', () => {
      updatePresentation();
      setTimeout(() => {
        const activeSlideEl = slides[currentSlide - 1];
        if (activeSlideEl && !activeSlideEl.dataset.mathRendered) {
          if (renderMathIfAvailable(activeSlideEl)) {
            activeSlideEl.dataset.mathRendered = "true";
          }
        }
        renderMathIfAvailable(notesContent);
      }, 300);
    });
  </script>
</body>

</html>
"""

full_html = (
    head_and_nav
    + verbatim_slide1
    + verbatim_slide2
    + verbatim_slide3
    + verbatim_slide4
    + slides_5_to_27
    + verbatim_slide28
    + footer_and_drawers
    + js_engine_code
)

out_path_ref = 'e:/KLTN-ADAS/reference/adas_review_2_presentation_en.html'
out_path_root = 'e:/KLTN-ADAS/adas_review_2_presentation_en.html'

with open(out_path_ref, 'w', encoding='utf-8') as f:
    f.write(full_html)
print(f"Written: {out_path_ref} ({len(full_html)} bytes)")

with open(out_path_root, 'w', encoding='utf-8') as f:
    f.write(full_html)
print(f"Written: {out_path_root} ({len(full_html)} bytes)")
