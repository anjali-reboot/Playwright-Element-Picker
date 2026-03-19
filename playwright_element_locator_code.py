#%%
# element_locator_playwright.py

import re
from playwright.sync_api import sync_playwright

URL = "https://www.hydrationforhealth.com/en/hydration-tools/hydration-calculator/"

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        slow_mo=300
    )
    context = browser.new_context(viewport={"width": 1440, "height": 1200})
    page = context.new_page()

    print("\nOpening page...")
    page.goto(URL, wait_until="domcontentloaded")
    page.wait_for_timeout(2000)

    print("\nTrying cookie popup...")
    try:
        page.locator("button:has-text('Tout accepter')").click(timeout=5000)
        print("Clicked French cookie button: Tout accepter")
    except Exception:
        try:
            page.locator("button:has-text('Accept')").click(timeout=5000)
            print("Clicked English cookie button: Accept")
        except Exception:
            print("Cookie button not clicked automatically")

    page.wait_for_timeout(2000)

    print("\n===== PAGE TEXT SNIPPET =====")
    print(page.locator("body").inner_text()[:3000])

    print("\n===== BASIC COUNTS =====")
    print("Sliders by role:", page.get_by_role("slider").count())
    print("Buttons by role:", page.get_by_role("button").count())
    print("Combobox count:", page.get_by_role("combobox").count())

    print("\n===== TRY TO FIND LABELS =====")
    for label in ["Gender", "Age", "Weight", "Height", "Next"]:
        try:
            count = page.get_by_text(label, exact=True).count()
            print(f"{label}: {count}")
        except Exception as e:
            print(f"{label}: error -> {e}")

    print("\n===== GENDER DEBUG =====")
    try:
        gender_label = page.get_by_text("Gender", exact=True)
        print("Gender label count:", gender_label.count())

        gender_el = gender_label.first
        print("Gender label text:", gender_el.inner_text())

        for level in range(1, 6):
            try:
                anc = gender_el.locator(f"xpath=ancestor::div[{level}]")
                print(f"\n--- Gender ancestor div[{level}] TEXT ---")
                print(anc.inner_text()[:1000])
                print(f"--- Gender ancestor div[{level}] HTML ---")
                print(anc.inner_html()[:2000])
            except Exception as e:
                print(f"ancestor div[{level}] failed -> {e}")
    except Exception as e:
        print("Gender debug failed:", e)

    print("\n===== WEIGHT DEBUG =====")
    try:
        weight_label = page.get_by_text("Weight", exact=True)
        print("Weight label count:", weight_label.count())

        weight_el = weight_label.first
        print("Weight label text:", weight_el.inner_text())

        for level in range(1, 6):
            try:
                anc = weight_el.locator(f"xpath=ancestor::div[{level}]")
                print(f"\n--- Weight ancestor div[{level}] TEXT ---")
                print(anc.inner_text()[:1000])
                print(f"--- Weight ancestor div[{level}] HTML ---")
                print(anc.inner_html()[:2000])
            except Exception as e:
                print(f"ancestor div[{level}] failed -> {e}")
    except Exception as e:
        print("Weight debug failed:", e)

    print("\n===== AGE / SLIDER DEBUG =====")
    try:
        slider_count = page.get_by_role("slider").count()
        print("Slider count:", slider_count)

        if slider_count > 0:
            slider = page.get_by_role("slider").first
            print("aria-valuemin:", slider.get_attribute("aria-valuemin"))
            print("aria-valuemax:", slider.get_attribute("aria-valuemax"))
            print("aria-valuenow:", slider.get_attribute("aria-valuenow"))
            print("outerHTML:")
            print(slider.evaluate("(el) => el.outerHTML"))
    except Exception as e:
        print("Slider debug failed:", e)

    print("\n===== MANUAL TESTS =====")

    # Test 1: click gender by coordinates
    try:
        gender_label = page.get_by_text("Gender", exact=True).first
        gender_card = gender_label.locator("xpath=ancestor::div[3]")
        box = gender_card.bounding_box()
        print("Gender card box:", box)

        if box:
            male_x = box["x"] + box["width"] * 0.40
            female_x = box["x"] + box["width"] * 0.60
            y = box["y"] + box["height"] * 0.60

            print(f"Trying MALE click at ({male_x}, {y})")
            page.mouse.click(male_x, y)
            page.wait_for_timeout(1500)

            print(f"Trying FEMALE click at ({female_x}, {y})")
            page.mouse.click(female_x, y)
            page.wait_for_timeout(1500)
    except Exception as e:
        print("Manual gender click test failed:", e)

    # Test 2: slider keyboard movement
    try:
        if page.get_by_role("slider").count() > 0:
            slider = page.get_by_role("slider").first
            slider.click()
            print("Slider current before move:", slider.get_attribute("aria-valuenow"))

            for _ in range(5):
                page.keyboard.press("ArrowRight")
                page.wait_for_timeout(100)

            print("Slider current after +5:", slider.get_attribute("aria-valuenow"))

            for _ in range(3):
                page.keyboard.press("ArrowLeft")
                page.wait_for_timeout(100)

            print("Slider current after -3:", slider.get_attribute("aria-valuenow"))
    except Exception as e:
        print("Manual slider test failed:", e)

    # Test 3: inspect all visible plus/minus text nodes
    try:
        print("\n===== PLUS/MINUS TEXT NODES =====")
        pm = page.locator("xpath=//*[normalize-space(text())='+' or normalize-space(text())='-']")
        count = pm.count()
        print("Plus/minus node count:", count)

        for i in range(min(count, 20)):
            try:
                txt = pm.nth(i).inner_text()
                html = pm.nth(i).evaluate("(el) => el.outerHTML")
                print(f"\nNode {i} text: {txt}")
                print(html[:500])
            except Exception as e:
                print(f"Node {i} failed -> {e}")
    except Exception as e:
        print("Plus/minus debug failed:", e)

    print("\n===== PLAYWRIGHT INSPECTOR =====")
    print("The browser will now pause.")
    print("You can inspect selectors manually in the Playwright Inspector.")
    print("Resume from the Inspector when done.")

    page.pause()

    print("\nBrowser resumed. Keeping page open for 60 seconds...")
    page.wait_for_timeout(60000)

    browser.close()
# %%
