# -*- coding: utf-8 -*-
"""Genere les schemas de topologie et d'architecture du TP12 (PNG)."""
from PIL import Image, ImageDraw, ImageFont
import os

BASE = os.path.dirname(os.path.abspath(__file__))
FONT = "C:/Windows/Fonts/arial.ttf"
FONTB = "C:/Windows/Fonts/arialbd.ttf"

BG = (15, 23, 42)
PANEL = (30, 41, 59)
PANEL2 = (51, 65, 85)
CYAN = (34, 211, 238)
BLUE = (59, 130, 246)
GREEN = (52, 211, 153)
AMBER = (251, 191, 36)
RED = (248, 113, 113)
WHITE = (241, 245, 249)
MUTED = (148, 163, 184)


def f(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def rrect(d, box, r=18, fill=PANEL, outline=None, width=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def center_text(d, box, text, size=22, bold=True, fill=WHITE):
    font = f(size, bold)
    lines = text.split("\n")
    heights = [d.textbbox((0, 0), l, font=font)[3] for l in lines]
    total = sum(heights) + 6 * (len(lines) - 1)
    y = (box[1] + box[3]) / 2 - total / 2
    for l, h in zip(lines, heights):
        w = d.textbbox((0, 0), l, font=font)[2]
        d.text(((box[0] + box[2]) / 2 - w / 2, y), l, font=font, fill=fill)
        y += h + 6


def arrow(d, p1, p2, color=CYAN, width=5, head=14):
    import math
    d.line([p1, p2], fill=color, width=width)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    for s in (-0.5, 0.5):
        d.line([p2, (p2[0] - head * math.cos(ang + s), p2[1] - head * math.sin(ang + s))],
               fill=color, width=width)


def header(d, title, subtitle, w=1600):
    d.rectangle([0, 0, w, 92], fill=(2, 6, 23))
    d.text((40, 16), title, font=f(32, True), fill=WHITE)
    d.text((40, 58), subtitle, font=f(18), fill=MUTED)
    d.rectangle([0, 92, w, 96], fill=CYAN)


def topologie():
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, "TP12 - Topologie physique du lab PNETLab", "Source : /opt/unetlab/labs/TP12.unl (lab TP12) - 1 noeud QEMU + reseau NAT")

    # Poste etudiant
    rrect(d, (40, 170, 330, 400), fill=PANEL, outline=BLUE)
    center_text(d, (55, 190, 315, 235), "Poste etudiant", 24, True, BLUE)
    center_text(d, (55, 240, 315, 350),
                "Navigateur web\n+ terminal SSH\n\nWi-Fi 10.136.229.75", 19, False, WHITE)

    # Hote PNETLab
    rrect(d, (400, 150, 800, 430), fill=PANEL, outline=AMBER)
    center_text(d, (415, 170, 785, 215), "Hote PNETLab", 24, True, AMBER)
    center_text(d, (415, 220, 785, 410),
                "172.23.102.138\nInterface web : http://172.23.102.138\nCompte admin / pnet\n\nHebege le lab TP12 et la VM", 19, False, WHITE)

    # Cloud Net
    rrect(d, (870, 230, 1110, 360), fill=PANEL, outline=CYAN)
    center_text(d, (880, 245, 1100, 345), "Cloud Net\npnet_nat\n(acces Internet)", 19, True, CYAN)

    # Noeud Ubuntu
    rrect(d, (1170, 150, 1560, 780), fill=PANEL, outline=GREEN, width=3)
    center_text(d, (1185, 170, 1545, 215), "Noeud Linux (QEMU)", 24, True, GREEN)
    center_text(d, (1185, 215, 1545, 255), "Ubuntu 24.04 Server", 18, False, MUTED)
    center_text(d, (1185, 265, 1545, 335),
                "IP : 10.0.137.233\nubuntu / ubuntu\n2 CPU - 4 Go RAM - 24 Go disque", 17, False, WHITE)

    # Services dans le noeud
    services = [("Wazuh Manager 4.12.0", "regles + decodeurs", AMBER),
                ("Wazuh Indexer", "stockage des alertes", CYAN),
                ("Wazuh Dashboard", "interface web", GREEN),
                ("Filebeat 7.10.2", "transport des alertes", BLUE)]
    y = 370
    for name, desc, col in services:
        rrect(d, (1200, y, 1530, y + 82), fill=PANEL2, outline=col)
        center_text(d, (1210, y + 8, 1520, y + 42), name, 19, True, col)
        center_text(d, (1210, y + 44, 1520, y + 74), desc, 15, False, WHITE)
        y += 96

    # Liens
    arrow(d, (330, 290), (400, 290), BLUE)
    center_text(d, (325, 245, 410, 280), "HTTPS", 15, True, BLUE)
    arrow(d, (800, 295), (870, 295), CYAN)
    center_text(d, (795, 250, 880, 285), "e0", 15, True, CYAN)
    arrow(d, (1110, 295), (1170, 295), GREEN)
    center_text(d, (1100, 250, 1185, 285), "pnet_nat", 15, True, GREEN)

    # Schema logique Wazuh
    rrect(d, (40, 470, 1110, 840), fill=(17, 28, 48), outline=MUTED)
    center_text(d, (60, 485, 1090, 525), "Chaine logique dans la VM (Wazuh 4.12.0)", 22, True, CYAN)
    steps = [("Journaux", "/var/log/auth.log\n/var/log/syslog\n/var/log/camtrust/*.log", BLUE),
             ("Decodeurs", "local_decoder.xml\ncamtrust-vpn\ncamtrust-cbs\ncamtrust-usermod", AMBER),
             ("Regles", "local_rules.xml\n100101 a 100299\ncatalogue + Sigma", RED),
             ("Alertes", "alerts.json\nFilebeat -> Indexer\n-> Dashboard", GREEN)]
    x = 70
    for i, (t, s, col) in enumerate(steps):
        rrect(d, (x, 550, x + 235, 740), fill=PANEL, outline=col)
        center_text(d, (x + 8, 562, x + 227, 598), t, 21, True, col)
        center_text(d, (x + 10, 605, x + 225, 730), s, 15, False, WHITE)
        if i:
            arrow(d, (x - 35, 645), (x, 645), MUTED, 4, 11)
        x += 270
    center_text(d, (70, 760, 1080, 825),
                "Tests unitaires : wazuh-logtest (corpus benin / attaque, resultats CSV dans configs/tests/resultats/)", 16, False, MUTED)

    d.text((40, 862), "CamTrust Bank - FOWA NJAMI MICHELLE ROSEE - Chapitre 12 : journalisation centralisee et SIEM",
           font=f(15), fill=MUTED)
    im.save(os.path.join(BASE, "topologie-pnetlab.png"))


def architecture():
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, "TP12 - Architecture SIEM CamTrust Bank", "Collecte -> decodage -> correlation -> stockage -> tableau de bord (Wazuh 4.12.0)")

    # Sources
    rrect(d, (40, 150, 330, 720), fill=PANEL, outline=BLUE, width=3)
    center_text(d, (55, 165, 315, 205), "1. Sources de journaux", 21, True, BLUE)
    sources = [
        ("auth.log / syslog", "SSH, sudo, comptes,\nsystemd, auditd"),
        ("/var/log/camtrust/vpn.log", "connexions VPN\nVsain / mirror"),
        ("/var/log/camtrust/cbs.log", "operations bancaires\n(API CBS)"),
    ]
    y = 225
    for t, s in sources:
        rrect(d, (60, y, 310, y + 140), fill=PANEL2)
        center_text(d, (68, y + 10, 302, y + 45), t, 17, True, WHITE)
        center_text(d, (68, y + 48, 302, y + 132), s, 15, False, MUTED)
        y += 160

    # Manager
    rrect(d, (390, 150, 760, 720), fill=PANEL, outline=AMBER, width=3)
    center_text(d, (405, 165, 745, 205), "2. Wazuh Manager", 22, True, AMBER)
    center_text(d, (405, 210, 745, 245), "ossec.conf : localfile", 16, False, MUTED)
    blocks = [
        ("Decodeurs locaux", "camtrust-vpn, camtrust-cbs,\ncamtrust-usermod", 270),
        ("Regles locales", "100101 a 100110 (TP9.2 + VPN)\n100201 a 100203 (Sigma)\n100199 / 100299 (exceptions n0)", 390),
        ("Regles catalogue", "13 cas d'usage C12-01 a C12-10\n+ exclusions @srcip", 530),
        ("wazuh-analysisd", "validation : wazuh-analysisd -t", 640),
    ]
    for t, s, yy in blocks:
        rrect(d, (415, yy, 735, yy + 100), fill=PANEL2)
        center_text(d, (422, yy + 8, 728, yy + 40), t, 18, True, AMBER)
        center_text(d, (422, yy + 42, 728, yy + 96), s, 14, False, WHITE)

    # Filebeat + Indexer + Dashboard
    rrect(d, (820, 150, 1560, 300), fill=PANEL, outline=CYAN, width=3)
    center_text(d, (835, 165, 1545, 200), "3. Transport et stockage", 21, True, CYAN)
    rrect(d, (845, 215, 1165, 285), fill=PANEL2)
    center_text(d, (850, 222, 1160, 280), "Filebeat 7.10.2\nalerts.json -> indexer", 16, False, WHITE)
    arrow(d, (1165, 250), (1205, 250), CYAN, 4, 11)
    rrect(d, (1205, 215, 1535, 285), fill=PANEL2)
    center_text(d, (1210, 222, 1530, 280), "Wazuh Indexer (OpenSearch)\nwazuh-alerts-*", 16, False, WHITE)

    # Dashboard
    rrect(d, (820, 340, 1560, 560), fill=PANEL, outline=GREEN, width=3)
    center_text(d, (835, 352, 1545, 390), "4. Wazuh Dashboard (https://10.0.137.233)", 21, True, GREEN)
    rrect(d, (845, 410, 1165, 540), fill=PANEL2, outline=GREEN)
    center_text(d, (855, 420, 1155, 532), "Tableau de bord 1\nSynthese des alertes\npar regle et gravite", 16, False, WHITE)
    rrect(d, (1205, 410, 1535, 540), fill=PANEL2, outline=GREEN)
    center_text(d, (1215, 420, 1525, 532), "Tableau de bord 2\nCas d'usage et\nfaux positifs", 16, False, WHITE)
    arrow(d, (1370, 285), (1370, 340), GREEN, 4, 11)

    # Analyste
    rrect(d, (820, 610, 1560, 780), fill=PANEL, outline=RED, width=3)
    center_text(d, (835, 625, 1545, 665), "5. Analyste N1", 21, True, RED)
    center_text(d, (845, 675, 1545, 770),
                "Lit les alertes, applique la procedure du catalogue (13 colonnes),\nqualifie les faux positifs et demande une exclusion.", 17, False, WHITE)
    arrow(d, (1190, 560), (1190, 610), RED, 4, 11)

    # Fleches sources -> manager
    arrow(d, (330, 430), (390, 430), BLUE, 5, 13)
    arrow(d, (760, 430), (820, 430), AMBER, 5, 13)

    center_text(d, (40, 800, 1560, 855),
                "Preuves : wazuh-logtest par cas d'usage (configs/preuves) - mesure faux positifs avant/apres (configs/tests/resultats)",
                17, False, MUTED)
    d.text((40, 862), "CamTrust Bank - FOWA NJAMI MICHELLE ROSEE - Chapitre 12 : journalisation centralisee et SIEM",
           font=f(15), fill=MUTED)
    im.save(os.path.join(BASE, "architecture-wazuh.png"))


if __name__ == "__main__":
    topologie()
    architecture()
    print("OK")
