# Chapitre 12 - Journalisation centralisée et SIEM (Wazuh)

TP 12 - CamTrust Bank : catalogue de cas d'usage SIEM, règles Wazuh 4.12.0, mesure des
faux positifs, règles Sigma et tableaux de bord.

Auteure : FOWA NJAMI MICHELLE ROSEE.
Dépôt : https://github.com/michelleroseefowa/SECURITE-AVANCEE/tree/main/TP%2012-SECURITE
Rapport : [`livrable/LIVRABLE.docx`](livrable/LIVRABLE.docx) (aussi en `.html` et `.md`).

## Voir le lab et l'architecture

Topologie réelle du lab PNETLab (relevée dans `TP12.unl`) :

![Topologie du lab TP12](lab/topologie-pnetlab.png)

Chaîne SIEM de la banque, des journaux jusqu'à l'analyste N1 :

![Architecture SIEM CamTrust](lab/architecture-wazuh.png)

Détails de montage : [lab/GUIDE-MONTAGE.md](lab/GUIDE-MONTAGE.md).

## Ce qui est livré

| Élément | Où le trouver |
|---|---|
| Rapport complet (MD, HTML, DOCX) | `livrable/LIVRABLE.*` |
| Catalogue des cas d'usage, 13 colonnes | `livrable/production/01-catalogue-cas-usage.*` (aussi `.csv`) |
| Preuves de test des règles | `livrable/production/02-preuves-tests.md` et `configs/preuves/` |
| Mesure des faux positifs (TP9.3) | `livrable/production/03-mesure-faux-positifs.md` |
| Deux tableaux de bord | `livrable/production/04-tableaux-de-bord.md`, images dans `livrable/captures/` |
| Décodeurs et règles Wazuh | `configs/wazuh/` |
| Trois règles Sigma (TP9.4) | `configs/sigma/` |
| Corpus, script de mesure, résultats CSV | `configs/tests/` |
| Définition des tableaux de bord | `configs/dashboards/` |
| Pack formateur M9 et notes | `lab/jeux-ACX401.1-M9/`, `lab/JEUX-M9-NOTES.md` |
| Outils de conversion et de génération | `tools/` |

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
│   ├── wazuh/                       <- décodeurs, règles (avant/après réglage), ossec.conf
│   ├── sigma/                       <- trois règles Sigma du TP9.4 (YAML)
│   ├── tests/                       <- corpus bénin + attaque, script de mesure, résultats CSV
│   ├── dashboards/                  <- définition des deux tableaux de bord (JSON)
│   └── preuves/                     <- sorties wazuh-logtest par cas + alertes du manager
├── livrable/
│   ├── LIVRABLE.md / .html / .docx  <- rapport assemblé
│   ├── production/                  <- catalogue, preuves, mesure FP, tableaux de bord
│   └── captures/                    <- images des deux tableaux de bord
└── tools/                           <- conversions md -> html / docx, tableaux de bord
```

## Résultats clés

| Indicateur | Valeur |
|---|---|
| Cas d'usage au catalogue | 10 (C12-01 à C12-10), 13 colonnes |
| Règles Wazuh livrées | 100101 à 100110, 100199, 100201 à 100203, 100299 |
| Détection sur le corpus d'attaque | 11 alertes / 25 événements, 10 cas d'usage sur 10 |
| Faux positifs, corpus bénin, avant réglage | 15 sur 49 événements |
| Faux positifs, corpus bénin, après réglage | 0 sur 49 événements (-100 %) |
| Règles Sigma | 3 (SIG-01, SIG-02, SIG-03) avec équivalents Wazuh testés |
| Alertes réelles du manager | 38 alertes CamTrust, dont 13 du catalogue |
| Tableaux de bord | 2 (`livrable/captures/`) |

## Comment voir le lab

- PNETLab : http://172.23.102.138/ (compte `admin`, mot de passe `pnet`), lab `TP12`.
- Nœud 1 : Ubuntu 24.04, adresse `10.0.137.233`, compte `ubuntu` / `ubuntu`.
- Wazuh manager actif ; journaux collectés : `/var/log/auth.log`, `/var/log/syslog`,
  `/var/log/camtrust/{vpn,cbs}.log`, `/var/log/audit/audit.log`.
- L'interface web Wazuh n'est pas démarrée (mémoire de la VM).

## Historique

- v0.1 - Création de l'arborescence, nœud PNETLab vérifié, Wazuh 4.12.0 en installation,
  décodeurs, règles, Sigma et corpus de test écrits.
- v0.2 - Téléchargement de `wazuh-manager` en cours.
- v0.3 - Wazuh 4.12.0 installé, manager démarré, décodeurs et règles validés, 10 cas
  d'usage détectés par `wazuh-logtest`, mesure avant/après exportée en CSV.
- v0.4 - Schémas de topologie et d'architecture, guide de montage.
- v0.5 - Pack formateur M9 décompressé dans `lab/jeux-ACX401.1-M9/`, notes dans
  `lab/JEUX-M9-NOTES.md`.
- v0.6 - Catalogue 13 colonnes, preuves, mesure, rapport assemblé (MD, HTML, DOCX).
- v1.0 - Collecte réelle configurée et relancée sur la VM (5 localfiles), exception
  svc-backup re-testée (0 faux positif après réglage), preuves brutes archivées, deux
  tableaux de bord produits à partir des alertes du manager, rapport complet et humanisé.
