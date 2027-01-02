# Chapitre 16 - Audit de conformité et automatisation NetDevOps

TP13.1 et TP13.2 - CamTrust Bank : sauvegarder, versionner et détecter les modifications
avec Oxidized et le SIEM ; amener un routeur d'agence neuf (Kribi) à la configuration de
référence en moins de cinq minutes, après vérification Batfish.

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise à jour : 02/01/2027.
Dépôt GitHub : https://github.com/michelleroseefowa/SECURITE-AVANCEE
Dossier : https://github.com/michelleroseefowa/SECURITE-AVANCEE/tree/main/TP%2016-SECURITE
Livrable : [`livrable/LIVRABLE.docx`](livrable/LIVRABLE.docx) (aussi en `.md`).
Méthode de travail : [`../METHODE-TRAVAIL.md`](../METHODE-TRAVAIL.md).

## Comprendre le chapitre (pour l'expliquer)

Le chapitre transforme les règles de sécurité en code : configuration écrite dans Git,
relue, vérifiée avant déploiement, appliquée par Ansible, sauvegardée par Oxidized et
surveillée par Wazuh. L'audit vient prouver la conformité avec des preuves.

| Fiche du cours | Idée clé | Où c'est appliqué |
|---|---|---|
| 2.1 Configuration as code | Modèles + variables dans Git, secrets dans Vault, Ansible idempotent | `infra-camtrust/` |
| 2.2 Sauvegarde, dérive, intégrité | Oxidized collecte et versionne ; alerte SIEM hors fenêtre | `configs/oxidized/`, `configs/surveillance/`, `configs/wazuh/` |
| 2.3 Vérifier avant de déployer | Batfish teste la matrice M4 avant tout déploiement | `infra-camtrust/batfish/`, `infra-camtrust/snapshot*`, `configs/batfish/` |
| 2.4 Vulnérabilités et correctifs | Inventaire versions, avis, KEV, contournement, déploiement progressif | `configs/vulnerabilites/` |
| 2.5 Conduire un audit | Lettre de mission, collecte, analyse, restitution, rapport, suivi ; loi n° 2010/012 | `livrable/production/00-lettre-mission-audit.md`, `02-rapport-audit-final.md` |

Rendu demandé : **5 pages au plus**, captures comprises, une capture par vérification
recadrée et légendée, un seul fichier PDF ou Word avec le nom en en-tête. Chaque binôme
crée son dépôt Git `infra-camtrust` (livré ici dans `infra-camtrust/`).

## TP13.1 - Sauvegarder, versionner, détecter (1 h)

| Étape | Ce qu'on fait | Fichier / preuve |
|---|---|---|
| 1. Compte dédié | Compte `oxidized` en lecture seule sur chaque routeur, autorisé seulement depuis le serveur Oxidized ; IOS : `ios_rbac: true` et `show running-config view full` | `configs/oxidized/etape1-comptes-equipements.md` |
| 2. Oxidized | Source CSV `adresse:modèle`, sortie Git `/home/oxidized/configs.git`, crochet `post_store` qui prévient le SIEM | `configs/oxidized/config`, `router.db` |
| 3. Règle SIEM | Règle Wazuh **100400** sur les messages `oxidized` : niveau 7 (moyenne) par défaut, **100401** niveau 12 (élevée) hors fenêtre déclarée | `configs/wazuh/local_rules-netdevops.xml` |
| 4. Restaurer | Revenir à la version Git précédente, montrer que la collecte suivante revient à l'état d'origine | commandes dans `configs/oxidized/README.md` |

Ce que le TP démontre : un changement manuel non planifié laisse une trace dans Git et
déclenche une alerte dans le SIEM ; la configuration peut être restaurée en quelques minutes.

## TP13.2 - Un routeur d'agence durci en moins de cinq minutes (1 h 30)

| Étape | Ce qu'on fait | Fichier / preuve |
|---|---|---|
| 1. Le dépôt | `inventaire.yml` (`agences_ios`, `agences_vyos`), `group_vars/` (valeurs communes + connexion network_cli), `host_vars/kribi.yml`, coffre Vault ; `git grep -i password` ne montre aucun secret en clair | `infra-camtrust/` |
| 2. Le playbook | `durcissement-ios.yml` applique la grille M3 : bannière, NTP, horodatage ms + fuseau, syslog, SSH v2 seul, services inutiles coupés, filtre `ADMIN-SSH` limité à 10.10.99.0/24, comptes de secours | `infra-camtrust/playbooks/` |
| 3. Batfish avant déploiement | 4 vérifications : 2 flux refusés, 2 flux métier autorisés ; erreur volontaire détectée | `infra-camtrust/batfish/verifications_kribi.py` |
| 4. Le cycle complet | Procédure de changement en 8 étapes dans le README du dépôt | `infra-camtrust/README.md` |

Chronométrage attendu : routeur nu -> routeur conforme en moins de 5 minutes ; seconde
exécution sans changement (`changed=0`).

## État d'avancement (02/01/2027)

| Élément | Où | Statut |
|---|---|---|
| TP13.1 - Configuration Oxidized, `router.db`, compte `oxidized` | `configs/oxidized/` | prêt, à exécuter sur le serveur |
| TP13.1 - Règle Wazuh 100400/100401 | `configs/wazuh/` | prête, à tester avec `wazuh-logtest` et dans le lab |
| TP13.1 - Restauration Git | `configs/oxidized/README.md` | procédure prête, à capturer |
| TP13.2 - Dépôt `infra-camtrust` | `infra-camtrust/` | prêt (inventaire, group_vars, host_vars, playbooks, coffre exemple) |
| TP13.2 - Vérifications Batfish (4 + erreur volontaire) | `infra-camtrust/batfish/`, `infra-camtrust/snapshot*` | script et instantanés (initial, référence, erreur) prêts, à lancer sur Batfish |
| Démonstration guidée (10 min) | `lab/DEMONSTRATION-GUIDEE.md` | script prêt |
| Preuves et captures | `lab/CAPTURES-A-FAIRE.md` | à produire dans le lab |
| Étude de cas Equifax, mini-évaluation, audit final | `livrable/production/` | rédigés (hors TP, gérés à part) |

## Plan de l'agence de Kribi (archive du lab reçue)

L'archive `ACX401.1-M13-lab.zip` est extraite dans `lab/ACX401.1-M13-lab/` :
`plan-agence-kribi.txt`, `R-KRIBI-config-initiale.cfg`, `LISEZMOI.txt`.

- Site Kribi `10.40.0.0/16` : back-office VLAN 10 `10.40.10.0/24`, guichets VLAN 20
  `10.40.20.0/24` (poste test `10.40.20.15`), objets VLAN 40, invités VLAN 50,
  administration VLAN 99 `10.40.99.0/24` ; R-KRIBI `10.40.99.1`.
- Lien Internet/VPN : `203.0.113.40/29`, R-KRIBI `203.0.113.42`, passerelle `203.0.113.41`.
- Siège : administration `10.10.99.0/24` (bastion `10.10.99.10`), NTP `10.10.99.20`,
  SIEM `10.10.99.30`, core banking `10.10.100.15`, DNS `10.10.100.10-11`.
- Matrice M4 : F04 guichets -> core banking 443 autorisé ; F05 DNS 53 autorisé ;
  F07 SSH admin siège -> R-KRIBI autorisé ; F08 syslog 514 ; NTP 123 ; F09 invités ->
  Internet 80/443 ; le reste refusé (guichets/back-office -> R-KRIBI 22/23 refusé,
  guichets -> 10.10.110.10:1521 refusé, invités -> 10.0.0.0/8 refusé).

## Organisation du dossier

```
TP 16-SECURITE/
├── README.md                        <- ce fichier
├── infra-camtrust/                  <- depot Git du binome (TP13.2)
│   ├── README.md                    <- procedure de changement en 8 etapes
│   ├── inventaire.yml
│   ├── group_vars/ (all.yml, agences_ios.yml, agences_vyos.yml, all/vault.yml.exemple)
│   ├── host_vars/ (kribi.yml, kribi-vyos.yml)
│   ├── playbooks/ (durcissement-ios.yml, durcissement-vyos.yml)
│   ├── snapshot/ (configuration de reference obtenue)
│   ├── snapshot-initial/ (routeur nu)
│   ├── snapshot-erreur/ (erreur volontaire)
│   └── batfish/ (verifications_kribi.py, README.md)
├── configs/
│   ├── oxidized/                    <- config TP13.1, router.db, etape 1, README
│   ├── wazuh/                       <- regles 100400/100401 et syslog
│   ├── surveillance/                <- script de derive + fenetres de changement
│   ├── inventaire/routeurs.csv      <- inventaire de la flotte (contexte audit)
│   ├── batfish/                     <- politiques de flux de la flotte (contexte audit)
│   ├── vulnerabilites/              <- politique et registre CVE
│   └── git-hooks/                   <- porte pre-push Batfish
├── lab/
│   ├── TOPOLOGIE-TP16.md
│   ├── CAPTURES-A-FAIRE.md          <- captures demandees par le rendu
│   ├── DEMONSTRATION-GUIDEE.md
│   ├── architecture-netdevops.png
│   └── diagrammes.py
├── livrable/
│   ├── LIVRABLE.md / .docx          <- rapport 5 pages
│   ├── production/                  <- lettre de mission, Equifax, audit, plan, mini-eval
│   └── captures/
└── tools/                           <- generer_routerdb.py, md2docx.py
```

## Pour continuer avec une autre IA

1. Lire ce README, puis `infra-camtrust/README.md` et `configs/oxidized/README.md`.
2. Ouvrir `lab/CAPTURES-A-FAIRE.md` : une capture par vérification attendue par le rendu.
3. Exécuter dans le lab les manipulations de `lab/MANIPULATIONS-LAB.md`.
4. Remplir `infra-camtrust/README.md` (temps mesuré, résultats) et `livrable/LIVRABLE.md`.
5. Regénérer les Word : `python "TP 16-SECURITE/tools/md2docx.py"`.
6. Mettre à jour ce README et l'historique à chaque changement.

## Historique

- v0.1 - Dossier créé à partir des objectifs.
- v0.2 - Alignement sur le support de cours (SIEM 10.10.99.30, règles 100400/100401,
  dépôt infra-camtrust, procédure en 8 étapes, lettre de mission, démo guidée).
- v0.3 - Alignement sur les énoncés TP13.1 et TP13.2 : dépôt `infra-camtrust/` avec
  inventaire, group_vars, host_vars, playbooks, coffre exemple et vérifications Batfish
  Kribi ; Oxidized au format `adresse:modèle` avec compte `oxidized` en lecture seule ;
  captures recentrées sur les vérifications du rendu.
