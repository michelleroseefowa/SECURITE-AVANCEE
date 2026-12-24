# Guide de montage - Lab TP12 (PNETLab)

Auteur : FOWA NJAMI MICHELLE ROSEE
Dernière mise à jour : 24/12/2026

## 1. Schémas

Topologie physique réelle du lab (relevée dans `/opt/unetlab/labs/TP12.unl`) :

![Topologie du lab TP12](topologie-pnetlab.png)

Chaîne logique des journaux jusqu'à l'analyste N1 :

![Architecture SIEM CamTrust](architecture-wazuh.png)

Les deux images sont régénérées par `python lab/diagrammes.py`.

## 2. Topologie physique

| Élément | Détail |
|---|---|
| Hôte PNETLab | `172.23.102.138`, interface web `http://172.23.102.138`, compte `admin` / `pnet` |
| Lab | `TP12` (`/opt/unetlab/labs/TP12.unl`) |
| Nœud 1 | `Linux`, type QEMU, image `linux-ubuntu-24-04-server`, 2 CPU, 4 Go RAM, disque 24 Go |
| Réseau | Cloud `Net` de type `pnet_nat`, interface `e0` du nœud |
| Système | Ubuntu 24.04.5 LTS, adresse `10.0.137.233/24`, passerelle `10.0.137.1` |
| Accès | `ubuntu` / `ubuntu` en SSH (ou console VNC depuis PNETLab) |
| Poste étudiant | Wi-Fi `10.136.229.75`, navigateur + terminal |

Le lab ne contient qu'un seul nœud : toute la chaîne Wazuh est installée sur la VM
Ubuntu (mode tout-en-un), conformément au TP. Le poste de l'étudiant accède à
l'interface PNETLab, puis à la VM par la console ou par SSH.

## 3. Installation de Wazuh 4.12.0 sur la VM

1. Agrandir le disque de la VM : 8 Go au départ, redimensionné à 24 Go
   (`growpart /dev/vda 1` puis `resize2fs /dev/vda1`).
2. Préparer le dépôt Wazuh 4.12 :
   ```bash
   curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH | gpg --dearmor -o /usr/share/keyrings/wazuh.gpg
   echo "deb [signed-by=/usr/share/keyrings/wazuh.gpg] https://packages.wazuh.com/4.x/apt/ stable main" \
     > /etc/apt/sources.list.d/wazuh.list
   apt-get update
   ```
3. Installer les paquets :
   ```bash
   apt-get install -y wazuh-indexer wazuh-manager wazuh-dashboard filebeat
   ```
   Versions vérifiées : `wazuh-manager 4.12.0-1`, `wazuh-indexer 4.12.0-1`,
   `wazuh-dashboard 4.12.0-1`, `filebeat 7.10.2-2`.
4. Déposer les fichiers locaux :
   - `/var/ossec/etc/decoders/local_decoder.xml` (copie de `configs/wazuh/local_decoder.xml`)
   - `/var/ossec/etc/rules/local_rules.xml` (version réglée : `configs/wazuh/local_rules.regle.xml`)
5. Contrôler et démarrer le manager :
   ```bash
   /var/ossec/bin/wazuh-analysisd -t
   systemctl restart wazuh-manager
   systemctl is-active wazuh-manager
   ```
6. Ajouter le bloc de collecte `configs/wazuh/ossec.conf.extrait` à la fin de
   `/var/ossec/etc/ossec.conf`, créer `/var/log/camtrust/vpn.log` et
   `/var/log/camtrust/cbs.log`, puis `/var/ossec/bin/wazuh-analysisd -t` et
   `systemctl restart wazuh-manager`. L'indexeur, Filebeat et le Dashboard ne sont
   pas démarrés (4 Go de mémoire sur la VM) : les alertes sont lues dans
   `/var/ossec/logs/alerts/alerts.json`.

## 4. Journaux collectés

| Fichier | Contenu collecté |
|---|---|
| `/var/log/auth.log` | SSH, sudo, création de comptes, `usermod` |
| `/var/log/syslog` | `systemd`, arrêt de services |
| `/var/log/camtrust/vpn.log` | connexions VPN CamTrust (décodeur `camtrust-vpn`) |
| `/var/log/camtrust/cbs.log` | opérations API CBS (décodeur `camtrust-cbs`) |

Les journaux `camtrust` sont créés dans `/var/log/camtrust/` avant le démarrage de la collecte.

## 5. Preuves à joindre au livrable

| Preuve | Emplacement |
|---|---|
| Règles et décodeurs | `configs/wazuh/` |
| Règles Sigma | `configs/sigma/` |
| Tests `wazuh-logtest` | `configs/preuves/` |
| Corpus et résultats de mesure | `configs/tests/` et `configs/tests/resultats/` |
| Tableaux de bord | `configs/dashboards/` et `livrable/captures/` |
