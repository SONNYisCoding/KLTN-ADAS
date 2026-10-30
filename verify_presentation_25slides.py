# verify_presentation_25slides.py
import re

def verify_deck(file_path, lang="en"):
    print(f"\n=======================================================")
    print(f"VERIFYING 25-SLIDE DECK: {file_path} ({lang.upper()})")
    print(f"=======================================================")
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Slide count
    slide_ids = re.findall(r'<section class="slide[^"]*" id="slide-(\d+)"', content)
    data_slides = re.findall(r'data-slide="(\d+)"', content)

    print(f"Total slides found in HTML: {len(slide_ids)}")
    assert len(slide_ids) == 25, f"Expected exactly 25 slides, but found {len(slide_ids)}"
    assert len(data_slides) == 25, f"Expected exactly 25 data-slide attributes, found {len(data_slides)}"

    expected_ids = [str(i) for i in range(1, 26)]
    assert slide_ids == expected_ids, f"Slide IDs do not match 1..25 sequence: {slide_ids}"
    assert data_slides == expected_ids, f"Data-slide values do not match 1..25 sequence: {data_slides}"
    print("All 25 slide IDs and data-slide attributes match perfectly (1 to 25)!")

    # 2. Check total slide counter
    assert '<span id="totalSlideNum">25</span>' in content, "totalSlideNum does not equal 25!"
    assert "totalSlides = 28" not in content, "Found stale totalSlides = 28 in JavaScript runtime!"
    assert ("const totalSlides = 25;" in content or "querySelectorAll('.slide').length || 25" in content), "totalSlides JS variable is not 25!"
    print("Navigation counter totalSlideNum and JavaScript totalSlides are both 25!")

    # 3. Check interactive buttons
    buttons = ["btnPrev", "btnNext", "btnOverview", "btnNotes", "btnFullscreen", "btnCloseNotes", "btnCloseOverview"]
    for b in buttons:
        assert f'id="{b}"' in content, f"Button {b} missing from HTML DOM!"
    print("All interactive control buttons exist in DOM!")

    # 4. Check Review 1 verbatim inheritance for Slides 1, 2, 3, 4
    r1_file = "reference/adas_review_1_presentation_en.html" if lang == "en" else "reference/adas_review_1_presentation.html"
    with open(r1_file, "r", encoding="utf-8") as rf:
        r1_content = rf.read()

    pattern = re.compile(r'(<section class="slide[^"]*" id="slide-(\d+)"[\s\S]*?</section>)')
    r1_slides = {int(m.group(2)): m.group(1).strip() for m in pattern.finditer(r1_content)}
    curr_slides = {int(m.group(2)): m.group(1).strip() for m in pattern.finditer(content)}

    for s_id in [1, 2, 3, 4]:
        r1_s = r1_slides[s_id]
        curr_s = curr_slides[s_id]
        assert r1_s == curr_s, f"Slide {s_id} is NOT verbatim identical to Review 1!"
    print("Slides 1, 2, 3, 4 are 100% VERBATIM character-for-character identical to Review 1!")

    # 5. Check Slide 25 inheritance (Review 1 Slide 17)
    r1_s17 = r1_slides[17]
    curr_s25 = curr_slides[25]
    # Slide 25 should match Slide 17 except id, data-slide, badge
    r1_s17_adjusted = r1_s17.replace('id="slide-17"', 'id="slide-25"').replace('data-slide="17"', 'data-slide="25"').replace('Slide 17 •', 'Slide 25 •').replace('Slide 17</span>', 'Slide 25</span>')
    assert r1_s17_adjusted == curr_s25, "Slide 25 is NOT matching Review 1 Slide 17!"
    print("Slide 25 is 100% VERBATIM identical to Review 1 Slide 17!")

    # 6. Check .slide-title on all 25 slides
    slide_title_pattern = re.compile(r'<section class="slide[^"]*" id="slide-(\d+)"[\s\S]*?<h2 class="slide-title">([\s\S]*?)</h2>')
    titles = dict(slide_title_pattern.findall(content))
    assert len(titles) == 25, f"Expected 25 slide titles, found {len(titles)}: missing {[i for i in range(1, 26) if str(i) not in titles]}"
    print("All 25 slides contain valid .slide-title elements (No null textContent crash)!")

    # 7. Check speaker notes keys 1 to 25
    notes_keys = re.findall(r'(\d+):\s*`', content)
    notes_keys_clean = [int(k) for k in notes_keys if int(k) <= 25]
    assert len(notes_keys_clean) == 25 and sorted(notes_keys_clean) == list(range(1, 26)), f"Speaker notes missing keys! Found {notes_keys_clean}"
    print("Speaker notes dictionary contains complete keys 1 to 25!")

    print(f"ALL CHECKS PASSED 100% FOR {lang.upper()} DECK!")

if __name__ == "__main__":
    verify_deck("reference/adas_review_2_presentation_en.html", "en")
    verify_deck("adas_review_2_presentation_en.html", "en")
    verify_deck("reference/adas_review_2_presentation.html", "vn")
    verify_deck("adas_review_2_presentation.html", "vn")
    print("ALL 25-SLIDE DECKS (EN & VN) VERIFIED 100% SUCCESSFULLY!")
    print("=======================================================")
