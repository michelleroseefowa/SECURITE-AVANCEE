#!/usr/bin/env python3
"""
CamTrust Bank - TP 12 / TP9.3 : mesure des faux positifs et de la detection.

Usage (sur la VM Wazuh) :
    sudo python3 mesure_fp.py corpus-benin.log resultats/avant-benin.csv
    sudo python3 mesure_fp.py corpus-attaque.log resultats/avant-attaque.csv

Le script envoie chaque evenement du corpus (lignes sans # ni ligne vide) a
/var/ossec/bin/wazuh-logtest, dans un seul processus pour conserver le contexte
des regles de frequence (force brute, correlation VPN).
Sortie : un CSV par evenement, avec la regle declenchee (id, niveau, description).
"""
import csv
import re
import subprocess
import sys

WAZUH_LOGTEST = "/var/ossec/bin/wazuh-logtest"

# Regles du catalogue (livrable/production/01-catalogue-cas-usage.md)
CATALOGUE = {
    "100101": "C12-01",
    "100102": "C12-02",
    "100103": "C12-03",
    "100104": "C12-04",
    "100105": "C12-05",
    "100106": "C12-06",
    "100109": "C12-10",
    "100110": "C12-10",
    "100201": "C12-07 (SIG-01)",
    "100202": "C12-08 (SIG-02)",
    "100203": "C12-09 (SIG-03)",
}


def lire_corpus(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [l.rstrip("\n") for l in f if l.strip() and not l.startswith("#")]


def lancer_logtest(lignes):
    """Envoie toutes les lignes a wazuh-logtest et retourne la sortie brute."""
    entree = "\n".join(lignes) + "\n"
    p = subprocess.run(
        [WAZUH_LOGTEST],
        input=entree,
        text=True,
        capture_output=True,
        timeout=900,
    )
    return p.stdout + p.stderr


def parser(sortie, lignes):
    """Retourne un enregistrement par ligne d'entree."""
    blocs = re.split(r"\*\*Phase 1: Completed pre-decoding\.", sortie)
    resultats = []
    for bloc in blocs:
        if "full event" not in bloc and "Phase 3" not in bloc:
            continue
        m_id = re.search(r"(?m)^\s*id:\s*'(\d+)'", bloc)
        m_lvl = re.search(r"(?m)^\s*level:\s*'(\d+)'", bloc)
        m_des = re.search(r"(?m)^\s*description:\s*'([^']*)'", bloc)
        m_evt = re.search(r"full[ _]event:\s*'([^']*)'", bloc)
        if not m_id:
            continue
        resultats.append(
            {
                "rule_id": m_id.group(1) if m_id else "",
                "niveau": int(m_lvl.group(1)) if m_lvl else 0,
                "description": m_des.group(1) if m_des else "",
                "evenement": m_evt.group(1) if m_evt else "",
            }
        )
    # Un evenement produit un bloc ; les blocs sans id sont des lignes vides ignorees
    resultats = [r for r in resultats if r["rule_id"] != ""]
    return resultats


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    corpus, sortie_csv = sys.argv[1], sys.argv[2]
    lignes = lire_corpus(corpus)
    sortie = lancer_logtest(lignes)
    evts = parser(sortie, lignes)

    with open(sortie_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(
            [
                "n",
                "rule_id",
                "cas_usage",
                "niveau",
                "description",
                "evenement",
            ]
        )
        for i, e in enumerate(evts, 1):
            w.writerow(
                [
                    i,
                    e["rule_id"],
                    CATALOGUE.get(e["rule_id"], ""),
                    e["niveau"],
                    e["description"],
                    e["evenement"],
                ]
            )

    catalogue_touche = sorted(
        {CATALOGUE[e["rule_id"]] for e in evts if e["rule_id"] in CATALOGUE}
    )
    alertes_catalogue = sum(1 for e in evts if e["rule_id"] in CATALOGUE)
    print("corpus           :", corpus)
    print("evenements       :", len(lignes))
    print("blocs analysés   :", len(evts))
    print("alertes catalogue:", alertes_catalogue)
    print("cas d'usage touchés:", ", ".join(catalogue_touche) if catalogue_touche else "aucun")


if __name__ == "__main__":
    main()
