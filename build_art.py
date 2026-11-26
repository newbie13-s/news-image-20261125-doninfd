#!/usr/bin/env python3
"""Renderer for the make.fun competition news-image-20261125.

Task: "Sum up 25 November's world news in one image."
This script draws a single 1024x1024 broadsheet-style front page that sums
up the world news of Wednesday 25 November 2026 in one image: one hero
story (Asia's tech stocks plunge on AI doubts), two secondary stories
(the widening Gulf crisis; Pakistan's first astronaut), three mini
stories (Sudan, Indonesia, the Pacific) and a footer wire of three more.

Every fact below was verified against at least two independent sources
during the research for this entry (headlines and figures used verbatim
in the panels). PIL is used only at build time; the shipped entry
program (main.py) is standard-library only and embeds the PNG.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
INK = (18, 22, 28)
MUTED = (92, 96, 104)
RED = (178, 30, 38)
GREEN = (16, 110, 62)
NAVY = (13, 27, 48)
ORANGE = (196, 84, 10)
TEAL = (8, 92, 104)
WHITE = (250, 250, 247)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


def bold(size):
    return font("DejaVuSans-Bold.ttf", size)


def regular(size):
    return font("DejaVuSans.ttf", size)


def serif_bold(size):
    return font("DejaVuSerif-Bold.ttf", size)


def fit(draw, text, start_size, max_width, make=bold):
    """Shrink a one-line font until the text fits max_width."""
    size = start_size
    while size > 10 and draw.textlength(text, font=make(size)) > max_width:
        size -= 1
    return make(size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap returning a list of lines that fit max_width."""
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def text_block(draw, xy, text, fnt, fill, max_width, leading=1.18):
    """Draw wrapped text; return the y just below the last line."""
    x, y = xy
    lines = wrap(draw, text, fnt, max_width)
    step = int(fnt.size * leading)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def chip(draw, xy, label, value):
    """A stat chip on the hero panel: tiny label above a big red figure."""
    x, y = xy
    draw.rounded_rectangle([x, y, x + 200, y + 84], radius=10, fill=(24, 44, 74))
    draw.text((x + 14, y + 9), label, font=bold(19), fill=(170, 190, 214))
    draw.text((x + 14, y + 33), value, font=bold(34), fill=(255, 120, 120))
    return x + 212


def draw_chart(draw, box):
    """A jagged falling index line for the hero panel."""
    x0, y0, x1, y1 = box
    for i in range(1, 4):
        gy = y0 + (y1 - y0) * i // 4
        draw.line([x0, gy, x1, gy], fill=(52, 74, 104), width=1)
    pts = [
        (0.00, 0.28), (0.10, 0.20), (0.20, 0.32), (0.30, 0.25),
        (0.42, 0.42), (0.54, 0.37), (0.66, 0.56), (0.78, 0.65),
        (0.88, 0.79), (1.00, 0.88),
    ]
    coords = [(x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy) for fx, fy in pts]
    draw.line(coords, fill=(255, 92, 92), width=7, joint="curve")
    for cx, cy in (coords[0], coords[-1]):
        r = 10
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 92, 92))


def panel(draw, x, top, width, bottom, header, headline, body, colour, tag):
    """One secondary-story panel with a coloured header band."""
    draw.rectangle([x, top, x + width, bottom], outline=INK, width=2)
    draw.rectangle([x, top, x + width, top + 46], fill=colour)
    hf = fit(draw, header, 25, width - 30)
    draw.text((x + 16, top + 10), header, font=hf, fill=WHITE)
    y = text_block(draw, (x + 16, top + 60), headline, bold(23), INK, width - 32)
    text_block(draw, (x + 16, y + 6), body, regular(21), MUTED, width - 32)
    tf = fit(draw, tag, 17, width - 32)
    draw.text((x + 16, bottom - 32), tag, font=tf, fill=colour)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    margin = 44
    right = W - margin
    width = right - margin

    # ---------- masthead ----------
    d.text((margin, 28), "THE WORLD IN ONE PICTURE", font=bold(25), fill=RED)
    d.text((right - d.textlength("WEDNESDAY", font=bold(25)), 28),
           "WEDNESDAY", font=bold(25), fill=MUTED)
    d.line([margin, 70, right, 70], fill=INK, width=4)
    date_f = fit(d, "25 NOVEMBER 2026", 84, width, make=serif_bold)
    d.text((margin, 84), "25 NOVEMBER 2026", font=date_f, fill=INK)
    d.text((margin, 180),
           "The day's world news, summed up in one image",
           font=regular(27), fill=MUTED)
    d.line([margin, 224, right, 224], fill=INK, width=2)

    # ---------- hero: Asia tech plunge ----------
    d.rectangle([margin, 240, right, 536], fill=NAVY)
    d.text((margin + 28, 258), "ASIA'S TECH STOCKS", font=bold(42), fill=WHITE)
    d.text((margin + 28, 308), "PLUNGE ON AI DOUBTS", font=bold(42),
           fill=(255, 120, 120))
    draw_chart(d, [margin + 600, 272, right - 36, 418])
    text_block(d, (margin + 28, 376),
               "Chip giants lead a regional rout as investors question "
               "the AI rally", regular(23), (196, 208, 224), 470)
    cx = margin + 28
    for label, value in [("KOSPI", "-6.2%"), ("SAMSUNG", "-9.9%"),
                         ("SK HYNIX", "-11.1%"), ("NIKKEI", "-2.8%")]:
        cx = chip(d, (cx, 440), label, value)

    # ---------- Dow counterpoint strip ----------
    d.rectangle([margin, 548, right, 594], fill=GREEN)
    dow = "NEW YORK:  DOW CLOSES ABOVE 50,000 FOR THE FIRST TIME"
    d.text((margin + 24, 559), dow, font=fit(d, dow, 23, width - 48), fill=WHITE)

    # ---------- two secondary stories ----------
    col_w = (width - 20) // 2
    panel(d, margin, 608, col_w, 846, "GULF CRISIS WIDENS",
          "IRGC says two tankers hit mines in Hormuz and caught fire",
          "Houthis say they attacked Saudi Arabia's Ras Tanura refinery",
          ORANGE, "STRAIT OF HORMUZ - RAS TANURA")
    panel(d, margin + col_w + 20, 608, col_w, 846, "PAKISTAN'S FIRST ASTRONAUT",
          "Shenzhou-24 docks with Tiangong 3.5 hours after launch",
          "Zeeshan Ali is the first foreign astronaut aboard the station",
          TEAL, "TIANGONG STATION - LOW EARTH ORBIT")

    # ---------- three mini stories ----------
    mini_w = (width - 2 * 16) // 3
    minis = [
        ("SUDAN", "RSF drone strikes kill 19 civilians in Damazin; 20 wounded"),
        ("INDONESIA", "Flooded Pongkor gold mine: 3 bodies recovered, "
                      "23 miners still trapped 100 m down"),
        ("PACIFIC", "Australia-Solomon Islands treaty bars any foreign "
                    "military base"),
    ]
    for i, (head, body) in enumerate(minis):
        mx = margin + i * (mini_w + 16)
        d.line([mx, 860, mx + mini_w, 860], fill=INK, width=3)
        d.text((mx, 868), head, font=bold(20), fill=RED)
        text_block(d, (mx, 896), body, regular(19), INK, mini_w)

    # ---------- footer wire ----------
    d.line([margin, 970, right, 970], fill=INK, width=2)
    footer = ("ALSO: Ukraine's drones set two Rosneft refineries ablaze in "
              "Samara  |  Pope Leo voices concern as COP31 ends without a "
              "deal  |  Senegal restored as Africa Cup of Nations champion")
    text_block(d, (margin, 978), footer, regular(18), MUTED, width)

    img.save("art.png")
    print("wrote art.png", img.size)


if __name__ == "__main__":
    main()
