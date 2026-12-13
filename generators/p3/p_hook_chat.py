"""Hook 4: group-chat liar puzzle. 'Who ate my momos? Only ONE is telling the truth.'"""
from psroot import ROOT
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *
from pause_kit import HQEncoder
from hook_kit import *

OUT = ROOT + "/p3/out5/Hook 4 - who ate my momos.mp4"
WAV = ROOT + "/p3/out5/hook4.wav"
T_H1, T_H2, T_UP = 5.0, 10.0, 15.0
TOTAL = 18.0
BG = (16, 17, 23)
PURPLE = (124, 77, 255)
PEOPLE = {"Rahul": (255, 140, 66), "Aman": (66, 200, 140), "Priya": (255, 92, 150), "Sneha": (90, 170, 255)}
MSGS = [("Rahul", "Aman ate them."), ("Aman", "Sneha ate them."), ("Priya", "I didn't eat them."), ("Sneha", "Aman is lying.")]


def solve():
    names = list(PEOPLE)
    out = []
    for x in names:
        truth = {
            "Rahul": x == "Aman",
            "Aman": x == "Sneha",
            "Priya": x != "Priya",
        }
        truth["Sneha"] = not truth["Aman"]
        if sum(truth.values()) == 1:
            out.append(x)
    assert len(out) == 1, out
    return out[0]


def main():
    os.makedirs(ROOT + "/p3/out5", exist_ok=True)
    culprit = solve()
    base = Image.new("RGBA", (W, H), BG + (255,))
    header(base, (255, 214, 0), "LOGIC TEST  ·  15 SECONDS", "Who ate my", "MOMOS?", txt=INK, chip_bg=INK,
           chip_fg=(255, 214, 0), size=78)
    d = ImageDraw.Draw(base)
    # chat header strip
    cy0 = 490
    d.rectangle((0, cy0, W, cy0 + 100), fill=(28, 30, 40))
    d.ellipse((60, cy0 + 18, 124, cy0 + 82), fill=PURPLE)
    d.text((92, cy0 + 50), "HG", font=font("poppins_b", 26), fill=(255, 255, 255), anchor="mm")
    d.text((146, cy0 + 36), "Hostel Gang", font=font("poppins_b", 36), fill=(255, 255, 255), anchor="lm")
    d.text((146, cy0 + 72), "Rahul, Aman, Priya, Sneha, You", font=font("poppins_m", 24), fill=(150, 150, 170), anchor="lm")
    # my message (right)
    y = cy0 + 140
    fmsg = font("poppins_m", 40)
    txt = "WHO ATE MY MOMOS??"
    tw_ = text_w(d, txt, fmsg)
    angry = emoji_img("😤", 46)
    bw = tw_ + 60 + angry.width + 12
    d.rounded_rectangle((W - 50 - bw, y, W - 50, y + 84), 28, fill=PURPLE)
    d.text((W - 50 - bw + 30, y + 42), txt, font=fmsg, fill=(255, 255, 255), anchor="lm")
    base.alpha_composite(angry, (int(W - 50 - 30 - angry.width), int(y + 42 - angry.height / 2)))
    y += 116
    # replies
    for name, msg in MSGS:
        col = PEOPLE[name]
        d.ellipse((50, y + 20, 120, y + 90), fill=col)
        d.text((85, y + 56), name[0], font=font("poppins_b", 34), fill=INK, anchor="mm")
        tw_ = max(text_w(d, msg, fmsg), text_w(d, name, font("poppins_b", 28)))
        d.rounded_rectangle((140, y, 140 + tw_ + 60, y + 120), 28, fill=(36, 38, 50))
        d.text((170, y + 32), name, font=font("poppins_b", 28), fill=col, anchor="lm")
        d.text((170, y + 80), msg, font=fmsg, fill=(240, 240, 248), anchor="lm")
        y += 140
    # the rule: pinned system message, always visible
    rule_y = y + 6
    pin = emoji_img("📌", 44)
    rule = "Only ONE of them is telling the truth"
    fr = font("poppins_b", 36)
    rw = text_w(d, rule, fr) + pin.width + 70
    d.rounded_rectangle((W / 2 - rw / 2, rule_y, W / 2 + rw / 2, rule_y + 76), 38, fill=(255, 214, 0))
    d.text((W / 2 + pin.width / 2 + 6, rule_y + 39), rule, font=fr, fill=INK, anchor="mm")
    base.alpha_composite(pin, (int(W / 2 - rw / 2 + 26), int(rule_y + 38 - pin.height / 2)))
    typing_y = rule_y + 110

    enc = HQEncoder(OUT)
    for f in range(int(round(TOTAL * FPS))):
        t = f / FPS
        img = base.copy()
        dd = ImageDraw.Draw(img)
        if t < T_UP:
            # "typing…" indicator keeps the chat alive
            dd.text((60, typing_y), "Rahul is typing", font=font("poppins_m", 28), fill=(150, 150, 170), anchor="lm")
            for k in range(3):
                a = 0.35 + 0.65 * max(0, math.sin(t * 6 - k * 0.8))
                c = tuple(int(150 * a + 30) for _ in range(3))
                dd.ellipse((300 + k * 24 - 7, typing_y - 7, 300 + k * 24 + 7, typing_y + 7), fill=c)
        hints(img, t, "Only real detectives get this", "HINT: try each person as the culprit",
              "HINT 2: Aman and Sneha can't both lie", T_H1, T_H2, T_UP)
        if t < T_UP:
            countdown(img, t, T_UP, T_UP, y=1520)
        else:
            end_card(img, t - T_UP, "Who ate the momos?", "comment the name", "got it? detective level")
        enc.write(img)

    mix = Mix(TOTAL, seed=74)
    r = mix.rng
    # message 'pops' in the first beat, then the tense bed
    for k in range(5):
        mix.add(sfx_pop(r, 700 + 80 * k, 0.3), 0.02 + k * 0.07)
    tense_audio(mix, T_UP, T_H1, T_H2, root=44)
    mix.save(WAV)
    enc.finish(WAV)
    return culprit


if __name__ == "__main__":
    print("culprit", main())
