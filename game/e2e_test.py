import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "game"))
import numpy as np
import cv2
import pygame
import urllib.request
import uuid

import blackjack_game as g

pygame.init()
pygame.font.init()


def post(state):
    surf = g.render_frame(state)
    frame = np.transpose(pygame.surfarray.array3d(surf), (1, 0, 2))
    ok, buf = cv2.imencode(".jpg", cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
    data = buf.tobytes()
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; '
            f'filename="Capture.jpg"\r\nContent-Type: image/jpeg\r\n\r\n').encode() \
        + data + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(
        "http://127.0.0.1:5000/BlackJackBot", data=body, method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read().decode()


def mk(c1, c2, d):
    return {"phase": "play", "split": False, "cur": 0,
            "hands": [{"cards": [c1, c2], "dealer": [(d, "\u2666"), ("X", "")],
                       "done": False, "doubled": False}],
            "bank": 500, "bet": 10, "msg": "", "enabled": ["Hit", "Stand"]}


print("16 vs K ->", post(mk(("7", "\u2660"), ("9", "\u2665"), "K")))
print("20 vs 6 ->", post(mk(("10", "\u2663"), ("J", "\u2665"), "6")))
print("8+8 vs 10 ->", post(mk(("8", "\u2660"), ("8", "\u2665"), "10")))
