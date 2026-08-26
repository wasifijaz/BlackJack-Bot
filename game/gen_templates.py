"""Generate vision templates from the game renderer so C_loc.py/Bttn_loc.py
match our table by construction. Backs up originals once."""
import os
import shutil
import cv2
import numpy as np
import pygame

import blackjack_game as g

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP = os.path.join(ROOT, "templates_original_backup")

REF_STATE = {
    "phase": "play", "split": False, "cur": 0,
    "hands": [{"cards": [("7", "\u2660"), ("9", "\u2665")],
               "dealer": [("K", "\u2666"), ("X", "")], "done": False, "doubled": False}],
    "bank": 500, "bet": 10, "msg": "", "enabled": ["Hit", "Stand"],
}


def main():
    pygame.init()
    pygame.font.init()
    surf = g.render_frame(REF_STATE)
    frame = pygame.surfarray.array3d(surf)          # (w, h, 3) RGB
    frame = np.transpose(frame, (1, 0, 2))          # (h, w, 3)

    def crop(x, y, w, h):
        return np.ascontiguousarray(frame[y:y + h, x:x + w])

    os.makedirs(BACKUP, exist_ok=True)
    for f in ["Card3.png", "top.png", "bttm.png", "t_c.png"]:
        p = os.path.join(ROOT, f)
        if os.path.exists(p) and not os.path.exists(os.path.join(BACKUP, f)):
            shutil.copy2(p, os.path.join(BACKUP, f))

    cax, cay, caw, cah = g.CA
    cv2.imwrite(os.path.join(ROOT, "Card3.png"), cv2.cvtColor(crop(cax, cay, caw, cah), cv2.COLOR_RGB2BGR))

    sTx = g.GD[0] - cax + 4
    sTy = g.GD[1] - cay
    cv2.imwrite(os.path.join(ROOT, "top.png"), cv2.cvtColor(crop(cax + sTx, cay + sTy, 240, 160), cv2.COLOR_RGB2BGR))

    sb1x = g.G1[0] - cax - 20
    sb1y = g.G1[1] - cay + 10
    cv2.imwrite(os.path.join(ROOT, "bttm.png"), cv2.cvtColor(crop(cax + sb1x, cay + sb1y, 280, 180), cv2.COLOR_RGB2BGR))

    cv2.imwrite(os.path.join(ROOT, "t_c.png"), np.full((100, 40, 3), 200, np.uint8))

    for name, (x, y, w, h, _c) in g.BTNS.items():
        cv2.imwrite(os.path.join(ROOT, "Buttons", f"{name}.png"),
                    cv2.cvtColor(crop(x, y, w, h), cv2.COLOR_RGB2BGR))

    print("templates written:")
    print(f"  Card3 {caw}x{cah}  top@({sTx},{sTy})  bttm@({sb1x},{sb1y})")
    print(f"  glyph boxes: dealer={g.GD} p1={g.G1} p2={g.G2}")
    pygame.quit()


if __name__ == "__main__":
    main()
