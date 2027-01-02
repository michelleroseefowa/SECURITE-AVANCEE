"""Verification des flux CamTrust avec Batfish, avant deploiement.

Usage :
  python audit_flux.py --snapshot snapshots/courant --politique politiques/matrice-flux.json
  python audit_flux.py --dry-run        # valide seulement le fichier de politiques

Code de sortie : 0 = conforme, 1 = flux interdit ouvert ou probleme structurel,
2 = erreur d'utilisation, 3 = pybatfish ou instantane absent (laboratoire non pret).
"""
import argparse
import datetime
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RESULTATS = os.path.join(ICI, "resultats")


def charger_politique(chemin):
    with open(chemin, encoding="utf-8") as f:
        data = json.load(f)
    if "politiques" not in data or not data["politiques"]:
        raise ValueError("le fichier de politiques ne contient aucune regle")
    for p in data["politiques"]:
        for cle in ("id", "libelle", "srcIps", "dstIps", "applications"):
            if cle not in p:
                raise ValueError(f"politique {p.get('id', '?')} : cle manquante {cle}")
        if p.get("note"):
            continue
        if p.get("srcIps") == p.get("dstIps"):
            raise ValueError(f"politique {p['id']} : source et destination identiques")
    return data


def executer_batfish(snapshot, politique, host):
    try:
        from pybatfish.client.session import Session
        from pybatfish.datamodel.flow import HeaderConstraints
    except ImportError:
        print("ERREUR : pybatfish n'est pas installe (pip install pybatfish).")
        sys.exit(3)

    configs = os.path.join(snapshot, "configs")
    if not os.path.isdir(configs) or not os.listdir(configs):
        print(f"ERREUR : instantane introuvable ou vide : {configs}")
        sys.exit(3)

    bf = Session(host=host) if host else Session()
    bf.set_network(politique.get("reseau", "camtrust"))
    bf.init_snapshot(snapshot, name=politique.get("snapshot", "courant"), overwrite=True)

    resultats = {"date": datetime.datetime.now().isoformat(timespec="seconds"),
                 "snapshot": os.path.abspath(snapshot), "politiques": [], "structurels": {}}
    echec = False

    # Controles structurels : erreurs de configuration, references non definies, objets inutiles.
    for nom in politique.get("controles_structurels", []):
        question = {
            "initIssues": bf.q.initIssues,
            "undefinedReferences": bf.q.undefinedReferences,
            "unusedStructures": bf.q.unusedStructures,
        }.get(nom)
        if question is None:
            continue
        reponse = question().answer()
        nb = 0 if reponse is None or reponse.empty else len(reponse)
        resultats["structurels"][nom] = nb
        if nb:
            echec = True
            print(f"[ECHEC] {nom} : {nb} element(s)")
            print(reponse.to_string(index=False))
        else:
            print(f"[OK] {nom} : aucun element")

    # Politiques de flux : un flux ACCEPT entre source et destination est une violation.
    for p in politique["politiques"]:
        if p.get("note"):
            continue
        headers = HeaderConstraints(
            srcIps=p["srcIps"],
            dstIps=p["dstIps"],
            applications=p["applications"],
        )
        reponse = bf.q.reachability(headers=headers, actions="ACCEPT").answer()
        violations = 0 if reponse is None or reponse.empty else len(reponse)
        conforme = violations == 0
        echec = echec or not conforme
        resultats["politiques"].append({
            "id": p["id"], "libelle": p["libelle"], "verdict": p["verdict"],
            "violations": violations, "conforme": conforme,
        })
        etat = "OK" if conforme else "ECHEC"
        print(f"[{etat}] {p['id']} {p['libelle']} : {violations} flux accepte(s)")
        if not conforme:
            print(reponse.to_string(index=False))

    os.makedirs(RESULTATS, exist_ok=True)
    horodatage = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    sortie = os.path.join(RESULTATS, f"audit-{horodatage}.json")
    with open(sortie, "w", encoding="utf-8") as f:
        json.dump(resultats, f, ensure_ascii=False, indent=2)
    print(f"resultat ecrit : {sortie}")
    return 1 if echec else 0


def main():
    parser = argparse.ArgumentParser(description="Audit des flux CamTrust avec Batfish")
    parser.add_argument("--snapshot", default=os.path.join(ICI, "snapshots", "courant"))
    parser.add_argument("--politique", default=os.path.join(ICI, "politiques", "matrice-flux.json"))
    parser.add_argument("--host", default=os.environ.get("BATFISH_HOST", ""),
                        help="coordinateur Batfish distant (ex. 172.23.102.138)")
    parser.add_argument("--dry-run", action="store_true",
                        help="valide le fichier de politiques sans lancer Batfish")
    args = parser.parse_args()

    try:
        politique = charger_politique(args.politique)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"ERREUR politique : {e}")
        return 2

    if args.dry_run:
        actives = [p for p in politique["politiques"] if not p.get("note")]
        print(f"politique valide : {len(actives)} controle(s) de flux actif(s)")
        for p in actives:
            print(f"  {p['id']} : {p['srcIps']} -> {p['dstIps']} [{p['applications']}] {p['verdict']}")
        return 0

    return executer_batfish(args.snapshot, politique, args.host)


if __name__ == "__main__":
    sys.exit(main())
