#!/usr/bin/env python3
"""
ECNSA · ACX401.1 · M9 — TP9.3 : rejeu de la semaine type sur le SIEM (procédure du formateur).

Lit les journaux de /srv/jeux/semaine-type/, les remet dans l'ordre chronologique réel (toutes sources
confondues) et les AJOUTE, ligne à ligne, aux fichiers de /var/log/rejeu/ que Wazuh surveille (section
<localfile> fournie dans localfile-semaine-type.conf). Les lignes sont recopiées telles quelles.

Accélération : par défaut 720, soit 1 heure de journal en 5 secondes et la semaine en 14 minutes.

    sudo python3 rejouer.py --preparer          # crée /var/log/rejeu/ et des fichiers vides (avant de redémarrer Wazuh)
    sudo python3 rejouer.py                     # rejoue toute la semaine
    sudo python3 rejouer.py --depuis 2026-10-17T02:00 --jusqua 2026-10-17T04:00 --accel 60   # un extrait, moins accéléré

Python 3 seul, aucune bibliothèque à installer (présent sur l'OVA Wazuh, Amazon Linux 2023).
"""
import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta

MOIS = {m: i for i, m in enumerate(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], 1)}
RE_SYSLOG = re.compile(r'^([A-Z][a-z]{2}) +(\d{1,2}) (\d\d):(\d\d):(\d\d) ')
RE_RADIUS = re.compile(r'^[A-Z][a-z]{2} ([A-Z][a-z]{2}) +(\d{1,2}) (\d\d):(\d\d):(\d\d) (\d{4}) : ')
# Décalage entre l'heure écrite et l'heure réelle du Cameroun (UTC+1), par fichier.
DECALAGE = {'vyos-gar.log': timedelta(hours=1)}      # routeur resté en UTC (voir etiquettes.csv)
UTC_VERS_DOUALA = timedelta(hours=1)


def heure_reelle(nom, ligne, annee):
    if ligne.startswith('{'):
        st = json.loads(ligne)['win']['system']['systemTime']
        return datetime.strptime(st[:19], '%Y-%m-%dT%H:%M:%S') + UTC_VERS_DOUALA
    m = RE_RADIUS.match(ligne)
    if m:
        return datetime(int(m[6]), MOIS[m[1]], int(m[2]), int(m[3]), int(m[4]), int(m[5]))
    m = RE_SYSLOG.match(ligne)
    if m:
        return datetime(annee, MOIS[m[1]], int(m[2]), int(m[3]), int(m[4]), int(m[5])) + DECALAGE.get(nom, timedelta(0))
    raise ValueError(f'{nom} : horodatage non reconnu : {ligne[:80]}')


def main():
    ap = argparse.ArgumentParser(description='Rejeu de la semaine type (TP9.3)')
    ap.add_argument('--source', default='/srv/jeux/semaine-type')
    ap.add_argument('--dest', default='/var/log/rejeu')
    ap.add_argument('--accel', type=float, default=720.0, help='facteur d\'accélération (720 = 1 h en 5 s)')
    ap.add_argument('--depuis', help='AAAA-MM-JJTHH:MM (heure du Cameroun)')
    ap.add_argument('--jusqua', help='AAAA-MM-JJTHH:MM (heure du Cameroun)')
    ap.add_argument('--annee', type=int, default=2026, help='année des lignes syslog (sans année)')
    ap.add_argument('--preparer', action='store_true', help='crée le dossier de destination et des fichiers vides, puis s\'arrête')
    a = ap.parse_args()

    fichiers = sorted(f for f in os.listdir(a.source) if f.endswith(('.log', '.json')))
    os.makedirs(a.dest, exist_ok=True)
    if a.preparer:
        for f in fichiers:
            open(os.path.join(a.dest, f), 'a').close()
        print(f'{len(fichiers)} fichiers prêts dans {a.dest} : {", ".join(fichiers)}')
        print('Ajoutez la section <localfile> fournie à /var/ossec/etc/ossec.conf, redémarrez Wazuh :')
        print('    sudo systemctl restart wazuh-manager')
        print('puis lancez le rejeu : sudo python3 rejouer.py')
        return

    evts = []
    for f in fichiers:
        with open(os.path.join(a.source, f), encoding='utf-8') as fh:
            for i, l in enumerate(fh):
                l = l.rstrip('\n')
                if l:
                    evts.append((heure_reelle(f, l, a.annee), f, i, l))
    evts.sort()
    if a.depuis:
        evts = [e for e in evts if e[0] >= datetime.fromisoformat(a.depuis)]
    if a.jusqua:
        evts = [e for e in evts if e[0] <= datetime.fromisoformat(a.jusqua)]
    if not evts:
        sys.exit('Aucun événement à rejouer.')

    sorties = {f: open(os.path.join(a.dest, f), 'a', encoding='utf-8') for f in fichiers}
    t_journal0, t_mur0 = evts[0][0], time.monotonic()
    duree = (evts[-1][0] - t_journal0).total_seconds() / a.accel
    print(f'{len(evts)} lignes, du {evts[0][0]:%a %d/%m %H:%M} au {evts[-1][0]:%a %d/%m %H:%M} (heure du Cameroun), '
          f'durée prévue {duree / 60:.1f} min')
    heure_affichee = None
    for t, f, _, l in evts:
        attente = t_mur0 + (t - t_journal0).total_seconds() / a.accel - time.monotonic()
        if attente > 0:
            time.sleep(attente)
        sorties[f].write(l + '\n')
        sorties[f].flush()
        h = t.replace(minute=0, second=0)
        if h != heure_affichee and t.hour % 6 == 0:
            heure_affichee = h
            print(f'  ... journal du {t:%a %d/%m %H:00}', flush=True)
    for s in sorties.values():
        s.close()
    print('Rejeu terminé. Laissez une minute à Wazuh pour indexer les dernières alertes.')


if __name__ == '__main__':
    main()
