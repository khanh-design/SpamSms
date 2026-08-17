"""
Test MyVinmec detail + check Playwright error in EXE context.
"""
import sys, httpx, warnings, os
warnings.filterwarnings("ignore")
sys.path.insert(0, ".")

PHONE = "0586522907"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# ── MyVinmec detail ───────────────────────────────────────────────
print("[1] MyVinmec detail")
try:
    with httpx.Client(timeout=8, verify=False) as c:
        r = c.post("https://www.vinmec.com/api/v1/auth/otp/send",
            json={"phone": PHONE},
            headers={"content-type": "application/json", "User-Agent": UA,
                     "origin": "https://www.vinmec.com"})
    print(f"  Status: {r.status_code}  Headers: {dict(r.headers)}")
    print(f"  Body: '{r.text[:300]}'")
except Exception as e:
    print(f"  ERROR: {e}")

# ── More candidates ───────────────────────────────────────────────
print("\n[2] More candidates")
more = [
    ("NowFood",   "https://gappapi.delivery.now.vn/api/identity/auth/request_otp",
     {"phone": "84" + PHONE[1:], "platform": "web"}, {"x-foody-client-id": "1", "x-foody-client-type": "1"}),
    ("Winmart",   "https://winmart.vn/api/user/sendOTP",
     {"phoneNumber": PHONE}, {}),
    ("Baemin",    "https://gw.baemin.com/api/v2/consumer/auth/sendOTP",
     {"phoneNumber": "84" + PHONE[1:]}, {"appVersion": "5.0.0", "platform": "web"}),
    ("BHXFood",   "https://apibhx.tgdd.vn/api-gateway/v1/user/otp/send",
     {"phone": PHONE}, {}),
    ("NganLuong", "https://www.nganluong.vn/nl/ajax/resend_otp",
     {"phone": PHONE}, {}),
]
for name, url, body, extra in more:
    hdrs = {"content-type": "application/json", "User-Agent": UA, **extra}
    try:
        with httpx.Client(timeout=5, verify=False) as c:
            r = c.post(url, json=body, headers=hdrs)
        ok = r.status_code < 400
        print(f"  {'✅' if ok else '❌'} {name:10} [{r.status_code}] {r.text[:100]}")
    except Exception as e:
        print(f"  💥 {name:10} ERROR: {str(e)[:60]}")

# ── Playwright env check ──────────────────────────────────────────
print("\n[3] Playwright browser path check")
pw_path = os.path.join(os.environ.get("LOCALAPPDATA", ""), "ms-playwright")
print(f"  LOCALAPPDATA: {os.environ.get('LOCALAPPDATA', 'NOT SET')}")
print(f"  Playwright path: {pw_path}")
print(f"  Exists: {os.path.exists(pw_path)}")
if os.path.exists(pw_path):
    browsers = os.listdir(pw_path)
    print(f"  Browsers installed: {browsers}")
