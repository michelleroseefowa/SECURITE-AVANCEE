"""Genere le schema de la chaine NetDevOps CamTrust (lab/architecture-netdevops.png)."""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(BASE, "architecture-netdevops.png")

W, H = 1500, 860
BG = (248, 250, 252)
INK = (15, 23, 42)
MUTED = (71, 85, 105)
AMBER = (180, 83, 9)
BLUE = (29, 78, 216)
GREEN = (21, 128, 61)
RED = (185, 28, 28)
LINE = (100, 116, 139)

FONT = "C:/Windows/Fonts/arial.ttf"
FONTB = "C:/Windows/Fonts/arialbd.ttf"


def f(size, bold=False):
    try:
        return ImageFont.truetype(FONTB if bold else FONT, size)
    except OSError:
        return ImageFont.load_default()


def boite(d, x, y, w, h, titre, l1, l2, couleur):
    d.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=(255, 255, 255),
                        outline=couleur, width=3)
    d.text((x + w / 2, y + 22), titre, font=f(20, True), fill=couleur, anchor="mm")
    d.text((x + w / 2, y + 52), l1, font=f(15), fill=MUTED, anchor="mm")
    d.text((x + w / 2, y + 74), l2, font=f(15), fill=MUTED, anchor="mm")


def fleche(d, p1, p2, texte="", couleur=LINE):
    d.line((p1, p2), fill=couleur, width=3)
    (x1, y1), (x2, y2) = p1, p2
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    for a in (ang + 2.6, ang - 2.6):
        d.line((x2, y2, x2 + 14 * math.cos(a), y2 + 14 * math.sin(a)), fill=couleur, width=3)
    if texte:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        d.text((mx, my - 14), texte, font=f(14), fill=couleur, anchor="mm")


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    d.text((W / 2, 44), "CamTrust Bank - chaine NetDevOps (chapitre 16, profil F)",
           font=f(30, True), fill=INK, anchor="mm")
    d.text((W / 2, 84), "40 routeurs d'agence : Cisco IOSv (WAN/MPLS) et VyOS (segmentation)",
           font=f(18), fill=MUTED, anchor="mm")

    y1, h = 140, 110
    boite(d, 60, y1, 300, h, "Routeurs CamTrust", "20 Cisco IOSv + 20 VyOS", "MGMT 10.255.0.0/24", BLUE)
    boite(d, 430, y1, 300, h, "Oxidized", "sauvegarde horaire SSH", "show running-config", GREEN)
    boite(d, 800, y1, 300, h, "Ansible", "roles de durcissement", "40 hotes, idempotent", BLUE)
    boite(d, 1170, y1, 300, h, "Depot Git infra-camtrust", "1 commit par changement", "historique et preuve", GREEN)

    y2 = 360
    boite(d, 430, y2, 300, h, "Detection de derive", "verifier-derive.sh", "hors fenetre planifiee", AMBER)
    boite(d, 800, y2, 300, h, "Batfish", "matrice M4, flux interdits", "avant deploiement", AMBER)
    boite(d, 1170, y2, 300, h, "SIEM Wazuh 10.10.99.30", "syslog routeurs", "regles 100400, 100401, 100310...", RED)

    y3 = 580
    boite(d, 430, y3, 300, h, "Test a blanc et idempotence", "--check --diff", "puis deploiement", BLUE)
    boite(d, 800, y3, 300, h, "Controle de conformite", "02-conformite.yml", "rapport par routeur", BLUE)
    boite(d, 1170, y3, 300, h, "Gestion des vulnerabilites", "registre CVE", "veille et delais", GREEN)

    fleche(d, (360, y1 + 55), (430, y1 + 55), "config")
    fleche(d, (730, y1 + 55), (800, y1 + 55), "sauvegarde")
    fleche(d, (1100, y1 + 55), (1170, y1 + 55), "commit")
    fleche(d, (1170, y1 + 100), (600, y2 + 5), "git log", GREEN)
    fleche(d, (950, y1 + 110), (950, y2), "instantane", AMBER)
    fleche(d, (1100, y2 + 55), (1170, y2 + 55), "refus/alerte", RED)
    fleche(d, (800, y2 + 55), (600, y3 + 5), "ligne rouge", AMBER)
    fleche(d, (730, y3 + 55), (800, y3 + 55), "apres")
    fleche(d, (1100, y3 + 55), (1170, y3 + 55), "ecarts")
    fleche(d, (1170, y3 + 5), (960, y1 + 115), "flux accepte = alerte", AMBER)
    fleche(d, (360, y1 + 100), (1170, y2 + 105), "", RED)

    d.text((60, 760), "Bleu = deploiement, vert = preuve/version, orange = controle, rouge = detection.",
           font=f(16), fill=MUTED)
    d.text((60, 792), "Aucun changement ne part sans passer Batfish. Toute modification hors fenetre declenche une alerte Wazuh.",
           font=f(16), fill=MUTED)

    img.save(SORTIE)
    print("ecrit", SORTIE)


if __name__ == "__main__":
    main()
