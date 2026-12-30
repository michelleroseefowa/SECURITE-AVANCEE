# TP15 - Configuration des machines du lab

Auteure : FOWA NJAMI MICHELLE ROSEE. Derniere mise a jour : 30/12/2026.

Ce fichier donne les commandes a taper sur chaque machine du lab `TP15`. Les machines
doivent etre demarrees dans PNETLab. Les mots de passe ne sont pas dans le depot public.

## 1. FW-OPNSENSE (10.30.10.1 / 10.30.250.1)

Console PNETLab, compte `root` / `opnsense`.

1. Assigner les interfaces : e0 = WAN (vtnet0), e1 = LAN (vtnet1), e2 = OPT1 `QUAR` (vtnet2).
2. Interfaces > LAN : IPv4 statique `10.30.10.1/24`. Interfaces > QUAR : `10.30.250.1/24`.
3. Services > DHCPv4 > LAN : plage `10.30.10.100` a `10.30.10.200`.
   Services > DHCPv4 > QUAR : plage `10.30.250.50` a `10.30.250.100`.
4. Firewall > NAT > Outbound : mode automatique (LAN et QUAR sortent par le WAN).
5. Firewall > Rules > LAN : autoriser le LAN (lab). Firewall > Rules > QUAR : appliquer
   les regles de `configs/tp12.3/regles-quarantaine-opnsense.md` (interface QUAR, plus de VLAN).
6. Firewall > Settings > Advanced : journaliser les regles par defaut.
7. Verification : `ping 10.30.10.1` depuis le LAN, `ping 10.30.250.1` depuis PC-QUARANTAINE,
   `ping 1.1.1.1` depuis le LAN, refus depuis PC-QUARANTAINE.

## 2. Machines Ubuntu (image linux-ubuntu-24-04-server, compte ubuntu/ubuntu)

Exemple generique (remplacer ADRESSE et NOM) :

```bash
sudo hostnamectl set-hostname NOM
sudo tee /etc/netplan/01-tp15.yaml > /dev/null <<'EOF'
network:
  version: 2
  ethernets:
    enp0s3:
      dhcp4: false
      addresses: [ADRESSE/24]
      gateway4: 10.30.10.1
      nameservers:
        addresses: [10.30.10.1, 1.1.1.1]
EOF
sudo chmod 600 /etc/netplan/01-tp15.yaml
sudo netplan apply
ip -4 a && ping -c 2 10.30.10.1
```

Verifier le nom de l'interface avec `ip link` (souvent `enp0s3` ou `ens3`).

| Machine | Adresse | Nom |
|---|---|---|
| SIEM-WAZUH | 10.30.10.10 | siem-wazuh |
| THEHIVE | 10.30.10.30 | thehive |
| ARKIME | 10.30.10.31 | arkime |
| VELOCIRAPTOR | 10.30.10.32 | velociraptor |
| FILE-SRV | 10.30.10.20 | file-srv |
| BACKUP-SRV | 10.30.10.40 | backup-srv |

## 3. SIEM-WAZUH (10.30.10.10)

Wazuh 4.12 est deja installe (TP12). Garder les regles et decoders locaux.

```bash
sudo systemctl status wazuh-manager wazuh-indexer wazuh-dashboard filebeat
```

Ajouter les agents (Wazuh agent) sur FILE-SRV, BACKUP-SRV, THEHIVE, ARKIME et les postes
Windows avec l'adresse `10.30.10.10`. Verifier dans le dashboard : Agents > actifs.

## 4. FILE-SRV (10.30.10.20)

```bash
sudo apt update && sudo apt install -y samba
sudo useradd -m svc-fichiers && sudo smbpasswd -a svc-fichiers
sudo useradd -m svc-prestataire && sudo smbpasswd -a svc-prestataire
sudo mkdir -p /srv/fichiers/clients && sudo chown -R svc-fichiers:svc-fichiers /srv/fichiers
sudo tee -a /etc/samba/smb.conf > /dev/null <<'EOF'

[fichiers]
   path = /srv/fichiers
   browseable = yes
   read only = no
   valid users = svc-fichiers, svc-prestataire
EOF
sudo systemctl restart smbd
```

Agent FIM (Wazuh) : surveiller `/srv/fichiers` (syscheck directories dans `ossec.conf`).

## 5. BACKUP-SRV (10.30.10.40)

```bash
sudo apt update && sudo apt install -y rsync
sudo mkdir -p /sauvegarde/hors-ligne
# Copie depuis FILE-SRV
rsync -a svc-fichiers@10.30.10.20:/srv/fichiers/ /sauvegarde/hors-ligne/
# Manifeste d'integrite
cd /sauvegarde/hors-ligne && find . -type f -exec sha256sum {} + > MANIFESTE.sha256
sha256sum -c MANIFESTE.sha256
```

Ne pas exposer la sauvegarde sur le LAN en permanence (la debrancher ou la garder hors ligne).
Joindre l'agent FIM et la verification du manifeste dans `configs/tp12.3/restauration-verification.md`.

## 6. THEHIVE (10.30.10.30)

TheHive 5 en Docker (Docker + docker compose). Etapes :

```bash
sudo apt update && sudo apt install -y docker.io docker-compose-plugin
sudo mkdir -p /opt/thehive && cd /opt/thehive
# docker-compose.yml TheHive 5 + Cassandra + Elasticsearch (image strangebee/thehive:5)
# suivez le compose officiel TheHive 5, puis :
sudo docker compose up -d
sudo docker compose ps
```

Interface : `http://10.30.10.30:9000` (compte admin cree au premier lancement).
Creer l'organisation `CamTrust`, les utilisateurs RSSI / analyste N1, un cas `INC-2026-001`.

## 7. ARKIME (10.30.10.31)

```bash
sudo apt update && sudo apt install -y arkime
# Configuration : /opt/arkime/etc/config.ini (elasticsearch sur la meme machine ou THEHIVE)
# Initialiser : /opt/arkime/db/db.pl http://127.0.0.1:9200 init
# Capture : arkime-capture -i enp0s3 (ou interface du LAN) -c config.ini
```

Interface : `http://10.30.10.31:8005`. Capturer le trafic du LAN pour la chasse (TP15.2).

## 8. VELOCIRAPTOR (10.30.10.32)

```bash
# Telecharger le serveur Velociraptor (release officielle) et generer les configs
velociraptor config generate > server.config.yaml
# Configurer le serveur (GUI https://10.30.10.32:8889), creer les clients Windows/Linux
# Installer l'agent sur FILE-SRV, BACKUP-SRV et les postes (MSI Windows)
```

Collecter les artefacts sur les postes et le serveur de fichiers (TP15.2).

## 9. Postes Windows (win-10-lite)

PC-GUICHET1 `10.30.10.50`, PC-GUICHET2 `10.30.10.51`, PC-QUARANTAINE `10.30.250.50`,
masque `255.255.255.0`, passerelle `10.30.10.1` (ou `10.30.250.1` pour PC-QUARANTAINE).
Installer l'agent Wazuh et l'agent Velociraptor. Creer un compte local `svc-prestataire`
ou un partage simule pour l'exercice.

## 10. Ce qui reste a faire (pour continuer avec une autre IA)

1. Demarrer les machines et executer les commandes ci-dessus, une par une, avec captures.
2. Configurer OPNsense (interfaces, DHCP, NAT, regles QUAR) et capturer les regles + les refus.
3. Lancer les services (Wazuh, TheHive, Arkime, Velociraptor) et capturer les preuves.
4. Completer `livrable/LIVRABLE.md` sections TP15.2 et TP15.3 avec les captures et empreintes.
5. Regenerer les Word : `python "TP 15-SECURITE/tools/md2docx.py"`.
