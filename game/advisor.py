"""Advisor loop: captures the BlackJack game window, sends the screenshot to
the local Flask vision API, and publishes the bot's recommended move."""
import os
import re
import ctypes
import ctypes.wintypes as wt
import time
import urllib.request
import uuid

from PIL import ImageGrab

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADVICE_FILE = os.path.join(ROOT, "game", "advice.txt")
QUERY_FILE = os.path.join(ROOT, "game", ".botquery")
API = "http://127.0.0.1:5000/BlackJackBot"
WINDOW_TITLE = "BlackJack"


def find_window():
    user32 = ctypes.windll.user32
    hwnd = user32.FindWindowW(None, WINDOW_TITLE)
    if not hwnd:
        return None
    rect = wt.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    return rect.left, rect.top, rect.right, rect.bottom


def query_api(bbox):
    shot = ImageGrab.grab(bbox=bbox, all_screens=True)
    tmp = os.path.join(ROOT, "game", f"cap_{uuid.uuid4().hex[:6]}.jpg")
    shot.convert("RGB").save(tmp, "JPEG", quality=95)
    boundary = uuid.uuid4().hex
    with open(tmp, "rb") as f:
        data = f.read()
    os.remove(tmp)
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image"; filename="Capture.jpg"\r\n'
        f"Content-Type: image/jpeg\r\n\r\n"
    ).encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        API, data=body, method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode(errors="replace")


def parse(resp):
    m = re.search(r"\('(\w+)',\s*([\d.]+),\s*([\d.]+)\)", resp)
    if m:
        return f"BOT: {m.group(1).upper()}", resp
    if "uurah" in resp or "lackJack" in resp:
        return "BOT: BLACKJACK!", resp
    return None, resp


def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
    print("advisor: watching for window titled 'BlackJack' ...")
    while True:
        bbox = find_window()
        if not bbox:
            time.sleep(1)
            continue
        try:
            if os.path.exists(QUERY_FILE) and os.path.getsize(QUERY_FILE) > 0:
                os.remove(QUERY_FILE)
                raw = query_api(bbox)
                advice, full = parse(raw)
                print(f"[{time.strftime('%H:%M:%S')}] api -> {full!r}")
                with open(ADVICE_FILE, "w") as f:
                    f.write(advice or "BOT: ...")
            elif os.path.exists(ADVICE_FILE):
                os.remove(ADVICE_FILE)
        except Exception as e:
            print("advisor error:", e)
            with open(ADVICE_FILE, "w") as f:
                f.write("BOT: ?")
            time.sleep(2)
        time.sleep(1.0)


if __name__ == "__main__":
    main()
