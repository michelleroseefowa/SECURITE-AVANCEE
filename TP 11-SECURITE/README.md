# Chapitre 11 - Sécurité de l'IoT et des systèmes industriels

Dossier de production du chapitre 11 (M8c) : TP8c.1 à TP8c.4 sur l'agence de Douala.
Auteur : FOWA NJAMI MICHELLE ROSEE.

## Objectif

Construire la zone IoT et la zone OT de l'agence : pare-feu qui range les objets dans leurs
VLAN, broker MQTT interne et sécurisé, audit autorisé du VLAN IoT, puis détection passive des
écritures Modbus illégitimes vers l'automate du groupe électrogène.

## Organisation du dossier

```
Chapitre11-IoT-OT/
├── README.md                        <- ce fichier
├── lab/
│   └── GUIDE-MONTAGE.md             <- architecture, adressage, préparation des VM
├── configs/
│   ├── pare-feu/                    <- règles OPNsense 8c.1 et 8c.4
│   ├── mqtt/                        <- camtrust.conf, ACL, flux Node-RED, sondes
│   ├── audit/                       <- ordre de mission, inventaire, remédiation, doc fabricant
│   └── ot/                          <- Zeek, Suricata, zones et conduits, fiche d'alerte, pcap
├── livrable/
│   ├── LIVRABLE.md                  <- preuves des TP8c.1 à TP8c.4 (source)
│   ├── production/                  <- documents de production
│   │   ├── 01-politique-iot.md
│   │   ├── 02-zones-conduits.md
│   │   ├── 03-broker.md
│   │   ├── 04-preuves.md
│   │   └── 05-checklist-achat-camera.md
│   ├── *.html / *.docx              <- exports générés
│   └── captures/                    <- captures C1 à C17 à collecter en séance
└── tools/                           <- conversions md -> html / docx
```

## Sujet

Rendu : **5 pages au plus** (captures comprises), un seul fichier PDF ou Word, nom en en-tête,
une capture légendée par vérification demandée. Quatre TP (4 h 30) puis une mini-évaluation de
30 min :

| TP | Sujet | Durée |
|---|---|---|
| TP8c.1 | Zone IoT de l'agence : VLAN, pare-feu OPNsense, NTP | 1 h |
| TP8c.2 | Broker MQTT interne : TLS, comptes, ACL, Node-RED | 1 h 15 |
| TP8c.3 | Inventaire et audit autorisé du VLAN IoT, remédiation | 1 h |
| TP8c.4 | OT : zones et conduits IEC 62443, sonde Zeek/Suricata | 1 h 15 |

## État d'avancement

| Élément | Statut |
|---|---|
| Règles et alias du pare-feu (8c.1, 8c.4) | Fait |
| Broker MQTT : camtrust.conf, ACL, sondes, flux Node-RED | Fait |
| Ordre de mission, inventaire, rapport de remédiation | Fait (versions à relever) |
| Détection Zeek et règle Suricata | Fait |
| Zones et conduits, fiche d'alerte | Fait |
| Politique IoT (3 pages) | Fait |
| Matrice de flux F20 à F29 | Fait |
| Procédure d'ajout d'une sonde | Fait (10 lignes) |
| Checklist d'achat d'une caméra IP | Modèle prêt, évaluation à remplir |
| Guide de montage du lab | Fait |
| Rendu assemblé (LIVRABLE) | Fait (HTML, DOCX) |
| Captures C1 à C17 | À collecter sur le lab |
| Valeurs « Obtenu » et lignes de journaux | À confirmer en séance |
| Documentation fabricant et capture d'incident | Exploitées (inventaire, remédiation, fiche d'alerte) |
| Tests du broker et rejeu Zeek/Suricata | Faits en conteneurs sur les fichiers fournis (sorties réelles dans le rapport) |

## Ce qui reste à faire

1. Exécuter les quatre TP sur les VM VMware et relever les captures C1 à C17.
2. Compléter les tableaux (colonne « Obtenu » marquée °) et recopier les vraies lignes de journaux.
3. Relever les versions dans l'inventaire et joindre les fichiers 8c3-*.nmap.
4. Remplacer les [date] / [heure] de l'ordre de mission et le faire signer.
5. Vérifier la limite de pages à l'export avant dépôt.

## Conventions

- Une configuration par fichier dans `configs/`, aucune clé privée ni mot de passe dans le dépôt.
- Le rapport cite les fichiers de configuration ; seules les pièces exigées y sont recopiées.
- Les cellules marquées ° sont des résultats attendus, à confirmer par capture.

## Historique

- v0.1 - Arborescence, configurations, rapport assemblé, exports HTML et DOCX.
- v0.2 - Archive du lab dépouillée : documentation fabricant (inventaire, remédiation) et capture
  d'incident (fiche d'alerte, extraits notice.log / fast.log) intégrées ; fichiers de preuve ajoutés.
- v0.3 - Production complétée : politique IoT, zones et conduits avec matrice F20-F29, document
  broker avec procédure d'ajout d'une sonde, index des preuves, checklist d'achat d'une caméra,
  guide de montage du lab.
