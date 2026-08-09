"""Debug: Screenshot Shopee login page to see captcha type."""
import time
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
    )
    ctx = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
        locale="vi-VN",
        viewport={"width": 1280, "height": 720},
    )
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
    page = ctx.new_page()
    page.goto("https://shopee.vn/buyer/login", wait_until="domcontentloaded", timeout=20000)
    time.sleep(3)

    # Fill phone
    inp = page.locator("input[type='tel'], input[name='loginKey'], input[placeholder*='Email']").first
    inp.click()
    inp.fill("0385992411")
    time.sleep(2)

    page.screenshot(path="debug_shopee_1_after_phone.png", full_page=True)
    print("Screenshot 1 saved: after filling phone")

    # Dump all buttons
    buttons = page.locator("button").all()
    print(f"\nFound {len(buttons)} buttons:")
    for i, btn in enumerate(buttons):
        txt = btn.text_content() or ""
        disabled = btn.is_disabled()
        visible = btn.is_visible()
        print(f"  [{i}] text='{txt[:50]}' disabled={disabled} visible={visible}")

    # Dump captcha-like elements
    print("\nLooking for captcha/slider elements:")
    captcha_sels = [
        "[class*='slider']", "[class*='Slider']",
        "[class*='captcha']", "[class*='Captcha']",
        "[class*='drag']", "[class*='Drag']",
        "[class*='verify']", "[class*='Verify']",
        "iframe",
    ]
    for sel in captcha_sels:
        count = page.locator(sel).count()
        if count > 0:
            for j in range(min(count, 3)):
                el = page.locator(sel).nth(j)
                tag = el.evaluate("e => e.tagName + '.' + e.className.substring(0,80)")
                print(f"  {sel} [{j}] -> {tag}")

    browser.close()
    print("\nDone.")
