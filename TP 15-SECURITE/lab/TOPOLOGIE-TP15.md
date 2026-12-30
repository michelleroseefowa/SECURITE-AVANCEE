# Lab TP15 - Topologie physique (PNETLab)

Auteure : FOWA NJAMI MICHELLE ROSEE. Derniere mise a jour : 30/12/2026.

## Ou est le lab

| Element | Valeur |
|---|---|
| Serveur PNETLab | `http://172.23.102.138` (interface web), compte `admin` / `pnet` |
| Lab | `TP15` (fichier `TP15.unl`, cree le 30/12/2026 par copie de `TP12.unl`) |
| Acces | `http://172.23.102.138/store/public/admin/main/view` > cliquer `TP15.unl`, ou `/legacy/topology` quand le lab est ouvert |
| Confidentialite | Lab prive : seul le compte `admin` (proprietaire) peut l'ouvrir et l'editer. Le fichier `.unl` n'est pas dans Git (voir `.gitignore`). |

## Schema physique

![Topologie physique du lab TP15](topologie-tp15.png)

Le schema est regenere par `python lab/diagrammes.py` a partir du releve du lab.

## Noeuds (releve du 30/12/2026)

| Id | Nom | Modele / image | vCPU | RAM | Interfaces | Reseau |
|---|---|---|---|---|---|---|
| 1 | SIEM-WAZUH | linux-ubuntu-24-04-server | 2 | 4 Go | e0 | LAN-GAROUA |
| 2 | FW-OPNSENSE | opnsense-25.1 | 2 | 2 Go | e0 WAN, e1 LAN, e2 QUAR | Net, LAN-GAROUA, QUARANTAINE |
| 3 | THEHIVE | linux-ubuntu-24-04-server | 2 | 4 Go | e0 | LAN-GAROUA |
| 4 | ARKIME | linux-ubuntu-24-04-server | 1 | 2 Go | e0 | LAN-GAROUA |
| 5 | VELOCIRAPTOR | linux-ubuntu-24-04-server | 1 | 2 Go | e0 | LAN-GAROUA |
| 6 | FILE-SRV | linux-ubuntu-24-04-server | 1 | 2 Go | e0 | LAN-GAROUA |
| 7 | BACKUP-SRV | linux-ubuntu-24-04-server | 1 | 2 Go | e0 | LAN-GAROUA |
| 8 | PC-GUICHET1 | win-10-lite | 1 | 2 Go | e0 | LAN-GAROUA |
| 9 | PC-GUICHET2 | win-10-lite | 1 | 2 Go | e0 | LAN-GAROUA |
| 10 | PC-QUARANTAINE | win-10-lite | 1 | 2 Go | e0 | QUARANTAINE |

## Reseaux

| Id | Nom | Type | Usage |
|---|---|---|---|
| 1 | Net | pnet_nat | Sortie WAN / Internet (e0 de FW-OPNSENSE) |
| 2 | LAN-GAROUA | bridge | 10.30.10.0/24, passerelle 10.30.10.1 (e1 du FW) |
| 3 | QUARANTAINE | bridge | 10.30.250.0/24, passerelle 10.30.250.1 (e2 du FW) |

## Plan d'adressage

| Machine | Adresse | Passerelle | Role |
|---|---|---|---|
| FW-OPNSENSE e0 | DHCP (Net) | - | WAN |
| FW-OPNSENSE e1 | 10.30.10.1/24 | - | Passerelle LAN |
| FW-OPNSENSE e2 | 10.30.250.1/24 | - | Passerelle QUARANTAINE |
| SIEM-WAZUH | 10.30.10.10/24 | 10.30.10.1 | SIEM Wazuh (deja installe au TP12) |
| FILE-SRV | 10.30.10.20/24 | 10.30.10.1 | Serveur de fichiers + agent FIM |
| THEHIVE | 10.30.10.30/24 | 10.30.10.1 | SOAR / gestion de cas |
| ARKIME | 10.30.10.31/24 | 10.30.10.1 | Analyse PCAP |
| VELOCIRAPTOR | 10.30.10.32/24 | 10.30.10.1 | Forensique endpoint |
| BACKUP-SRV | 10.30.10.40/24 | 10.30.10.1 | Sauvegarde hors ligne |
| PC-GUICHET1 | 10.30.10.50/24 | 10.30.10.1 | Poste guichet |
| PC-GUICHET2 | 10.30.10.51/24 | 10.30.10.1 | Poste guichet |
| PC-QUARANTAINE | 10.30.250.50/24 | 10.30.250.1 | Poste de test quarantaine |

## Comment ouvrir le lab et acceder aux machines

1. Ouvrir `http://172.23.102.138`, se connecter avec `admin` / `pnet`.
2. Dans Workspace, cliquer `TP15.unl` (ou `/legacy/topology` si le lab est deja ouvert).
3. Demarrer un noeud : bouton `START` en bas a droite, ou clic droit sur le noeud > Start.
4. Console : double-clic sur le noeud (console VNC), ou `HTML Console` dans le menu de gauche.
5. Comptes par defaut des images : Ubuntu `ubuntu` / `ubuntu` ; OPNsense `root` / `opnsense` ; Windows `Admin` (mot de passe a verifier a la console).
6. Depuis le poste etudiant, SSH possible vers les Ubuntu une fois le lab demarre (meme reseau que le lab).

## Etat d'avancement

| Element | Etat |
|---|---|
| Lab `TP15` cree, 10 noeuds ajoutes, 3 reseaux, liens et interfaces poses | fait |
| Schema physique et plan d'adressage | fait |
| Configuration des machines (IP, services, agents) | commandes pretes dans `configs/machines/CONFIGS-MACHINES.md`, a executer apres demarrage des VM |
| Regles OPNsense (LAN + QUARANTAINE) | procedure dans `configs/tp12.3/regles-quarantaine-opnsense.md` |
| Traces du formateur pour l'enquete (TP15.2) | manquantes |
| Preuves de confinement et restauration (TP15.3) | a produire apres configuration |
