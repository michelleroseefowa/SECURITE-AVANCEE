"""Verifications Batfish de l'agence de Kribi (TP13.2, etape 3).

Plan : lab/ACX401.1-M13-lab/plan-agence-kribi.txt (10.40.0.0/16).
Quatre verifications tirees de la matrice de flux M4 :
  V1 REFUS   : SSH 10.40.20.15 (guichet) -> 10.40.99.1 (R-KRIBI)   filtre ADMIN-SSH
  V2 REFUS   : SSH 10.40.10.20 (back-office) -> 10.40.99.1          filtre ADMIN-SSH
  V3 AUTORISE: SSH 10.10.99.10 (siege) -> 10.40.99.1                filtre ADMIN-SSH
  V4 AUTORISE: TCP 443 10.40.20.15 (guichet) -> 10.10.100.15 (core banking) filtre GUICHET-IN

Instantanes (dossier du depot infra-camtrust) :
  snapshot/          configuration de reference (obtenue dans le lab)
  snapshot-initial/  routeur nu avant durcissement (analyse "avant")
  snapshot-erreur/   erreur volontaire : ADMIN-SSH autorise le guichet

Usage :
  python batfish/verifications_kribi.py
  python batfish/verifications_kribi.py --snapshot snapshot-erreur
  python batfish/verifications_kribi.py --snapshot snapshot-initial
  python batfish/verifications_kribi.py --dry-run

Codes de sortie : 0 = toutes les verifications OK, 1 = au moins un ecart,
2 = erreur d'utilisation, 3 = pybatfish ou instantane absent.
"""
import argparse
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
NOEUD = "R-KRIBI"

# (id, libelle, filtre, parametres HeaderConstraints, action attendue)
VERIFICATIONS = [
    {
        "id": "V1", "libelle": "Guichet -> R-KRIBI en SSH (refuse)",
        "filtre": "ADMIN-SSH",
        "headers": {"srcIps": "10.40.20.15", "dstIps": "10.40.99.1", "applications": ["ssh"]},
        "attendu": "DENY",
    },
    {
        "id": "V2", "libelle": "Back-office -> R-KRIBI en SSH (refuse)",
        "filtre": "ADMIN-SSH",
        "headers": {"srcIps": "10.40.10.20", "dstIps": "10.40.99.1", "applications": ["ssh"]},
        "attendu": "DENY",
    },
    {
        "id": "V3", "libelle": "Administration siege -> R-KRIBI en SSH (autorise)",
        "filtre": "ADMIN-SSH",
        "headers": {"srcIps": "10.10.99.10", "dstIps": "10.40.99.1", "applications": ["ssh"]},
        "attendu": "PERMIT",
    },
    {
        "id": "V4", "libelle": "Guichet -> core banking en HTTPS 443 (autorise)",
        "filtre": "GUICHET-IN",
        "headers": {"srcIps": "10.40.20.15", "dstIps": "10.10.100.15", "applications": ["https"]},
        "attendu": "PERMIT",
    },
]


def lancer(snapshot, host):
    try:
        from pybatfish.client.session import Session
        from pybatfish.datamodel import HeaderConstraints
    except ImportError:
        print("ERREUR : pybatfish n'est pas installe (pip install pybatfish).")
        return 3

    dossier = snapshot if os.path.isabs(snapshot) else os.path.join(RACINE, snapshot)
    if not os.path.isdir(os.path.join(dossier, "configs")):
        print(f"ERREUR : instantane introuvable : {dossier}/configs")
        return 3

    bf = Session(host=host) if host else Session()
    bf.set_network("camtrust")
    bf.init_snapshot(dossier, name=os.path.basename(dossier.rstrip("/\\")), overwrite=True)

    resultats = []
    echec = False
    for v in VERIFICATIONS:
        headers = HeaderConstraints(**v["headers"])
        frame = bf.q.testFilters(headers=headers, filters=v["filtre"]).answer().frame()
        if frame is None or frame.empty:
            action = "AUCUN"
            lignes = []
        else:
            actions = sorted(set(str(a) for a in frame["Action"]))
            action = actions[0] if len(actions) == 1 else "/".join(actions)
            lignes = list(frame["Line_Content"]) if "Line_Content" in frame.columns else []
        conforme = (action == v["attendu"])
        echec = echec or not conforme
        resultats.append({"id": v["id"], "libelle": v["libelle"], "filtre": v["filtre"],
                          "attendu": v["attendu"], "obtenu": action, "conforme": conforme,
                          "lignes": [str(x) for x in lignes]})
        etat = "OK" if conforme else "ECHEC"
        print(f"[{etat}] {v['id']} {v['libelle']} : attendu {v['attendu']}, obtenu {action}")
        for l in lignes:
            print(f"      {l}")

    sortie = os.path.join(ICI, f"resultat-{os.path.basename(dossier.rstrip('/\\\\'))}.json")
    with open(sortie, "w", encoding="utf-8") as f:
        json.dump(resultats, f, ensure_ascii=False, indent=2)
    print(f"resultat ecrit : {sortie}")
    if echec:
        print("Au moins un flux ne correspond pas a la matrice : NE PAS DEPLOYER.")
        return 1
    print("Les 4 verifications sont conformes a la matrice de flux.")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Verifications Batfish Kribi")
    parser.add_argument("--snapshot", default="snapshot")
    parser.add_argument("--host", default=os.environ.get("BATFISH_HOST", ""))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.dry_run:
        print(f"{len(VERIFICATIONS)} verifications definies pour {NOEUD} :")
        for v in VERIFICATIONS:
            print(f"  {v['id']} [{v['filtre']}] {v['libelle']} -> {v['attendu']}")
        for s in ("snapshot", "snapshot-initial", "snapshot-erreur"):
            p = os.path.join(RACINE, s, "configs", NOEUD + ".cfg")
            print(("  present " if os.path.exists(p) else "  MANQUANT ") + p)
        return 0
    return lancer(args.snapshot, args.host)


if __name__ == "__main__":
    sys.exit(main())
