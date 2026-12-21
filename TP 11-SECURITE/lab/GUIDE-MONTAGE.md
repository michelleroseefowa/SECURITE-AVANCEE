# Guide de montage du lab M8c (VMware Workstation)

Ce guide assemble la maquette du TP : architecture, adressage, préparation des VM et ordre
d'exécution. Les configurations détaillées sont dans `../configs/`.

## 1. Ce qu'il faut

- VMware Workstation sur le PC hôte, avec un réseau host-only (VMnet2) pour l'administration.
- Les images : OPNsense, et Ubuntu Server 24.04 pour IOT-SIM, SRV-IOT, POSTE-ADMIN, PLC-GE,
  ENG-ST, SONDE-OT.
- Au plus 8 Go de RAM pour les VM (profil C), 4 h 30 de TP + 30 min de mini-évaluation.
- L'archive du lab (documentation fabricant, programme OpenPLC, capture d'incident) : elle est
  déjà intégrée dans `configs/`.

## 2. Architecture

| VM | Système | Mémoire | Adresse | Rôle | TP |
|---|---|---|---|---|---|
| FW-DLA | OPNsense | 2 Go | .1 sur chaque segment | Pare-feu de l'agence | Tous |
| IOT-SIM | Ubuntu 24.04 | 1 Go | 10.20.70.20 | Objets simulés : caméra RTSP, web, Telnet, sondes | 8c.1 à 8c.3 |
| SRV-IOT | Ubuntu 24.04 | 1 Go | 10.20.71.10 | Mosquitto, Node-RED, enregistreur | 8c.1 à 8c.3 |
| POSTE-ADMIN | Ubuntu 24.04 | 1 Go | 10.20.99.50 | Audit, collecteur syslog, tests | Tous |
| PLC-GE | Ubuntu 24.04 | 1 Go | 10.20.80.10 | Automate OpenPLC du groupe électrogène | 8c.4 |
| ENG-ST | Ubuntu 24.04 | 1 Go | 10.20.81.10 | Station d'ingénierie | 8c.4 |
| SONDE-OT | Ubuntu 24.04 | 2 Go | 10.20.81.20 | Zeek et Suricata (gestion) + carte en écoute | 8c.4 |

Segments VMware : `LS-IOT` (VLAN 70), `LS-SRVIOT` (VLAN 71), `LS-OTCTRL` (VLAN 80),
`LS-OTSUP` (VLAN 81), et `VMnet2` host-only (VLAN 99) pour l'administration.
Chaque carte de FW-DLA est raccordée à un segment ; au laboratoire, un segment par VLAN évite les
problèmes d'étiquettes VLAN retirées par certaines cartes hôtes. La carte WAN de FW-DLA (NAT)
ne sert qu'à la préparation.

```text
 PC hôte 10.20.99.2
        │
   VMnet2 (host-only, VLAN 99)
        │
   ┌────┴─────┐
   │  FW-DLA  │
   │ OPNsense │
   └┬──┬──┬──┬┘
    │  │  │  └──────────── LS-OTSUP (81) : ENG-ST .10, SONDE-OT .20
    │  │  └─────────────── LS-OTCTRL (80) : PLC-GE .10
    │  └────────────────── LS-SRVIOT (71) : SRV-IOT .10
    └───────────────────── LS-IOT (70) : IOT-SIM .20
```

## 3. Adressage

| Machine | Adresse | Passerelle |
|---|---|---|
| FW-DLA | 10.20.99.1, 10.20.70.1, 10.20.71.1, 10.20.80.1, 10.20.81.1 | - |
| PC hôte (VMnet2) | 10.20.99.2 | 10.20.99.1 |
| IOT-SIM | 10.20.70.20/24 | 10.20.70.1 |
| SRV-IOT | 10.20.71.10/24 | 10.20.71.1 |
| POSTE-ADMIN | 10.20.99.50/24 | 10.20.99.1 |
| PLC-GE | 10.20.80.10/24 | 10.20.80.1 |
| ENG-ST | 10.20.81.10/24 | 10.20.81.1 |
| SONDE-OT | 10.20.81.20/24 (gestion) | 10.20.81.1 |

La seconde carte de SONDE-OT est sur LS-OTCTRL, sans adresse IP : elle écoute.
Sur chaque Ubuntu, l'adresse est statique dans Netplan.

## 4. Préparation des VM (avant la séance)

Les paquets s'installent pendant que les VM ont encore une carte NAT temporaire :

```bash
# IOT-SIM
sudo apt install -y ffmpeg nginx apache2-utils mosquitto-clients telnetd
# MediaMTX : archive linux_amd64 depuis bluenviron/mediamtx (GitHub)
# SRV-IOT
sudo apt install -y mosquitto mosquitto-clients ffmpeg nodejs npm
sudo npm install -g --unsafe-perm node-red@4
# POSTE-ADMIN et ENG-ST
sudo apt install -y nmap mosquitto-clients mbpoll tcpdump
# SONDE-OT : Suricata (ppa:oisf/suricata-stable) et Zeek (dépôt zeek.org)
# PLC-GE : OpenPLC Runtime v3 (thiagoralves/OpenPLC_v3, ./install.sh linux)
```

Node-RED 4 fonctionne avec le Node.js 18 d'Ubuntu 24.04. Le serveur Telnet s'appelle `telnetd`
ou `inetutils-telnetd` selon la version ; il n'est installé que sur IOT-SIM pour simuler un objet
d'usine.

## 5. Ordre de montage

1. Créer FW-DLA et les VM, les raccorder aux segments, puis configurer les adresses.
2. Assigner les interfaces OPNsense (Interfaces > Assignments), vérifier que l'interface web
   répond sur https://10.20.99.1 depuis le PC hôte.
3. Vérifier depuis chaque VM : `ping 10.20.x.1` puis `ping` du PC hôte pour POSTE-ADMIN.
4. Exécuter les TP dans l'ordre ; collecter les captures au fur et à mesure.

## 6. Ce qui se configure par TP

### TP8c.1 - zone IoT

- FW-DLA : interfaces, alias, règles, NTP sur IOT (`../configs/pare-feu/8c1-regles-opnsense.md`).
- IOT-SIM : MediaMTX + diffusion ffmpeg, NTP (`NTP=10.20.70.1`).
- SRV-IOT : enregistreur ffmpeg vers `/srv/nvr`, écouteurs de test `nc` sur 8883 et 443.
- POSTE-ADMIN : tests de refus, lecture des journaux OPNsense.

### TP8c.2 - broker MQTT

- SRV-IOT : PKI, certificat `mqtt.dla.camtrust.lab`, `camtrust.conf`, `passwd`, `acl`,
  Node-RED (éditeur en 127.0.0.1) et collecteur syslog sur POSTE-ADMIN.
- IOT-SIM : `ca.crt`, entrée `/etc/hosts`, sondes (`../configs/mqtt/sondes/`).
- ENG-ST : `ca.crt` et `/etc/hosts` (compte `eng-st`).
- POSTE-ADMIN : `10-collecteur.conf` (UDP 514).

### TP8c.3 - audit

- Signature de l'ordre de mission (`../configs/audit/ordre-mission.md`) avant tout balayage.
- FW-DLA : règle temporaire AUDIT 8c.3 avec plage horaire.
- POSTE-ADMIN : nmap, tests des identifiants d'usine, tcpdump Telnet.
- IOT-SIM : corrections MediaMTX, nginx, Telnet (`../configs/audit/corrections.sh`).

### TP8c.4 - OT

- PLC-GE : mot de passe, chargement de `groupe-electrogene.st`, Modbus 502, Start PLC.
- FW-DLA : alias et règles (`../configs/pare-feu/8c4-regles-opnsense.md`).
- ENG-ST : mbpoll (lectures).
- SONDE-OT : carte en écoute, Zeek (`detect-modbus.zeek`), Suricata (`ot-local.rules`),
  rejeu de `8c4-incident.pcap`, rsyslog vers POSTE-ADMIN.

## 7. Checklist des captures

Les captures C1 à C17 sont listées dans `../livrable/captures/README.md`. Une capture par
vérification, recadrée et légendée, insérée à l'emplacement prévu dans `../livrable/LIVRABLE.md`.

## 8. Points de vigilance

- Désactiver le DHCP VMware sur VMnet2 : le PC hôte doit garder 10.20.99.2.
- Vérifier le nom des cartes (`ip -br link`) avant les commandes de sonde (ens34 dans le sujet).
- Ne jamais pousser de mot de passe ni de clé privée dans le dépôt.
- Le rendu est limité à 5 pages par document : vérifier l'export avant dépôt.
