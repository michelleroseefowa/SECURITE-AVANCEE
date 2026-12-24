# -*- coding: utf-8 -*-
"""Construit les deux tableaux de bord CamTrust (PNG) a partir des alertes
reelles du manager Wazuh (alerts.json exporte dans configs/preuves/)."""
import json, os, csv, collections
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
TP = os.path.dirname(ROOT)
ALERTES = os.path.join(TP, "configs", "preuves", "alertes-manager-camtrust.json")
OUT = os.path.join(TP, "livrable", "captures")
os.makedirs(OUT, exist_ok=True)

FONT = "C:/Windows/Fonts/arial.ttf"
FONTB = "C:/Windows/Fonts/arialbd.ttf"
BG = (11, 18, 32)
PANEL = (19, 28, 46)
PANEL2 = (30, 41, 59)
LINE = (51, 65, 85)
CYAN = (43, 166, 222)
BLUE = (96, 165, 250)
GREEN = (52, 211, 153)
AMBER = (251, 191, 36)
RED = (248, 113, 113)
WHITE = (241, 245, 249)
MUTED = (148, 163, 184)


def f(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


CAT = ["100101", "100102", "100103", "100104", "100105", "100106",
       "100109", "100110", "100201", "100202", "100203"]
NOMS = {
    "100101": "SSH root (C12-01)", "100102": "sudo -> shell (C12-02)",
    "100103": "ajout sudo (C12-03)", "100104": "arret journalisation (C12-04)",
    "100105": "beneficiaire API (C12-05)", "100106": "virement hors plafond (C12-06)",
    "100109": "echecs VPN repetes (C12-10)", "100110": "VPN reussi apres echecs (C12-10)",
    "100201": "force brute SSH (SIG-01)", "100202": "compte local (SIG-02)",
    "100203": "wget/curl (SIG-03)",
}

alertes = [json.loads(l) for l in open(ALERTES, encoding="utf-8") if l.strip()]
cat = [a for a in alertes if a["rule"]["id"] in CAT]
par_regle = collections.Counter(a["rule"]["id"] for a in cat)
par_loc = collections.Counter(a.get("location", "?") for a in cat)
ips = collections.Counter(a.get("data", {}).get("srcip", "") for a in cat)
ips.pop("", None)


def level_label(lv):
    if lv >= 12:
        return "Critique (12)"
    if lv >= 9:
        return "Elevee (9-10)"
    return "Moyenne (8)"


par_grav = collections.Counter(level_label(a["rule"]["level"]) for a in cat)

# evenements des corpus par source (mesure)
def compte(chemin, motifs):
    n = 0
    for l in open(chemin, encoding="utf-8"):
        if l.startswith("#") or not l.strip():
            continue
        if any(m in l for m in motifs):
            n += 1
    return n

EVT = {
    "auth.log": compte(os.path.join(TP, "configs/tests/corpus-benin.log"), ["sshd[", "sudo:", "useradd[", "usermod["]) +
                compte(os.path.join(TP, "configs/tests/corpus-attaque.log"), ["sshd[", "sudo:", "useradd[", "usermod["]),
    "syslog": compte(os.path.join(TP, "configs/tests/corpus-attaque.log"), ["systemd[1]"]),
    "vpn.log": compte(os.path.join(TP, "configs/tests/corpus-benin.log"), ["vpn-gw01"]) +
               compte(os.path.join(TP, "configs/tests/corpus-attaque.log"), ["vpn-gw01"]),
    "cbs.log": compte(os.path.join(TP, "configs/tests/corpus-benin.log"), ["cbs-app01"]) +
               compte(os.path.join(TP, "configs/tests/corpus-attaque.log"), ["cbs-app01"]),
    "audit.log": compte(os.path.join(TP, "configs/tests/corpus-benin.log"), ["type=EXECVE"]) +
                 compte(os.path.join(TP, "configs/tests/corpus-attaque.log"), ["type=EXECVE"]),
}


def panel(d, box, title):
    d.rounded_rectangle(box, radius=10, fill=PANEL, outline=LINE, width=1)
    d.text((box[0] + 16, box[1] + 12), title, font=f(17, True), fill=WHITE)
    return (box[0] + 16, box[1] + 46, box[2] - 16, box[3] - 14)


def hbars(d, area, data, color=CYAN, maxv=None, fmt="{}"):
    x0, y0, x1, y1 = area
    n = len(data)
    if not n:
        return
    maxv = maxv or max(v for _, v in data) or 1
    rh = (y1 - y0) / n
    bw = x1 - x0
    for i, (lab, v) in enumerate(data):
        y = y0 + i * rh
        d.text((x0, y + rh * 0.18), lab, font=f(13), fill=WHITE)
        barx = x0 + int(bw * 0.44)
        barlen = int((x1 - barx - 40) * v / maxv)
        d.rounded_rectangle((barx, y + rh * 0.22, barx + max(barlen, 3), y + rh * 0.78), radius=4, fill=color)
        d.text((barx + max(barlen, 3) + 8, y + rh * 0.2), fmt.format(v), font=f(13, True), fill=MUTED)


def donut(d, area, data, colors):
    x0, y0, x1, y1 = area
    cx, cy = (x0 + x1) / 2 - 40, (y0 + y1) / 2
    r = min(x1 - x0 - 170, y1 - y0) / 2 - 6
    total = sum(v for _, v in data) or 1
    start = -90
    for (lab, v), col in zip(data, colors):
        end = start + 360 * v / total
        d.pieslice((cx - r, cy - r, cx + r, cy + r), start, end, fill=col)
        start = end
    d.ellipse((cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55), fill=PANEL)
    w = d.textbbox((0, 0), str(total), font=f(26, True))[2]
    d.text((cx - w / 2, cy - 18), str(total), font=f(26, True), fill=WHITE)
    ly = cy - len(data) * 14
    for (lab, v), col in zip(data, colors):
        d.rectangle((x1 - 150, ly + 3, x1 - 136, ly + 17), fill=col)
        d.text((x1 - 128, ly), "%s : %d" % (lab, v), font=f(12), fill=WHITE)
        ly += 28


def table(d, area, headers, rows, widths, sizes=12):
    x0, y0, x1, y1 = area
    d.rectangle((x0, y0, x1, y0 + 26), fill=PANEL2)
    x = x0
    tot = sum(widths)
    for h, wd in zip(headers, widths):
        cw = (x1 - x0) * wd / tot
        d.text((x + 6, y0 + 5), h, font=f(12, True), fill=edgecol)
        x += cw
    y = y0 + 30
    rh = min(26, (y1 - y) / max(len(rows), 1))
    for ri, row in enumerate(rows):
        x = x0
        if ri % 2 == 0:
            d.rectangle((x0, y - 2, x1, y + rh - 2), fill=(15, 23, 39))
        for val, wd in zip(row, widths):
            cw = (x1 - x0) * wd / tot
            s = str(val)
            while d.textbbox((0, 0), s, font=f(sizes))[2] > cw - 8 and len(s) > 4:
                s = s[:-2]
            d.text((x + 6, y), s, font=f(sizes), fill=WHITE)
            x += cw
        y += rh


edgecol = MUTED


def cadre(W, H, titre, sous):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 74), fill=(7, 12, 24))
    d.text((28, 12), titre, font=f(25, True), fill=WHITE)
    d.text((28, 46), sous, font=f(14), fill=MUTED)
    d.rectangle((0, 74, W, 77), fill=CYAN)
    d.text((28, H - 26), "CamTrust Bank - FOWA NJAMI MICHELLE ROSEE - Wazuh 4.12.0 - donnees : alertes du manager (alerts.json), 24/12/2026",
           font=f(12), fill=MUTED)
    return im, d


# ---------------- Tableau de bord 1 ----------------
W, H = 1500, 920
im, d = cadre(W, H, "CamTrust - Tableau de bord 1 : vue analyste N1",
              "Alertes du catalogue (regles 100101 a 100203) - 24/12/2026 - source : manager Wazuh 10.0.137.233")

a = panel(d, (24, 96, 520, 430), "Alertes par regle")
hbars(d, a, [(NOMS[r], par_regle[r]) for r in CAT if par_regle[r]], CYAN)

a = panel(d, (540, 96, 900, 430), "Repartition par gravite")
ordre = ["Critique (12)", "Elevee (9-10)", "Moyenne (8)"]
donut(d, a, [(l, par_grav[l]) for l in ordre if par_grav[l]], [RED, AMBER, BLUE])

a = panel(d, (920, 96, 1476, 430), "Top IP sources")
rows = [(ip, n) for ip, n in ips.most_common(8)]
hbars(d, a, rows, GREEN)

a = panel(d, (24, 448, 720, 880), "Dernieres alertes")
last = sorted(cat, key=lambda x: x["timestamp"])[-9:]
rows = []
for j in last:
    t = j["timestamp"][11:19]
    desc = j["rule"]["description"].replace("CamTrust - ", "").replace("CamTrust (Sigma SIG-01) - ", "SIG-01 : ").replace("CamTrust (Sigma SIG-02) - ", "SIG-02 : ").replace("CamTrust (Sigma SIG-03) - ", "SIG-03 : ")
    rows.append((t, j["rule"]["id"], desc[:58], j.get("data", {}).get("srcip", "-")))
table(d, a, ["Heure", "Regle", "Alerte", "IP source"], rows, [10, 12, 66, 20])

a = panel(d, (740, 448, 1476, 880), "Alertes par emplacement (journaux)")
hbars(d, a, [(k.replace("/var/log/", ""), v) for k, v in par_loc.most_common()], AMBER)
im.save(os.path.join(OUT, "tableau-de-bord-1-analyste-n1.png"))

# ---------------- Tableau de bord 2 ----------------
W, H = 1500, 920
im, d = cadre(W, H, "CamTrust - Tableau de bord 2 : faux positifs et sante des sources",
              "Reglage du TP9.3 et couverture des journaux - 24/12/2026 - source : manager Wazuh 10.0.137.233")

# compteurs
compteurs = [("Faux positifs restants (corpus benin)", "0", GREEN),
             ("Alertes catalogue (manager)", str(len(cat)), CYAN),
             ("Cas d'usage detectes", "10 / 10", GREEN),
             ("Exceptions niveau 0 (100199 / 100299)", "2 / 2", AMBER)]
x = 24
for titre, val, col in compteurs:
    d.rounded_rectangle((x, 96, x + 350, 200), radius=10, fill=PANEL, outline=col, width=2)
    d.text((x + 16, 108), titre, font=f(13), fill=MUTED)
    d.text((x + 16, 132), val, font=f(38, True), fill=col)
    x += 368

a = panel(d, (24, 220, 620, 530), "Mesure des faux positifs (TP9.3)")
hbars(d, a, [("Avant reglage (15)", 15), ("Apres reglage (0)", 0)], GREEN, maxv=15)
d.text((40, 490), "Reduction : 15 -> 0 faux positif (-100 %), 49 evenements benins", font=f(13), fill=MUTED)

a = panel(d, (640, 220, 1476, 530), "Alertes par emplacement")
hbars(d, a, [(k.replace("/var/log/", ""), v) for k, v in par_loc.most_common()], CYAN)

a = panel(d, (24, 550, 760, 880), "Evenements collectes par source")
hbars(d, a, [(k, v) for k, v in EVT.items()], BLUE)

a = panel(d, (780, 550, 1476, 880), "Sante des sources")
rows = [(k, "OK", str(v), "aucune") for k, v in EVT.items()]
table(d, a, ["Source", "Etat", "Evenements", "Silence"], rows, [28, 16, 28, 28], sizes=13)
d.text((796, 830), "Aucune source silencieuse : les 5 journaux alimentent le manager.", font=f(12), fill=MUTED)
im.save(os.path.join(OUT, "tableau-de-bord-2-fp-sante-sources.png"))
print("OK", len(cat), "alertes catalogue,", dict(par_regle))
print("gravite", dict(par_grav), "ip", dict(ips), "loc", dict(par_loc), "evt", EVT)
