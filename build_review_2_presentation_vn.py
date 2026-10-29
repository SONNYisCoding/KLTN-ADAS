import os
import re
from slides_content_vn_5_to_16 import (
    SLIDE_05_VN, SLIDE_06_VN, SLIDE_07_VN, SLIDE_08_VN,
    SLIDE_09_VN, SLIDE_10_VN, SLIDE_11_VN, SLIDE_12_VN,
    SLIDE_13_VN, SLIDE_14_VN, SLIDE_15_VN, SLIDE_16_VN
)
from slides_content_vn_17_to_27 import (
    SLIDE_17_VN, SLIDE_18_VN, SLIDE_19_VN, SLIDE_20_VN,
    SLIDE_21_VN, SLIDE_22_VN, SLIDE_23_VN, SLIDE_24_VN,
    SLIDE_25_VN, SLIDE_26_VN, SLIDE_27_VN
)
from speaker_notes_vn import SPEAKER_NOTES_VN_JS

template_path = 'e:/KLTN-ADAS/reference/adas_review_1_presentation.html'
with open(template_path, 'r', encoding='utf-8') as f:
    r1_vn_content = f.read()

r1_vn_lines = r1_vn_content.splitlines(keepends=True)

def find_slide_bounds(lines, s_id):
    s_start = None
    s_end = None
    for i, l in enumerate(lines):
        if f'id="{s_id}"' in l:
            # Check if previous line is the comment
            if i > 0 and '<!-- ===' in lines[i-1]:
                s_start = i - 1
            else:
                s_start = i
        elif s_start is not None and '</section>' in l:
            s_end = i + 1
            break
    return s_start, s_end

s1_start, s1_end = find_slide_bounds(r1_vn_lines, 'slide-1')
s2_start, s2_end = find_slide_bounds(r1_vn_lines, 'slide-2')
s3_start, s3_end = find_slide_bounds(r1_vn_lines, 'slide-3')
s4_start, s4_end = find_slide_bounds(r1_vn_lines, 'slide-4')
s17_start, s17_end = find_slide_bounds(r1_vn_lines, 'slide-17')

print(f"Slide 1: {s1_start} to {s1_end}")
print(f"Slide 2: {s2_start} to {s2_end}")
print(f"Slide 3: {s3_start} to {s3_end}")
print(f"Slide 4: {s4_start} to {s4_end}")
print(f"Slide 17: {s17_start} to {s17_end}")

# 1. Head and Navigation
head_and_nav = "".join(r1_vn_lines[:s1_start])
head_and_nav = head_and_nav.replace(
    '<div class="slide-counter"><span id="currSlideNum">01</span> / <span id="totalSlideNum">15</span></div>',
    '<div class="slide-counter"><span id="currSlideNum">01</span> / <span id="totalSlideNum">28</span></div>'
).replace(
    '<title>FA26AI50 — Real-Time Vision ADAS: Capstone Project Review 1 (Tiếng Việt)</title>',
    '<title>FA26AI50 — Real-Time Vision ADAS: Capstone Project Review 2 (Tiếng Việt)</title>'
)

# 2. Verbatim Slides 1, 2, 3, 4
verbatim_slide1 = "".join(r1_vn_lines[s1_start:s1_end]) + "\n"
verbatim_slide2 = "".join(r1_vn_lines[s2_start:s2_end]) + "\n"
verbatim_slide3 = "".join(r1_vn_lines[s3_start:s3_end]) + "\n"
verbatim_slide4 = "".join(r1_vn_lines[s4_start:s4_end]) + "\n"

# 3. Vietnamese Slides 5 to 27
slides_5_to_27_vn = "".join([
    SLIDE_05_VN, SLIDE_06_VN, SLIDE_07_VN, SLIDE_08_VN,
    SLIDE_09_VN, SLIDE_10_VN, SLIDE_11_VN, SLIDE_12_VN,
    SLIDE_13_VN, SLIDE_14_VN, SLIDE_15_VN, SLIDE_16_VN,
    SLIDE_17_VN, SLIDE_18_VN, SLIDE_19_VN, SLIDE_20_VN,
    SLIDE_21_VN, SLIDE_22_VN, SLIDE_23_VN, SLIDE_24_VN,
    SLIDE_25_VN, SLIDE_26_VN, SLIDE_27_VN
])

# 4. Verbatim Final Slide (Review 1 Slide 17 -> Review 2 Slide 28)
verbatim_slide_final_raw = "".join(r1_vn_lines[s17_start:s17_end]) + "\n"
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

# 5. Footer and drawers
main_end_idx = None
script_idx = None
for i, l in enumerate(r1_vn_lines):
    if '</main>' in l and i > s17_end:
        main_end_idx = i
    elif '<script>' in l and main_end_idx is not None and i > main_end_idx:
        script_idx = i
        break

footer_and_drawers = "".join(r1_vn_lines[main_end_idx:script_idx])
footer_and_drawers = footer_and_drawers.replace(
    '15 SLIDES - CAPSTONE DEFENSE REVIEW 1',
    '28 SLIDES - CAPSTONE DEFENSE REVIEW 2'
)

# 6. JavaScript Presentation Engine with 28 slides and complete Vietnamese speaker notes
js_engine_code = """  <script>
""" + SPEAKER_NOTES_VN_JS + """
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

    // Build Overview Grid Cards for all 28 slides with safe fallback
    for (let i = 1; i <= totalSlides; i++) {
      const card = document.createElement('div');
      card.className = `overview-card ${i === 1 ? 'current' : ''}`;
      card.dataset.slide = i;

      const slideEl = document.getElementById(`slide-${i}`);
      const title = slideEl ? (slideEl.querySelector('.slide-title')?.textContent || `Slide ${i}`) : `Slide ${i}`;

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
      notesContent.innerHTML = speakerNotes[currentSlide] || '<p>Không có ghi chú cho slide này.</p>';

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

    // Event Listeners for Buttons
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

full_vn_html = (
    head_and_nav
    + verbatim_slide1
    + verbatim_slide2
    + verbatim_slide3
    + verbatim_slide4
    + slides_5_to_27_vn
    + verbatim_slide28
    + footer_and_drawers
    + js_engine_code
)

out_path_ref = 'e:/KLTN-ADAS/reference/adas_review_2_presentation.html'
out_path_root = 'e:/KLTN-ADAS/adas_review_2_presentation.html'

with open(out_path_ref, 'w', encoding='utf-8') as f:
    f.write(full_vn_html)
print(f"Written Vietnamese Presentation: {out_path_ref} ({len(full_vn_html)} bytes)")

with open(out_path_root, 'w', encoding='utf-8') as f:
    f.write(full_vn_html)
print(f"Written Vietnamese Presentation: {out_path_root} ({len(full_vn_html)} bytes)")
