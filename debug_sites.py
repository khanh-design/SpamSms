"""Debug Pharmacity: check exactly what appears after clicking user icon."""
import time
from playwright.sync_api import sync_playwright

PHONE = "0986445057"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
    ctx = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        locale="vi-VN", viewport={"width":1280,"height":720},
    )
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
    page = ctx.new_page()
    page.goto("https://www.pharmacity.vn/", wait_until="domcontentloaded", timeout=30000)
    time.sleep(3)
    page.screenshot(path="pmc_dbg1.png")

    # Try clicking user icon
    page.mouse.click(1245, 78)
    time.sleep(3)
    page.screenshot(path="pmc_dbg2.png")

    # Check ALL inputs
    all_inputs = page.locator("input").all()
    print(f"Total inputs: {len(all_inputs)}")
    for i, inp in enumerate(all_inputs[:15]):
        t = inp.get_attribute("type") or "?"
        ph = inp.get_attribute("placeholder") or ""
        name = inp.get_attribute("name") or ""
        vis = inp.is_visible()
        print(f"  [{i}] type={t} name='{name}' placeholder='{ph[:50]}' visible={vis}")

    # Check for dialog/modal
    dialog = page.locator("[role='dialog'], [class*='modal'], [class*='Modal'], [class*='popup'], [class*='Popup']").first
    print(f"\nDialog/modal found: {dialog.count() > 0}")

    # Print page body text around login form
    body = page.locator("body").inner_text()
    for kw in ["điện thoại", "Số điện", "phone", "đăng nhập"]:
        if kw.lower() in body.lower():
            idx = body.lower().index(kw.lower())
            print(f"\nFound '{kw}': {body[max(0,idx-20):idx+100]}")

    browser.close()
    print("\nDone.")
