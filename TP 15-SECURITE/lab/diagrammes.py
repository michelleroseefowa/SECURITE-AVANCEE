"""Genere le schema physique du lab TP15 (PNETLab).

Sortie : lab/topologie-tp15.png
Source : lab PNETLab TP15 (session admin), releve via /api/labs/session/topology.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1500, 860
BG = (248, 250, 252)
INK = (15, 23, 42)
MUTED = (71, 85, 105)
AMBER = (180, 83, 9)
BLUE = (29, 78, 216)
GREEN = (21, 128, 61)
RED = (185, 28, 28)
LINE = (100, 116, 139)


def font(size, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    for path in (os.path.join("C:/Windows/Fonts", name), name):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    return ImageFont.load_default()


def center(d, box, text, size=18, bold=False, fill=INK):
    f = font(size, bold)
    x0, y0, x1, y1 = box
    lines = text.split("\n")
    lh = size + 5
    total = lh * len(lines)
    y = (y0 + y1) / 2 - total / 2 + 2
    for ln in lines:
        w = d.textlength(ln, font=f)
        d.text(((x0 + x1) / 2 - w / 2, y), ln, font=f, fill=fill)
        y += lh


def box(d, box, title, sub="", fill=(255, 255, 255), edge=LINE, title_color=INK):
    d.rounded_rectangle(box, radius=10, fill=fill, outline=edge, width=2)
    x0, y0, x1, y1 = box
    if sub:
        center(d, (x0, y0 + 6, x1, y0 + 34), title, 17, True, title_color)
        center(d, (x0, y0 + 30, x1, y1 - 6), sub, 14, False, MUTED)
    else:
        center(d, box, title, 17, True, title_color)


def link(d, p1, p2, color=LINE, width=3):
    d.line([p1, p2], fill=color, width=width)
    for p in (p1, p2):
        d.ellipse((p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5), fill=color)


def main():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    center(d, (0, 18, W, 56), "TP15 - Topologie physique du lab PNETLab (CamTrust Garoua)", 26, True, INK)
    center(d, (0, 56, W, 82),
           "10 noeuds QEMU, 3 reseaux - releve sur le lab TP15 (compte admin, 30/12/2026)", 15, False, MUTED)

    # Internet / WAN
    box(d, (1160, 110, 1440, 190), "Net (pnet_nat)", "WAN / Internet\nCloud NAT de PNETLab", fill=(239, 246, 255), edge=BLUE, title_color=BLUE)

    # Firewall
    fw = (820, 250, 1120, 370)
    box(d, fw, "FW-OPNSENSE", "opnsense-25.1 | 2 vCPU, 2 Go\ne0 WAN (DHCP) | e1 LAN 10.30.10.1\ne2 QUAR 10.30.250.1", fill=(255, 247, 237), edge=AMBER, title_color=AMBER)

    # Networks
    lan = (700, 470, 1020, 545)
    quar = (1180, 470, 1470, 545)
    box(d, lan, "LAN-GAROUA", "bridge | 10.30.10.0/24", fill=(240, 253, 244), edge=GREEN, title_color=GREEN)
    box(d, quar, "QUARANTAINE", "bridge | 10.30.250.0/24", fill=(254, 242, 242), edge=RED, title_color=RED)

    # Links WAN -> FW e0, FW e1 -> LAN, FW e2 -> QUAR
    link(d, (1300, 190), (1060, 250), BLUE)
    link(d, (930, 370), (860, 470), AMBER)
    link(d, (1115, 330), (1300, 470), RED)

    # Servers on LAN
    servers = [
        ("SIEM-WAZUH", "Ubuntu 24.04 | Wazuh 4.12\n10.30.10.10", 40, 330),
        ("FILE-SRV", "Ubuntu 24.04 | Samba + FIM\n10.30.10.20", 260, 330),
        ("THEHIVE", "Ubuntu 24.04 | SOAR / cas\n10.30.10.30", 40, 480),
        ("ARKIME", "Ubuntu 24.04 | PCAP\n10.30.10.31", 260, 480),
        ("VELOCIRAPTOR", "Ubuntu 24.04 | forensique\n10.30.10.32", 40, 630),
        ("BACKUP-SRV", "Ubuntu 24.04 | sauvegarde\n10.30.10.40", 260, 630),
    ]
    for name, sub, x, y in servers:
        b = (x, y, x + 190, y + 105)
        box(d, b, name, sub, fill=(255, 255, 255), edge=GREEN)
        link(d, (x + 190, y + 52), (720, 505), GREEN, 2)

    # Workstations on LAN
    pcs = [
        ("PC-GUICHET1", "win-10-lite\n10.30.10.50", 500, 630),
        ("PC-GUICHET2", "win-10-lite\n10.30.10.51", 700, 630),
        ("PC-QUARANTAINE", "win-10-lite\n10.30.250.50", 1180, 630),
    ]
    for name, sub, x, y in pcs:
        edge = RED if "QUAR" in name else GREEN
        box(d, (x, y, x + 190, y + 100), name, sub, fill=(255, 255, 255), edge=edge)
        if "QUAR" in name:
            link(d, (x + 60, y), (1300, 545), RED, 2)
        else:
            link(d, (x + 95, y), (830, 545), GREEN, 2)

    # Legend
    lx, ly = 40, 120
    d.rounded_rectangle((lx, ly, lx + 360, ly + 170), radius=10, fill=(255, 255, 255), outline=LINE, width=2)
    center(d, (lx, ly + 6, lx + 360, ly + 34), "Legende", 17, True, INK)
    d.rectangle((lx + 18, ly + 48, lx + 40, ly + 64), fill=(255, 247, 237), outline=AMBER, width=2)
    d.text((lx + 50, ly + 46), "Firewall OPNsense", font=font(14), fill=MUTED)
    d.rectangle((lx + 18, ly + 76, lx + 40, ly + 92), fill=(240, 253, 244), outline=GREEN, width=2)
    d.text((lx + 50, ly + 74), "Reseau LAN-GAROUA (10.30.10.0/24)", font=font(14), fill=MUTED)
    d.rectangle((lx + 18, ly + 104, lx + 40, ly + 120), fill=(254, 242, 242), outline=RED, width=2)
    d.text((lx + 50, ly + 102), "Reseau QUARANTAINE (10.30.250.0/24)", font=font(14), fill=MUTED)
    d.rectangle((lx + 18, ly + 132, lx + 40, ly + 148), fill=(239, 246, 255), outline=BLUE, width=2)
    d.text((lx + 50, ly + 130), "Sortie WAN vers Internet", font=font(14), fill=MUTED)

    center(d, (0, H - 32, W, H - 8),
           "Schema genere par lab/diagrammes.py - source : lab PNETLab TP15 (10 noeuds, 3 reseaux). Fichier .unl non publie.",
           13, False, MUTED)

    out = os.path.join(BASE, "topologie-tp15.png")
    im.save(out)
    print("written", out)


if __name__ == "__main__":
    main()
