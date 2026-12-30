# TP15 - Liste des captures d'ecran a faire

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise a jour : 30/12/2026.

Regles : une capture = une verification. Format PNG. Nom : `Cxx-titre.png`.
Enregistrer dans `livrable/captures/`. Recadrer sur la preuve. Masquer les mots de passe
et les jetons. Ajouter une legende sous la capture dans le livrable.

## Phase A - Mise en service du lab (configurations)

| Id | Machine | Action | Ce que la capture doit montrer | Fichier cible |
|---|---|---|---|---|
| C01 | PNETLab | Demarrer les 10 noeuds | Topologie complete, noeuds verts, liens visibles | README / lab |
| C02 | FW-OPNSENSE | Interfaces > Assignments | e0 WAN (Net), e1 LAN, e2 OPT1 `QUAR` | TP15.3 |
| C03 | FW-OPNSENSE | Interfaces > LAN et QUAR | LAN 10.30.10.1/24, QUAR 10.30.250.1/24 | TP15.3 |
| C04 | PC-GUICHET1 | `ipconfig` puis `ping 10.30.10.1` et `ping 1.1.1.1` | IP 10.30.10.50, passerelle et Internet joignables | TP15.3 |
| C05 | PC-QUARANTAINE | `ipconfig` puis `ping 10.30.250.1` | IP 10.30.250.50, passerelle QUAR joignable | TP15.3 |
| C06 | SIEM-WAZUH | `systemctl status wazuh-manager wazuh-indexer wazuh-dashboard` | Les 3 services actifs | TP15.2 |
| C07 | Wazuh | Agents > liste | FILE-SRV, BACKUP-SRV, PC-GUICHET1/2 actifs | TP15.2 |

## Phase B - Confinement et quarantaine (TP15.3)

| Id | Machine | Action | Ce que la capture doit montrer | Fichier cible |
|---|---|---|---|---|
| C08 | FW-OPNSENSE | Firewall > Aliases | H_EDR 10.30.10.30, H_COLLECTE 10.30.10.10, H_VELO 10.30.10.32, NET_QUAR | TP15.3 |
| C09 | FW-OPNSENSE | Firewall > Rules > QUAR (ordre) | Regles dans l'ordre : PASS EDR/collecte, BLOCK any log | TP15.3 |
| C10 | PC-QUARANTAINE | `ping 10.30.10.50` puis `ping 10.30.10.30` | Refus vers le LAN, acces autorise vers THEHIVE | TP15.3 |
| C11 | FW-OPNSENSE | Firewall > Log Files > Live Log | Lignes `block` de 10.30.250.50 vers 10.30.10.50 | TP15.3 |
| C12 | FW-OPNSENSE | Firewall > NAT > Outbound | Mode automatique / regles de sortie | TP15.3 |

## Phase C - Enquete technique (TP15.2)

| Id | Machine | Action | Ce que la capture doit montrer | Fichier cible |
|---|---|---|---|---|
| C13 | Wazuh | Modules > File Integrity Monitoring | Alerte de modification dans `/srv/fichiers` (apres un `echo test >>` dans un fichier) | TP15.2 |
| C14 | Wazuh | Security Events / Threathunting | Alerte d'authentification echouee ou agregee | TP15.2 |
| C15 | THEHIVE | Cas `INC-2026-001` | Description, taches, timeline, indicateurs (IOC) | TP15.2 |
| C16 | ARKIME | Sessions | Recherche sur un champ (par ex. `ip.src == 10.30.10.50`) et liste de sessions | TP15.2 |
| C17 | VELOCIRAPTOR | GUI > Queries | Resultat d'un artefact (par ex. processus ou historique) sur un poste | TP15.2 |
| C18 | PC-GUICHET1 | Evenements Windows / fichier chiffre | Preuve de rancon (extension ou note) si presente | TP15.2 |

## Phase D - Secrets et restauration (TP15.3)

| Id | Machine | Action | Ce que la capture doit montrer | Fichier cible |
|---|---|---|---|---|
| C19 | FILE-SRV | `smbpasswd` / `passwd` apres rotation | Message de mise a jour du mot de passe (masquer le mot de passe) | TP15.3 |
| C20 | BACKUP-SRV | `rsync` puis `sha256sum -c MANIFESTE.sha256` | Copie faite et manifeste `OK` | TP15.3 |
| C21 | BACKUP-SRV | Restauration d'un fichier test | Fichier restaure identique (comparer `sha256sum` avant/apres) | TP15.3 |
| C22 | Wazuh | Alerte FIM apres modification sur FILE-SRV | L'agent remonte la modification (preuve de detection) | TP15.3 |

## Apres les captures

1. Copier les PNG dans `livrable/captures/`.
2. Completer `livrable/LIVRABLE.md` sections TP15.2 et TP15.3 avec la legende de chaque capture.
3. Regenerer les Word : `python "TP 15-SECURITE/tools/md2docx.py"`.
4. Mettre a jour le README (historique et avancement).
