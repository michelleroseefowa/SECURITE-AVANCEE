"""Genere configs/oxidized/router.db au format adresse:modele (Oxidized, TP13.1).

Source : configs/inventaire/routeurs.csv
Usage  : python tools/generer_routerdb.py
"""
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "configs", "inventaire", "routeurs.csv")
DST = os.path.join(ROOT, "configs", "oxidized", "router.db")


def main():
    with open(SRC, encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))

    with open(DST, "w", encoding="utf-8", newline="\n") as f:
        for r in lignes:
            modele = "ios" if r["os"] == "cisco_ios" else "vyos"
            f.write(f"{r['mgmt_ip']}:{modele}\n")
    print(f"ecrit {DST} : {len(lignes)} equipements (adresse:modele)")


if __name__ == "__main__":
    main()
