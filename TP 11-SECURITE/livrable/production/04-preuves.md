# Preuves des TP - où trouver quoi

Chaque rubrique « À rendre » du sujet et l'endroit où la preuve est produite. Les captures
(C1 à C17) sont listées dans `../captures/README.md`.

## TP8c.1 - zone IoT

| À rendre | Où | État |
|---|---|---|
| Captures des règles IOT, SRVIOT, LAN | Captures C1 à C3 | À collecter |
| Liste des redirections de port (vide) | Capture C4 | À collecter |
| Tableau de tests complété | `../LIVRABLE.md`, section TP8c.1 | Fait (Obtenu à confirmer) |
| Deux lignes de journal commentées | `../LIVRABLE.md`, section TP8c.1 | À relever |

## TP8c.2 - broker MQTT

| À rendre | Où | État |
|---|---|---|
| `camtrust.conf` et ACL (sans mots de passe) | `production/03-broker.md`, `configs/mqtt/` | Fait |
| Tableau des tests | `../LIVRABLE.md`, section TP8c.2 | Fait (vérifié en conteneur) |
| Export JSON du flux Node-RED | `configs/mqtt/node-red-flow.json` | Fait |
| Trois lignes d'alerte | `../LIVRABLE.md`, section TP8c.2 | À relever sur POSTE-ADMIN |

## TP8c.3 - audit du VLAN IoT

| À rendre | Où | État |
|---|---|---|
| Ordre de mission signé | Capture C10, `configs/audit/ordre-mission.md` | À signer |
| Fichiers `8c3-*.nmap` et inventaire | À collecter, `configs/audit/inventaire.csv` | Partiel |
| Rapport de remédiation | `configs/audit/rapport-remediation.md` | Fait (versions à relever) |
| Preuve du 401 après correction | Capture C13 | À collecter |
| Capture de la règle d'audit supprimée | Capture C14 | À collecter |

## TP8c.4 - OT et détection

| À rendre | Où | État |
|---|---|---|
| Schéma zones et conduits | `production/02-zones-conduits.md`, `configs/ot/zones-conduits.md` | Fait |
| Règles OTSUP, OTCTRL, LAN et tableau de tests | `../LIVRABLE.md`, `configs/pare-feu/8c4-regles-opnsense.md` | Fait |
| Preuve que la sonde voit le trafic (ou repli justifié) | Capture C15 | À collecter |
| `detect-modbus.zeek` et `ot-local.rules` | `configs/ot/` | Fait |
| Extraits `notice.log` et `fast.log` | `../LIVRABLE.md`, `configs/ot/incident-8c4-analyse.md` | Analyse de la capture faite ; sorties des outils à confirmer |
| Fiche d'alerte pour l'exploitant | `configs/ot/fiche-alerte.md` | Fait (complétée par l'incident) |

## Exercice individuel

Checklist d'achat d'une caméra IP : `05-checklist-achat-camera.md`.
