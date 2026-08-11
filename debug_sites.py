"""Test DienmayXanh — same MWG platform as TGDD."""
import time
from playwright.sync_api import sync_playwright

PHONE = "0586522907"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
    ctx = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        locale="vi-VN", viewport={"width":1280,"height":720},
    )
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
    page = ctx.new_page()

    api_calls = []
    def on_resp(resp):
        u = resp.url
        if "dienmayxanh" in u and not any(x in u for x in [".js",".css",".png",".jpg",".woff"]):
            try: body = resp.text()[:400]
            except: body = ""
            api_calls.append({"s": resp.status, "u": u[:150], "b": body})
    page.on("response", on_resp)

    page.goto("https://www.dienmayxanh.com/", wait_until="domcontentloaded", timeout=20000)
    time.sleep(4)

    # Close popup banner (same MWG pattern as TGDD)
    popup_close = page.locator(".popup-banner [class*='close']").first
    if popup_close.count() > 0:
        popup_close.click(force=True)
        time.sleep(1)
        print("Closed popup")

    # Click Đăng nhập header button (same coords as TGDD ~757, 75)
    page.mouse.click(757, 75)
    time.sleep(3)
    print(f"URL after click: {page.url}")
    page.screenshot(path="dmx_login.png")

    # Fill phone
    phone_inp = page.locator("input[type='tel']").first
    print(f"Phone input visible: {phone_inp.count() > 0 and phone_inp.is_visible()}")

    if phone_inp.count() > 0 and phone_inp.is_visible():
        phone_inp.click()
        phone_inp.type(PHONE, delay=50)
        time.sleep(0.5)
        btn = page.locator("button:has-text('TIẾP TỤC'), button:has-text('Tiếp tục')").first
        if btn.count() > 0 and btn.is_visible():
            btn.click()
            print("Clicked Tiếp Tục")
        time.sleep(5)
        page.screenshot(path="dmx_after_submit.png")

    otp_calls = [c for c in api_calls if any(k in c["u"].lower() for k in ["verify","otp","login","getverify","sessions","auth"])]
    print(f"\nOTP/Auth calls ({len(otp_calls)}):")
    for c in otp_calls[:10]:
        print(f"  [{c['s']}] {c['u']}")
        if c['b'] and not c['b'].startswith('<'): print(f"    {c['b'][:200]}")

    browser.close()
    print("\nDone.")
