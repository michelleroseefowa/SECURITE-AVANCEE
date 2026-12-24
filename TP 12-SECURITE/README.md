# Chapitre 12 - Journalisation centralisée et SIEM (Wazuh)

Dossier de production du chapitre 12 : TP9.2 (six cas d'usage), TP9.3 (faux positifs),
TP9.4 (trois règles Sigma) et exercice individuel (règle VPN), réalisés sur PNETLab pour
CamTrust Bank.
Auteur : FOWA NJAMI MICHELLE ROSEE.
Dépôt : https://github.com/michelleroseefowa/SECURITE-AVANCEE/tree/main/TP%2012-SECURITE

> État mis à jour au fur et à mesure de la séance (voir « État d'avancement »).

## Voir le lab et l'architecture

Topologie réelle du lab PNETLab (relevée dans `TP12.unl`) :

![Topologie du lab TP12](lab/topologie-pnetlab.png)

Chaîne SIEM de la banque, des journaux jusqu'à l'analyste N1 :

![Architecture SIEM CamTrust](lab/architecture-wazuh.png)

Détails de montage : [lab/GUIDE-MONTAGE.md](lab/GUIDE-MONTAGE.md).

## Objectif

Centraliser les journaux de la banque dans un SIEM Wazuh, détecter les scénarios d'attaque
du M1 par des règles et décodeurs testés, mesurer et réduire les faux positifs, livrer un
catalogue de cas d'usage exploitable par un analyste N1.

## Organisation du dossier

```
TP 12-SECURITE/
├── README.md                        <- ce fichier
├── lab/
│   ├── GUIDE-MONTAGE.md             <- topologie PNETLab, installation Wazuh, adressage
│   ├── JEUX-M9-NOTES.md             <- contenu du pack formateur M9 et son usage
│   ├── jeux-ACX401.1-M9/            <- pack formateur (journaux TP9.1/9.3/9.4, rejeu)
│   ├── topologie-pnetlab.png        <- schéma de la topologie du lab
│   ├── architecture-wazuh.png       <- schéma de la chaîne SIEM
│   └── diagrammes.py                <- génère les deux schémas
├── configs/
│   ├── wazuh/                       <- décodeurs, règles (avant/après réglage), ossec.conf, filebeat
│   ├── sigma/                       <- trois règles Sigma du TP9.4 (YAML)
│   ├── tests/                       <- corpus bénin + attaque, script de mesure, résultats CSV
│   ├── dashboards/                  <- les deux tableaux de bord (NDJSON importable + captures)
│   └── preuves/                     <- sorties wazuh-logtest par cas d'usage
├── livrable/
│   ├── LIVRABLE.md                  <- rendu assemblé (source)
│   ├── production/                  <- catalogue, preuves, mesure FP, tableaux de bord
│   ├── *.html / *.docx              <- exports générés par tools/
│   └── captures/                    <- captures légendées
└── tools/                           <- conversions md -> html / docx
```

## Sujet (rappel des consignes)

Rendu : catalogue de cas d'usage SIEM de CamTrust Bank, une ligne par cas d'usage (au moins
les six du TP9.2, les trois règles Sigma du TP9.4 et la règle VPN de l'exercice individuel),
colonnes : identifiant, nom, risque couvert, technique ATT&CK, sources, logique, gravité,
délai de prise en charge, procédure, faux positifs connus, résultat du test, propriétaire,
date de revue.
Annexes : décodeurs et règles, les deux tableaux de bord, la mesure des faux positifs.
Une règle livrée sans preuve de test compte comme absente.

## Avancement global

Environ **70 %** du TP 12 (pondéré). Détail :

| Bloc | Poids | Fait |
|---|---|---|
| Lab PNETLab + Wazuh 4.12.0 installé | 10 % | 100 % |
| Décodeurs, règles, tests `wazuh-logtest` | 20 % | 90 % (exception svc-backup à re-tester, sorties brutes à archiver) |
| Mesure des faux positifs (corpus) | 15 % | 90 % |
| Règles Sigma + équivalents Wazuh | 10 % | 80 % (test Windows non fait) |
| Catalogue 13 colonnes + livrable | 20 % | 100 % |
| Deux tableaux de bord | 15 % | 0 % |
| Manager (localfiles), indexer, Filebeat, Dashboard | 10 % | 10 % |

## État d'avancement

| Élément | Statut |
|---|---|
| Nœud Ubuntu 24.04 du lab TP12 (PNETLab) | Fait (10.0.137.233) |
| Disque du nœud étendu (8 -> 24 Go) | Fait |
| Installation Wazuh 4.12.0 (indexer, dashboard, manager, filebeat) | Fait (paquets installés) |
| Décodeurs locaux (VPN, CBS, usermod) | Faits, chargés par `wazuh-analysisd -t` |
| Règles locales 10 cas d'usage + briques VPN | Faites, chargées, 10/10 cas détectés sur le corpus d'attaque |
| Trois règles Sigma (TP9.4) + équivalents Wazuh | Faites (100201, 100202, 100203) |
| Corpus bénin (49 événements) + corpus attaque (25 événements) | Faits |
| Manager Wazuh | Démarré (`active`), règles locales chargées |
| Tests `wazuh-logtest` | Faits (preuves à consolider dans `configs/preuves/`) |
| Mesure des faux positifs avant / après réglage | Avant : 15 alertes sur 49 événements bénins ; après : 2 restantes (exception svc-backup à re-tester) ; CSV dans `configs/tests/resultats/` |
| Configuration manager (localfiles), indexer, dashboard, filebeat | À faire |
| Schémas topologie et architecture (PNG) | Faits (`lab/*.png`) |
| Guide de montage | Fait (`lab/GUIDE-MONTAGE.md`) |
| Pack formateur M9 (`ACX401.1-M9-lab`) | Reçu le 24/12/2026, ajouté dans `lab/jeux-ACX401.1-M9/`, analysé dans `lab/JEUX-M9-NOTES.md` |
| Catalogue 13 colonnes + preuves + mesure FP | Faits (`livrable/production/`, `livrable/LIVRABLE.md`, HTML et DOCX) |
| Mesure des faux positifs sur la semaine type du pack (TP9.3) | À faire (9 sources, 3212 lignes, 16 étiquettes) |
| Deux tableaux de bord | À faire (spécification dans `livrable/production/04-tableaux-de-bord.md`) |
| Catalogue et livrable (MD, HTML, DOCX) | À faire |

## Comment voir le lab

- PNETLab : http://172.23.102.138/ (compte `admin`, mot de passe `pnet`), lab `TP12`.
- Nœud 1 : Ubuntu 24.04, adresse `10.0.137.233`, compte `ubuntu` / `ubuntu`.
- Console du nœud : PNETLab > lab TP12 > clic droit sur le nœud > Console.
- Wazuh est accessible en SSH sur `10.0.137.233` ; l'interface web Wazuh n'est pas encore configurée.

## Historique

- v0.1 - Création de l'arborescence, nœud PNETLab vérifié, Wazuh 4.12.0 en installation,
  décodeurs, règles, Sigma et corpus de test écrits.
- v0.2 - Téléchargement de `wazuh-manager` en cours ; README vivant mis à jour.
- v0.3 - Wazuh 4.12.0 installé (indexer, manager, dashboard, filebeat), manager démarré ;
  décodeurs et règles validés ; 10 cas d'usage détectés par `wazuh-logtest` ; mesure
  avant/après des faux positifs exportée en CSV ; règles réglées (5 exclusions).
- v0.4 - Schémas de topologie et d'architecture ajoutés (`lab/`), guide de montage rédigé.
- v0.5 - Pack formateur M9 (ACX401.1-M9-lab) reçu et décompressé dans `lab/jeux-ACX401.1-M9/` ;
  contenu et écart avec le catalogue TP12 décrits dans `lab/JEUX-M9-NOTES.md`.
- v0.6 - Livrable rédigé : catalogue 13 colonnes (MD + CSV), preuves de test,
  mesure des faux positifs, spécification des tableaux de bord ; `LIVRABLE.md`
  assemblé et converti en HTML et DOCX (`tools/md2html.py`, `tools/md2docx.py`).
