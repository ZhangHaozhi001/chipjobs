#!/usr/bin/env python3
"""Compose ChipJobs demo video frames (1920x1080) with burned-in captions."""
import os
from PIL import Image, ImageDraw, ImageFont

VA = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
BG = (13, 17, 23)
FG = (240, 244, 248)
ACCENT = (88, 166, 255)
MUTED = (160, 170, 180)

F_TITLE = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 64)
F_SUB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 36)
F_CAP = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 40)
F_CAPB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 40)
F_MONO = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 30)

def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def caption(img, text, bold_prefix=None):
    """Burn a caption bar at the bottom of a frame."""
    d = ImageDraw.Draw(img, 'RGBA')
    lines = wrap(d, text, F_CAP, W - 160)
    bar_h = 56 + 52 * len(lines)
    d.rectangle([0, H - bar_h, W, H], fill=(0, 0, 0, 205))
    y = H - bar_h + 26
    for ln in lines:
        d.text((80, y), ln, font=F_CAP, fill=FG)
        y += 52
    return img

def fit(img, box_w=W, box_h=H):
    img = img.convert('RGB')
    s = max(box_w / img.width, box_h / img.height)
    img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1))
    x = (img.width - box_w) // 2
    y = (img.height - box_h) // 2
    return img.crop((x, y, x + box_w, y + box_h))

def card(lines, path):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    y = 300
    for text, font, color in lines:
        for ln in wrap(d, text, font, W - 240):
            d.text(((W - d.textlength(ln, font=font)) / 2, y), ln, font=font, fill=color)
            y += int(font.size * 1.45)
        y += 18
    img.save(path)
    return path

frames = []

# 1 — title card
frames.append(('f1.png', card([
    ('ChipJobs', F_TITLE, FG),
    ('Circuit-design bounties on TapeOut, settled by on-chain proof', F_SUB, ACCENT),
    ('', F_SUB, FG),
    ('Small circuit designs are outsourced every day - and settled on trust and screenshots.', F_SUB, MUTED),
    ('ChipJobs settles them with on-chain proof.', F_SUB, MUTED),
], os.path.join(VA, 'f1.png'))))

# 2 — site top (hero + live processors + board)
site = Image.open(os.path.join(VA, 'site-live.png'))
top = site.crop((0, 0, 1600, 1180)).resize((1920, 1416))
top = top.crop((0, 0, 1920, 1080))
caption(top, 'The bounty board reads live TapeOut mainnet state from X Layer - every processor, every bounty, straight from the chain.')
top.save(os.path.join(VA, 'f2.png')); frames.append(('f2.png', None))

# 3 — post-a-bounty form
form = site.crop((150, 1080, 800, 1620)).resize((1920, 1594))
form = form.crop((0, 120, 1920, 1200)).resize((1920, 1080))
caption(form, 'A poster locks OKB in the escrow with a spec hash, a processor and a deadline. The money sits in the contract - not in someone\'s inbox.')
form.save(os.path.join(VA, 'f3.png')); frames.append(('f3.png', None))

# 4 — real tape-out success screenshot (owner session, 2026-12-05)
shot = Image.open(os.path.expanduser('~/workspace/user/media_library/image/image-74b17495.png'))
canvas = shot.crop((300, 60, 2130, 1080)).resize((1920, 1070))
fr = Image.new('RGB', (W, H), BG); fr.paste(canvas, (0, 0))
caption(fr, 'The designer builds the circuit on a real TapeOut processor and tapes it out. This 8-bit comparator - 484 NAND gates - became circuit 26.2.419 on processor #419 Lingxi. The circuit NFT is the deliverable.')
fr.save(os.path.join(VA, 'f4.png')); frames.append(('f4.png', None))

# 5 — claim form + how it works
claim = site.crop((800, 1080, 1470, 1620)).resize((1920, 1548))
claim = claim.crop((0, 60, 1920, 1140)).resize((1920, 1080))
caption(claim, 'Back in ChipJobs the designer submits the processor number and circuit ID. The contract checks the factory and the NFT owner - and pays instantly: 95% to the designer, 5% fee.')
claim.save(os.path.join(VA, 'f5.png')); frames.append(('f5.png', None))

# 6 — closing card
frames.append(('f6.png', card([
    ('No valid claim in time? Full automatic refund.', F_TITLE, FG),
    ('ChipJobs: circuit as deliverable, proof as settlement.', F_SUB, ACCENT),
    ('', F_SUB, FG),
    ('Escrow (X Layer): 0x1104969465cfEe9d874aCd997D4a4B3E78986dab', F_MONO, MUTED),
    ('Demo circuit: 26.2.419 - CPU #419 Lingxi - 8-bit comparator, 484 NAND', F_MONO, MUTED),
    ('App: zhanghaozhi001.github.io/chipjobs/tapekit-site', F_MONO, MUTED),
    ('Code: github.com/ZhangHaozhi001/chipjobs', F_MONO, MUTED),
], os.path.join(VA, 'f6.png'))))

print('frames done:', [f for f, _ in frames])
