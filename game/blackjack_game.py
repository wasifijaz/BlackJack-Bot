import os
import random
import pygame

# ---------------- layout (OCR-critical geometry, see C_loc.py) ----------------
W, H = 1500, 850
FELT = (16, 92, 56)

CA = (350, 40, 800, 560)          # Card3.png region: card area on the felt

# t_c.png is 100 tall x 40 wide -> tH=100, tW=40 in C_loc.py
# tc  box = 44x54 at (sTx-4, sTy)
# bc1 box = 40x68 at (sb1x+20, sb1y-10)
# bc2 box = 40x60 at (sb1x+60, sb1y)   (= bc1 shifted right by exactly tW=40)

GD = (620, 120, 44, 54)           # dealer glyph box (window coords)
G1 = (600, 410, 40, 68)           # player card1 glyph box
G2 = (G1[0] + 40, G1[1] + 10, 40, 60)   # player card2 glyph box (fixed offset!)

CARD_W, CARD_H = 130, 200
DEALER_CARD = (GD[0] - 43, GD[1] - 73, CARD_W, CARD_H)
HOLE_CARD = (DEALER_CARD[0] + CARD_W + 18, DEALER_CARD[1], CARD_W, CARD_H)
PLAQUE = (560, 360, 260, 140)     # single panel holding both player glyphs

BTN_Y, BTN_W, BTN_H = 700, 180, 72
BTNS = {
    "Distribuisci": (350, BTN_Y, BTN_W, BTN_H, (255, 215, 0)),
    "Hit": (555, BTN_Y, BTN_W, BTN_H, (46, 204, 113)),
    "Stand": (760, BTN_Y, BTN_W, BTN_H, (231, 76, 60)),
    "Double": (965, BTN_Y, BTN_W, BTN_H, (52, 152, 219)),
    "Split": (1170, BTN_Y, BTN_W, BTN_H, (230, 126, 34)),
}

ADVICE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "advice.txt")
QUERY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".botquery")

RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
SUITS = ["\u2660", "\u2665", "\u2666", "\u2663"]


def draw_card(surf, font_big, font_suit, rect, rank, suit, face_up=True):
    x, y, w, h = rect
    pygame.draw.rect(surf, (245, 245, 245), (x, y, w, h), border_radius=10)
    pygame.draw.rect(surf, (30, 30, 30), (x, y, w, h), width=3, border_radius=10)
    if not face_up:
        for i in range(-h + 20, w - 20, 22):
            pygame.draw.line(surf, (40, 90, 200), (x + max(0, i), y + max(0, -i)),
                             (x + min(w, i + h), y + min(h, h - i)), 7)
        return
    color = (200, 30, 30) if suit in ("\u2665", "\u2666") else (20, 20, 20)
    ts = font_suit.render(suit, True, color)
    surf.blit(ts, (x + 8, y + 6))
    surf.blit(pygame.transform.rotate(ts, 180), (x + w - 8 - ts.get_width(), y + h - 8 - ts.get_height()))


def draw_glyph(surf, font_rank, box, rank):
    color = (178, 34, 34) if rank in ("J", "Q", "K") else (10, 10, 10)
    ts = font_rank.render(rank, True, color)
    surf.blit(ts, (box[0] + (box[2] - ts.get_width()) // 2,
                   box[1] + (box[3] - ts.get_height()) // 2))


def render_frame(state):
    """Draw the full window for a game state dict; returns Surface."""
    surf = pygame.Surface((W, H))
    surf.fill(FELT)
    pygame.draw.rect(surf, (12, 70, 44), (CA[0] - 14, CA[1] - 14, CA[2] + 28, CA[3] + 28), border_radius=18)
    pygame.draw.rect(surf, (11, 61, 38), (CA[0] - 14, CA[1] - 14, CA[2] + 28, CA[3] + 28), width=4, border_radius=18)

    font_rank = pygame.font.SysFont("arialblack", 46)
    font_suit = pygame.font.SysFont("dejavuans", 26)
    font_btn = pygame.font.SysFont("arialblack", 26)
    font_ui = pygame.font.SysFont("arial", 24, bold=True)

    ph = (state["hands"][state["cur"]] if state.get("split") else state["hands"][0]) \
        if state["hands"] else {"cards": [], "dealer": []}
    if state["phase"] != "idle":
        draw_card(surf, font_rank, font_suit, DEALER_CARD, ph["dealer"][0][0], ph["dealer"][0][1])
        if len(ph["dealer"]) > 1:
            draw_card(surf, font_rank, font_suit, HOLE_CARD, "", "", face_up=False)
        draw_glyph(surf, font_rank, GD, ph["dealer"][0][0])
        cards = ph["cards"]
        pygame.draw.rect(surf, (245, 245, 245), PLAQUE, border_radius=14)
        pygame.draw.rect(surf, (30, 30, 30), PLAQUE, width=3, border_radius=14)
        lbl = pygame.font.SysFont("arialblack", 22).render("PLAYER", True, (120, 120, 120))
        surf.blit(lbl, (PLAQUE[0] + (PLAQUE[2] - lbl.get_width()) // 2, PLAQUE[1] + 8))
        draw_glyph(surf, font_rank, G1, cards[0][0])
        if len(cards) > 1:
            draw_glyph(surf, font_rank, G2, cards[1][0])
        for row, (y0, x0, x1) in enumerate([((515, 582, 856)), ((540, 700, 856))]):
            for i in range((x1 - x0) // 14):
                col = (20, 20, 20) if i % 2 == row % 2 else (255, 200, 40)
                pygame.draw.rect(surf, col, (x0 + i * 14, y0, 14, 16))

    for name, (x, y, w, h, col) in BTNS.items():
        enabled = name in state["enabled"]
        c = col if enabled else tuple(v // 2 for v in col)
        pygame.draw.rect(surf, c, (x, y, w, h), border_radius=12)
        pygame.draw.rect(surf, (25, 25, 25), (x, y, w, h), width=3, border_radius=12)
        ts = font_btn.render(name, True, (15, 15, 15))
        surf.blit(ts, (x + (w - ts.get_width()) // 2, y + (h - ts.get_height()) // 2))

    surf.blit(font_ui.render(f"Bankroll: ${state['bank']}", True, (255, 255, 255)), (30, 20))
    surf.blit(font_ui.render(f"Bet: ${state['bet']}", True, (255, 255, 255)), (30, 52))
    if state.get("msg"):
        surf.blit(font_ui.render(state["msg"], True, (255, 239, 88)), (30, 84))

    try:
        with open(ADVICE_FILE, "r") as f:
            adv = f.read().strip()
        if adv:
            tag = font_btn.render(adv, True, (10, 10, 10))
            box = tag.get_rect(topleft=(1160, 20)).inflate(24, 14)
            pygame.draw.rect(surf, (255, 239, 88), box, border_radius=10)
            surf.blit(tag, (1172, 27))
    except OSError:
        pass
    return surf


def hand_value(cards):
    total, aces = 0, 0
    for r, _ in cards:
        if r == "A":
            aces += 1
            total += 11
        elif r in ("J", "Q", "K", "10"):
            total += 10
        else:
            total += int(r)
    while total > 21 and aces:
        total -= 10
        aces -= 1
    return total


def raw_val(rank):
    return 11 if rank == "A" else 10 if rank in ("J", "Q", "K", "10") else int(rank)


class Game:
    def __init__(self):
        self.bank = 500
        self.bet = 10
        self.shoe = []
        self.reset_round()

    def draw(self):
        if not self.shoe:
            self.shoe = [(r, s) for r in RANKS for s in SUITS] * 4
            random.shuffle(self.shoe)
        return self.shoe.pop()

    def reset_round(self):
        self.phase = "idle"
        self.hands = []
        self.cur = 0
        self.split = False
        self.msg = "Press Distribuisci to deal"
        self.enabled = ["Distribuisci"]
        open(QUERY_FILE, "w").close()
        with open(ADVICE_FILE, "w") as f:
            f.write("")

    def deal(self):
        if self.bank < self.bet:
            self.msg = "Bankroll empty"
            return
        self.hands = [{"cards": [self.draw(), self.draw()], "dealer": [self.draw(), self.draw()],
                       "done": False, "doubled": False}]
        self.split = False
        self.cur = 0
        self.phase = "play"
        self.msg = ""
        self.refresh()

    def refresh(self):
        ph = self.hands[self.cur]
        v = hand_value(ph["cards"])
        en = []
        if self.phase == "play":
            en = ["Hit", "Stand"]
            if len(ph["cards"]) == 2 and self.bank >= self.bet * (2 if self.split else 1):
                en += ["Double"]
                if raw_val(ph["cards"][0][0]) == raw_val(ph["cards"][1][0]) and not self.split:
                    en += ["Split"]
        else:
            en = ["Distribuisci"]
        self.enabled = en

    def mark_query(self):
        if self.phase == "play":
            open(QUERY_FILE, "w").write("1")

    def hit(self):
        ph = self.hands[self.cur]
        ph["cards"].append(self.draw())
        if hand_value(ph["cards"]) >= 21:
            self.stand()
        else:
            self.refresh()

    def double(self):
        ph = self.hands[self.cur]
        self.bank -= self.bet
        ph["doubled"] = True
        ph["cards"].append(self.draw())
        self.stand()

    def split(self):
        ph = self.hands[0]
        c1, c2 = ph["cards"]
        self.bank -= self.bet
        h1 = {"cards": [c1, self.draw()], "dealer": ph["dealer"], "done": False, "doubled": False}
        h2 = {"cards": [c2, self.draw()], "dealer": ph["dealer"], "done": False, "doubled": False}
        self.hands = [h1, h2]
        self.split = True
        self.cur = 0
        self.phase = "play"
        self.refresh()
        if raw_val(h1["cards"][1][0]) == 11:
            self.stand()

    def stand(self):
        self.hands[self.cur]["done"] = True
        nxt = next((i for i, h in enumerate(self.hands) if not h["done"]), None)
        if nxt is not None:
            self.cur = nxt
            self.refresh()
        else:
            self.settle()

    def settle(self):
        d = self.hands[0]["dealer"]
        d.append(self.draw())
        while hand_value(d) < 17:
            d.append(self.draw())
        dv = hand_value(d)
        txt = []
        for i, h in enumerate(self.hands):
            pv = hand_value(h["cards"])
            stake = self.bet * (2 if h["doubled"] else 1)
            label = f"Hand {i+1}: " if self.split else ""
            if pv > 21:
                txt.append(f"{label}Bust (-${stake})")
            elif dv > 21 or pv > dv:
                self.bank += stake * 2
                txt.append(f"{label}Win (+${stake})")
            elif pv == dv:
                self.bank += stake
                txt.append(f"{label}Push")
            else:
                txt.append(f"{label}Lose (-${stake})")
        self.phase = "over"
        self.msg = f"Dealer {dv}.  " + "   ".join(txt)
        self.refresh()


def run():
    pygame.init()
    pygame.display.set_caption("BlackJack")
    screen = pygame.display.set_mode((W, H))
    clock = pygame.time.Clock()
    game = Game()
    running = True
    frame = 0
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for name, (x, y, w, h, _c) in BTNS.items():
                    if x <= e.pos[0] <= x + w and y <= e.pos[1] <= y + h and name in game.enabled:
                        with open(ADVICE_FILE, "w") as f:
                            f.write("")
                        {"Distribuisci": game.deal, "Hit": game.hit, "Stand": game.stand,
                         "Double": game.double, "Split": game.split}[name]()
                        break
        if game.phase == "play" and frame % 45 == 0:
            game.mark_query()
        frame += 1
        screen.blit(render_frame(game.__dict__), (0, 0))
        pygame.display.flip()
        clock.tick(30)
    pygame.quit()


if __name__ == "__main__":
    run()
