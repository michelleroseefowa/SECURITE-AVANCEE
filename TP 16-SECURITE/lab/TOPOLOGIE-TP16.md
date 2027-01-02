# Lab TP16 - Topologie NetDevOps (profil F)

Auteure : FOWA NJAMI MICHELLE ROSEE. Derniere mise a jour : 02/01/2027.

## Principe du profil F

La topologie complete tourne sur le serveur mutualise du formateur. Chaque binome dispose
de ses propres routeurs (Cisco IOSv et VyOS d'agence) et d'un acces au SIEM Wazuh. Le poste
etudiant sert de console d'administration : Git, Ansible, et acces a l'instance Batfish.

![Architecture NetDevOps CamTrust](architecture-netdevops.png)

## Elements de la plateforme

| Element | Role | Adresse / acces |
|---|---|---|
| Serveur mutualise (formateur) | Heberge les routeurs, Batfish, Oxidized, Git, Wazuh | `http://172.23.102.138` (compte `admin` / `pnet`) |
| Routeurs Cisco IOSv d'agence (20) | Acces WAN/MPLS, durcissement IOS | Boucle de gestion `10.255.0.0/24`, voir inventaire |
| Routeurs VyOS d'agence (20) | Segmentation interne, pare-feu de zones | Boucle de gestion `10.255.0.0/24`, voir inventaire |
| Passerelle Ansible | Controle des routeurs en SSH (network_cli) | Conteneur `ansible` sur le serveur mutualise |
| Depot Git `infra-camtrust` | Versionne les configurations et les politiques | Serveur mutualise, `git@172.23.102.138:/srv/git/infra-camtrust.git` |
| Oxidized | Sauvegarde automatique toutes les heures et commit Git | Conteneur `oxidized`, sortie `configs/sauvegardes/` |
| Batfish | Analyse hors ligne des configurations avant deploiement | Instance du serveur, `http://172.23.102.138:9997` |
| SIEM Wazuh | Collecte syslog des routeurs, alerte sur modification | `10.10.99.30` (TP12/TP15), manager 4.12.0 |
| Poste etudiant | Console : Git, Ansible, SSH, acces web Batfish et Wazuh | Reseau du lab |

## Inventaire des 40 routeurs

L'inventaire complet est dans `configs/inventaire/routeurs.csv`. Il couvre 20 agences,
chacune avec deux routeurs :

- un routeur Cisco IOSv `R-<CODE>-C` (acces WAN/MPLS, gh0 `10.255.0.x`) ;
- un routeur VyOS `R-<CODE>-V` (segmentation, eth0 `10.255.0.x`) ;
- routeurs du siege : Douala (`DLA`) et Yaounde (`YDE`), en tete de groupe `siege`.

Groupes Ansible : `routeurs_cisco`, `routeurs_vyos`, `agences`, `siege`, et un groupe
par region (`littoral`, `centre`, `nord`, `adamaoua`, `nord_ouest`, `sud_ouest`, `ouest`,
`sud`, `est`).

| Agence | Code | Cisco gh0 | VyOS eth0 | Region |
|---|---|---|---|---|
| Douala (siege) | DLA | 10.255.0.2 | 10.255.0.3 | Littoral |
| Yaounde (siege) | YDE | 10.255.0.4 | 10.255.0.5 | Centre |
| Garoua | GOU | 10.255.0.6 | 10.255.0.7 | Nord |
| Maroua | MRA | 10.255.0.8 | 10.255.0.9 | Nord |
| Ngaoundere | NGD | 10.255.0.10 | 10.255.0.11 | Adamaoua |
| Tibati | TIB | 10.255.0.12 | 10.255.0.13 | Adamaoua |
| Bamenda | BDA | 10.255.0.14 | 10.255.0.15 | Nord-Ouest |
| Kumba | KUM | 10.255.0.16 | 10.255.0.17 | Sud-Ouest |
| Bafoussam | BAF | 10.255.0.18 | 10.255.0.19 | Ouest |
| Dschang | DSG | 10.255.0.20 | 10.255.0.21 | Ouest |
| Foumban | FMB | 10.255.0.22 | 10.255.0.23 | Ouest |
| Ebolowa | EBO | 10.255.0.24 | 10.255.0.25 | Sud |
| Sangmelima | SML | 10.255.0.26 | 10.255.0.27 | Sud |
| Bertoua | BER | 10.255.0.28 | 10.255.0.29 | Est |
| Meiganga | MEG | 10.255.0.30 | 10.255.0.31 | Est |
| Nkongsamba | NKS | 10.255.0.32 | 10.255.0.33 | Littoral |
| Edea | EDE | 10.255.0.34 | 10.255.0.35 | Littoral |
| Limbe | LMB | 10.255.0.36 | 10.255.0.37 | Littoral |
| Kribi | KRI | 10.255.0.38 | 10.255.0.39 | Littoral |
| Mbalmayo | MBY | 10.255.0.40 | 10.255.0.41 | Centre |

Le fichier CSV porte aussi le router-id de bouclage (`10.255.255.x`) et la version cible.

## Reseaux du lab

| Reseau | Usage | Adresse |
|---|---|---|
| MGMT | Administration SSH, syslog, Ansible | `10.255.0.0/24` |
| WAN | Liaisons agences vers le siege (MPLS/Internet simule) | `10.200.0.0/16` |
| LAN-AGENCE | Zones utilisateurs et serveurs d'agence (simule) | `10.20.x.0/24` |
| SIEM | Wazuh manager, collecte syslog UDP 514 | `10.10.99.30` |

## Acces aux machines

1. Ouvrir `http://172.23.102.138`, compte `admin` / `pnet`.
2. Le lab `TP16` est une copie de `TP15` ; demarrer les noeuds du binome.
3. Routeurs : console VNC ou SSH depuis le poste etudiant (`netdevops` + cle ed25519,
   cle privee hors du depot).
4. Serveur NetDevOps : `ssh netdevops@172.23.102.138`, conteneurs `ansible`, `oxidized`,
   `batfish`, `wazuh-manager`.
5. Batfish : interface web `http://172.23.102.138:9997` ou `pybatfish` en Python.

## Scenario fil rouge (2027)

CamTrust ouvre trois agences : Bafoussam (`BAF`), Bertoua (`BER`) et Kribi (`KRI`).
Elles figurent dans l'inventaire avec `statut = ouverture-2027`. Objectif : routeur neuf
configure et durci en moins de 5 minutes, identique partout, puis alerte sur toute
modification manuelle. Procedure : `infra-camtrust/README.md` ; demonstration
guidee : `lab/DEMONSTRATION-GUIDEE.md`.

## Etat d'avancement

| Element | Etat |
|---|---|
| Depot `infra-camtrust` (inventaire, group_vars, host_vars, playbooks, Batfish Kribi) | fait (`infra-camtrust/`) |
| Playbooks de durcissement Cisco IOSv et VyOS | ecrits, valides en syntaxe, a executer dans le lab |
| Oxidized (compte `oxidized` en lecture seule, source `adresse:modele`, crochet SIEM) | configuration prete (`configs/oxidized/`), a deployer |
| Batfish : instantane, politiques, script | ecrit, a executer sur le serveur |
| Regle Wazuh et detection de derive | ecrites, a tester dans le lab |
| Preuves et captures C01 a C14 | a produire |
| Demonstration guidee (10 min) | script pret dans `lab/DEMONSTRATION-GUIDEE.md` |
