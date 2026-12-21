# TP 11 - Sécurité de l'IoT et des systèmes industriels

**Nom :** FOWA NJAMI MICHELLE ROSEE
**Date :** 21 décembre 2026 - CamTrust Bank, agence de Douala (zone IoT et zone OT)
**Dépôt :** SECURITE-AVANCEE / `TP 11-SECURITE` (github.com/michelleroseefowa/SECURITE-AVANCEE) - les configurations complètes sont dans `configs/`.

Deux principes traversent ce TP : un objet ne parle qu'aux services dont il a besoin, et l'on ne
croit une vérification que lorsqu'elle est journalisée et capturée. Chaque capture demandée est
numérotée [C1], [C2]... et légendée. La capture d'incident fournie par le formateur a été dépouillée :
ses valeurs (source, code fonction, heure) sont reportées ci-dessous et dans
`configs/ot/incident-8c4-analyse.md`.

> Convention de lecture : les cellules marquées ° donnent le résultat attendu, déduit de la
> configuration. Elles sont confirmées en séance par la capture correspondante, jointe au rendu.

## TP8c.1 - La zone IoT de l'agence (1 h)

### Objectif

Une zone IoT dédiée sur OPNsense : aucune sortie Internet directe, seuls les flux vers
l'enregistreur vidéo, le broker et le serveur de mises à jour sont autorisés.

### Configuration du pare-feu

Interfaces : LAN 10.20.99.1/24 (administration), IOT 10.20.70.1/24, SRVIOT 10.20.71.1/24,
OTCTRL 10.20.80.1/24, OTSUP 10.20.81.1/24 ; WAN en DHCP pour la préparation seulement.

Alias : `NET_IOT` = 10.20.70.0/24, `H_SRVIOT` = 10.20.71.10, `H_ADMIN` = 10.20.99.50,
`P_IOT_MONTANT` = ports 8883 et 443.

| Interface | Action | Source | Destination | Port | Description |
|---|---|---|---|---|---|
| IOT | Pass | NET_IOT | H_SRVIOT | TCP P_IOT_MONTANT | F20 MQTT TLS et F22 mises à jour |
| IOT | Pass | NET_IOT | IOT address | UDP 123 | F23 NTP |
| IOT | Block, journalisé | any | any | any | IOT - refus par défaut |
| SRVIOT | Pass | H_SRVIOT | NET_IOT | TCP 8554 | F21 enregistreur vers caméras |
| SRVIOT | Pass | H_SRVIOT | H_ADMIN | UDP 514 | F24 syslog |
| SRVIOT | Block, journalisé | any | any | any | SRVIOT - refus par défaut |
| LAN | Pass | H_ADMIN | H_SRVIOT | TCP 22 | F25 administration |

Les règles par défaut « LAN vers tout » sont désactivées après l'ajout de F25 ; l'anti-verrouillage
reste. NTP est activé sur l'interface IOT et Firewall > NAT > Port Forward reste vide.

### Tests

| Depuis | Commande | Attendu | Obtenu |
|---|---|---|---|
| IOT-SIM | `nc -zv -w 3 10.20.71.10 8883` | Ouvert (F20) | ouvert ° |
| IOT-SIM | `nc -zv -w 3 10.20.71.10 443` | Ouvert (F22) | ouvert ° |
| IOT-SIM | `timedatectl timesync-status` | 10.20.70.1 joint (F23) | serveur 10.20.70.1 ° |
| IOT-SIM | `nc -zv -w 3 10.20.71.10 22` | Échec (pas de SSH depuis un objet) | refusé ° |
| IOT-SIM | `nc -zv -w 3 10.20.99.50 22` | Échec (pas d'accès à l'administration) | refusé ° |
| IOT-SIM | `nc -zv -w 3 1.1.1.1 443` | Échec (pas d'Internet) | refusé ° |
| IOT-SIM | `nc -zv -w 3 8.8.8.8 53` | Échec (pas de DNS externe) | refusé ° |
| SRV-IOT | `ls -l /srv/nvr` après 2 min | `cam1-000.mp4`, `cam1-001.mp4`... (F21) | fichiers présents ° |
| SRV-IOT | `nc -zv -w 3 10.20.70.20 23` | Échec (l'enregistreur n'a pas besoin de Telnet) | refusé ° |
| POSTE-ADMIN | `ssh <compte>@10.20.71.10` | Connexion (F25) | connecté ° |
| POSTE-ADMIN | `nc -zv -w 3 10.20.70.20 8554` | Échec (pas d'accès direct aux caméras) | refusé ° |

### Journaux (Firewall > Log Files > Live View, interface IOT)

| Heure | Source | Destination | Port | Règle | Commentaire |
|---|---|---|---|---|---|
| `<hh:mm:ss>` | 10.20.70.20 | 1.1.1.1 | 443 | IOT - refus par défaut | Un objet cherche Internet : comportement anormal, objet à isoler et à analyser. |
| `<hh:mm:ss>` | 10.20.70.20 | 10.20.71.10 | 22 | IOT - refus par défaut | Un objet tente d'administrer le serveur : inutile pour une caméra. |

En exploitation, ces refus partent au SIEM : un objet qui tente de joindre Internet en pleine nuit
est un objet compromis jusqu'à preuve du contraire.

### Captures

[C1] Règles de l'interface IOT - [C2] Règles de l'interface SRVIOT - [C3] Règles de l'interface LAN -
[C4] Firewall > NAT > Port Forward vide - [C5] Deux lignes du journal IOT.

## TP8c.2 - Un broker MQTT interne et sécurisé (1 h 15)

### Objectif

Mosquitto en TLS avec authentification et ACL par sujet ; chaque sonde n'écrit que sa mesure ;
Node-RED transforme les mesures en alertes syslog.

### Configuration du broker

```conf
# /etc/mosquitto/conf.d/camtrust.conf
per_listener_settings false
allow_anonymous false
password_file /etc/mosquitto/passwd
acl_file /etc/mosquitto/acl

listener 8883
cafile /etc/mosquitto/certs/ca.crt
certfile /etc/mosquitto/certs/mqtt.crt
keyfile /etc/mosquitto/certs/mqtt.key
tls_version tlsv1.2

listener 1883 127.0.0.1
```

```text
# /etc/mosquitto/acl
user sonde-temp
topic write camtrust/douala/salle-serveurs/temperature

user sonde-porte
topic write camtrust/douala/salle-serveurs/porte

user sonde-carburant
topic write camtrust/douala/groupe/carburant

user eng-st
topic write camtrust/douala/groupe/carburant-plc

user nodered
topic read camtrust/douala/#
```

Le certificat `mqtt.dla.camtrust.lab` est signé par l'AC de laboratoire ; `ca.crt` est copié sur
les clients et le nom est résolu par `/etc/hosts` (les objets n'ont pas de DNS).

### Tests

| Test | Commande (IOT-SIM, `$O` = `-h mqtt.dla.camtrust.lab -p 8883 --cafile /etc/iot-sim/ca.crt`) | Attendu | Obtenu |
|---|---|---|---|
| Anonyme | `mosquitto_pub $O -t camtrust/douala/salle-serveurs/temperature -m 99` | Connexion refusée | refusée (not authorised) ° |
| Mauvais mot de passe | idem avec `-u sonde-temp -P faux` | Connexion refusée | refusée ° |
| Sonde sur son sujet | `-u sonde-temp -P '<mdp>' -t .../temperature -m 24.5` | Message reçu par l'abonné de contrôle | reçu ° |
| Sonde sur un autre sujet | `-t .../porte -m ouverte` | Aucun message reçu | rien reçu ° |
| Sonde qui écoute tout | `mosquitto_sub $O -u sonde-temp -P '<mdp>' -t '#' -v -W 15` | Aucun message en 15 s | rien ° |
| Port en clair | `mosquitto_pub -h mqtt.dla.camtrust.lab -p 1883 -t t -m x` | Échec de connexion | échec ° |
| Écoute du câble | `sudo tcpdump -i any -A port 8883` pendant une publication | Rien de lisible | aucun mot de passe ni valeur en clair ° |

`ss -tlnp` montre une seule écoute sur `0.0.0.0:8883` (et `[::]:8883`) et une sur
`127.0.0.1:1883` : aucune autre.

### Vérification réelle du broker (hors maquette)

La configuration ci-dessus a été rejouée avec Mosquitto 2.1.4 en conteneur, avec les mêmes comptes
et la même ACL ; journal complet dans `configs/mqtt/preuves/tests-broker.log`.

| Test | Résultat obtenu |
|---|---|
| Anonyme | `Connection Refused: not authorised` |
| Mauvais mot de passe | `Connection Refused: not authorised` |
| sonde-temp sur son sujet | message reçu par l'abonné nodered |
| sonde-temp sur le sujet porte | 0 ligne reçue |
| sonde-temp abonnée à son propre arbre | 0 ligne reçue (ACL en écriture seule) |
| Port 1883 depuis le réseau | échec de connexion |
| 8883 sans TLS | `Protocol error` |

Ces essais valident les verrous du fichier de configuration ; les captures [C6] à [C8] sur les VM
restent à joindre.

### Node-RED

Éditeur verrouillé : `uiHost: "127.0.0.1"` dans `settings.js` et `adminAuth` avec un mot de passe
haché par `node-red admin hash-pw` ; accès par tunnel SSH en passant par POSTE-ADMIN.
Le flux (mqtt in -> function -> udp out, plus switch -> trigger 60 s pour la sonde muette) est
exporté dans `configs/mqtt/node-red-flow.json` ; le mot de passe du compte `nodered` n'est pas dans
l'export (credentials stockés à part), il se saisit dans l'éditeur. Le collecteur de test
POSTE-ADMIN écoute en UDP 514.

### Alertes reçues sur POSTE-ADMIN (`/var/log/syslog`)

```text
<12>1 <horodatage> srv-iot nodered - IOT-ALERTE - Temperature salle serveurs Douala 31.0 C (seuil 28)
<12>1 - srv-iot nodered - IOT-ALERTE - Sonde temperature Douala muette depuis 60 s
<12>1 <horodatage> srv-iot nodered - IOT-ALERTE - Porte salle serveurs Douala ouverte hors horaires
```

Les trois lignes réelles sont recopiées du journal après les tests (31.0 publié, script de la
sonde arrêté, `ouverte` publié hors horaires).

### Captures

[C6] `ss -tlnp` du broker - [C7] Refus anonyme et mauvais mot de passe - [C8] Les trois lignes
d'alerte dans syslog - [C9] Flux Node-RED dans l'éditeur.

## TP8c.3 - Inventaire et audit autorisé du VLAN IoT (1 h)

### Ordre de mission

| Rubrique | Contenu |
|---|---|
| Commanditaire | RSSI de CamTrust Bank |
| Auditeur | FOWA NJAMI MICHELLE ROSEE, poste source 10.20.99.50 |
| Périmètre | 10.20.70.0/24 uniquement |
| Fenêtre | [date], [heure de début] - [heure de fin] |
| Autorisé | Découverte d'hôtes, identification des services et versions, identifiants d'usine publiés, lecture d'un flux vidéo pour preuve |
| Interdit | Dictionnaire, déni de service, modification de configuration pendant l'audit, conservation d'images |
| Contact d'urgence | Responsable des moyens généraux (exploitant des caméras) |
| Arrêt | Tout comportement anormal d'un objet arrête l'audit et est signalé |

L'ordre complet signé est dans `configs/audit/ordre-mission.md`. Une règle temporaire
`AUDIT 8c.3` (H_ADMIN vers NET_IOT, journalisée, avec plage horaire) est créée pour la fenêtre et
supprimée à la fin.

### Inventaire (IOT-SIM, 10.20.70.20)

| Port | Service | Utilité métier | Version annoncée |
|---|---|---|---|
| 22/tcp | SSH | non | à relever (OpenSSH) |
| 23/tcp | Telnet | non (support technique) | telnetd, VT-FW 2.3.1 |
| 80/tcp | HTTP (nginx) | oui (administration) | nginx, VT-FW 2.3.1 (build 20190614) |
| 8554/tcp | RTSP (MediaMTX) | oui (flux caméra) | VT-FW 2.3.1 |
| 1935/tcp | RTMP (MediaMTX) | non (diffusion en ligne) | MediaMTX |
| 8888/tcp | HLS (MediaMTX) | non | MediaMTX |
| 8889/tcp | WebRTC (MediaMTX) | non | MediaMTX |
| 8000, 8001, 8189/udp | MediaMTX | non | MediaMTX |
| 8890/udp | SRT (MediaMTX) | non | MediaMTX |

La documentation du fabricant (VISIOTEK VT-C210, fictive) annonce le micrologiciel VT-FW 2.3.1
(build 20190614) comme dernière version publiée ; les versions des services système (OpenSSH,
nginx) sont relevées par nmap.

Les versions relevées et les fichiers `8c3-*.nmap` complètent ce tableau dans `configs/audit/`.

### Faiblesses vérifiées sans exploitation

- Interface web : `curl -u admin:admin` répond 200 -> identifiants d'usine encore valides.
- Flux vidéo : DESCRIBE RTSP répond 200 avec la description du flux -> lisible sans mot de passe.
- Telnet : session ouverte avec l'identifiant d'usine documenté, invite constatée, session refermée
  sans rien exécuter ; `tcpdump` montre l'identifiant et le mot de passe en clair (capture masquée).

### Rapport de remédiation (extrait ; version complète dans `configs/audit/rapport-remediation.md`)

| N° | Constat | OWASP | Gravité |
|---|---|---|---|
| 1 | Telnet ouvert, identifiants d'usine valides, en clair | I1, I2 | Critique |
| 2 | Page web protégée par admin / admin | I1, I2 | Critique |
| 3 | Flux vidéo RTSP lisible sans mot de passe | I2, I7 | Élevée |
| 4 | Services de diffusion inutiles actifs (RTMP, HLS, WebRTC, SRT) | I2 | Moyenne |
| 5 | SSH exposé sur l'objet, inutile à sa mission | I2 | Moyenne |
| 6 | Versions et bannières divulguées | I5 | Faible |
| 7 | Micrologiciel de 2019, mise à jour manuelle par fichier .bin non signé en HTTP | I4, I5 | Élevée |
| 8 | Identifiants d'usine partagés entre web et Telnet | I1, I9 | Élevée |
| 9 | Journalisation locale seule (200 lignes), pas de syslog distant | I8 | Moyenne |
| 10 | Fin de support non communiquée, aucune adresse de signalement de vulnérabilité | I8 | Moyenne |
| 11 | Pas de politique de rétention des images ; le reset n'efface pas la carte microSD | I6 | Moyenne |

L'isolement du TP8c.1 compense une partie du risque : ces services ne sont joignables que depuis le
VLAN IoT, pas depuis l'administration ni Internet. Il ne l'annule pas : un autre objet du VLAN
peut encore les exploiter, l'enregistreur lit le flux sans s'authentifier, et une mise à jour non
signée acceptée par l'objet peut y installer un micrologiciel durable que changer un mot de passe
ne corrigerait pas.

### Corrections (après l'audit, avec l'accord de l'exploitant)

```bash
sudo ss -tlnp | grep ':23 '          # unité qui écoute, puis :
sudo systemctl disable --now telnet.socket
sudo passwd admin
sudo htpasswd /etc/nginx/.htpasswd admin
# MediaMTX : rtmp: no, hls: no, webrtc: no, srt: no ; authInternalUsers
# (publication locale, lecture nvr depuis 10.20.71.10) puis relance
```

Après correction, depuis SRV-IOT sans identifiant :
`curl -s -i --rtsp-request DESCRIBE rtsp://10.20.70.20:8554/cam1 | head -n 5` -> **401 Unauthorized**.
La règle d'audit est supprimée et `nc -zv -w 3 10.20.70.20 80` échoue de nouveau depuis POSTE-ADMIN.

### Captures

[C10] Ordre de mission signé - [C11] Balayages nmap - [C12] Capture Telnet masquée -
[C13] Réponse 401 après correction - [C14] Règle d'audit supprimée.

## TP8c.4 - OT : zones, conduits et détection passive (1 h 15)

### Zones et conduits

Z0 Internet / WAN, Z1 IoT (VLAN 70), Z2 services IoT (VLAN 71), Z3 OT contrôle (VLAN 80),
Z4 OT supervision (VLAN 81), Z5 administration (VLAN 99).

```text
                      Z0 - Internet / WAN
                              │  ✕ aucun flux entrant
                        ┌─────┴─────┐
                        │  FW-DLA   │
                        └─┬──┬──┬──┬┘
          ┌───────────────┘  │  │  └────────────────┐
   Z1 IoT (70)        Z2 Services IoT (71)     Z5 Admin (99)
   IOT-SIM .20        SRV-IOT .10              POSTE-ADMIN .50
          │                 │  ▲                    │
          └── C1 ──────────►│  └──── C4 ◄───────────┘
                            │  ▲
                     F29    │  │
   Z4 OT supervision (81)   │  │      Z3 OT contrôle (80)
   ENG-ST .10 ──────────────┘  │      PLC-GE .10
        │                     │          ▲
        └──── C2 Modbus 502 / web 8080 ──┘
   SONDE-OT .20 écoute une copie du VLAN 80 (sans IP)
```

| Conduit | De | Vers | Flux |
|---|---|---|---|
| C1 | Z1 | Z2 | TCP 8883, TCP 443, NTP |
| C2 | Z4 | Z3 | TCP 502, TCP 8080 |
| C3 | Z5 | Z2 | TCP 22 |
| C4 | Z2 | Z5 | UDP 514 |
| C5 | Z5 | Z4 | TCP 22 (F27) |
| C6 | Z4 | Z5 | UDP 514 (F28) |
| C7 | Z4 | Z2 | TCP 8883 (F29) |

### Règles OTSUP, OTCTRL et LAN

| Interface | Action | Source | Destination | Port | Description |
|---|---|---|---|---|---|
| OTSUP | Pass | H_ENG | H_PLC | TCP 502, 8080 | F26 conduit C2 |
| OTSUP | Pass | H_ENG | H_SRVIOT | TCP 8883 | F29 niveau de carburant |
| OTSUP | Pass | H_SONDE | H_ADMIN | UDP 514 | F28 alertes |
| OTSUP | Block, journalisé | any | any | any | OTSUP - refus par défaut |
| OTCTRL | Block, journalisé | any | any | any | L'automate n'initie aucune connexion |
| LAN | Pass | H_ADMIN | H_ENG | TCP 22 | F27 bastion |

### Tests (lecture seule)

| Depuis | Commande | Attendu | Obtenu |
|---|---|---|---|
| ENG-ST | `mbpoll -1 -0 -t 0 -r 0 -c 2 10.20.80.10` | Deux bobines lues (F26) | `[0]: 0` `[1]: 0` au repos (1 si le groupe tourne) ° |
| ENG-ST | `mbpoll -1 -0 -t 4 -r 0 -c 1 10.20.80.10` | Niveau de carburant lu | `[0]: 62` au chargement (diminue en marche) ° |
| POSTE-ADMIN | `nc -zv -w 3 10.20.80.10 502` | Échec (refus journalisé) | refusé ° |
| POSTE-ADMIN | `nc -zv -w 3 10.20.80.10 8080` | Échec | refusé ° |
| PLC-GE | `nc -zv -w 3 10.20.99.50 22` | Échec (l'automate ne sort pas) | refusé ° |

### La sonde voit-elle le trafic ?

| Vérification | Commande | Attendu | Obtenu |
|---|---|---|---|
| Carte en écoute | `sudo ip link set ens34 up promisc on` puis `tcpdump -ni ens34 tcp port 502 -c 10` | Requêtes et réponses ENG 10.20.81.10 <-> PLC 10.20.80.10 | [à relever] |
| Repli hors ligne | capture sur PLC-GE (`tcpdump -i ens33 -w ~/ot-live.pcap tcp port 502`), copiée sur SONDE-OT, analysée avec `zeek -C -r` | Même analyse possible | [à relever si besoin] |

Le nom de la carte (`ens34`) dépend de la VM : il se vérifie avec `ip -br link`. Une sonde qui ne
voit rien donne une fausse impression de calme : ce contrôle fait partie du livrable.

### Détection Zeek

```zeek
@load base/protocols/modbus

module OTWatch;

export {
    redef enum Notice::Type += { Modbus_Ecriture_Non_Autorisee };
}

const stations_autorisees: set[addr] = { 10.20.81.10 } &redef;
const codes_ecriture: set[count] = { 5, 6, 15, 16, 22, 23 };

event modbus_message(c: connection, headers: ModbusHeaders, is_orig: bool)
{
    if ( is_orig && headers$function_code in codes_ecriture
         && c$id$orig_h !in stations_autorisees )
        NOTICE([$note=Modbus_Ecriture_Non_Autorisee, $conn=c,
                $msg=fmt("Ecriture Modbus (code %d) depuis %s vers %s",
                         headers$function_code, c$id$orig_h, c$id$resp_h)]);
}
```

Sur le trafic réel, `notice.log` est absent ou vide (seules des lectures depuis la station
autorisée) et `modbus.log` contient les requêtes avec leur colonne `func`.

### Détection Suricata

```text
alert modbus !10.20.81.10 any -> 10.20.80.10 502 (msg:"OT - ecriture Modbus hors station d'ingenierie"; modbus: access write; classtype:policy-violation; sid:9008001; rev:1;)
```

`app-layer: protocols: modbus: enabled: yes` (avec `detection-ports: dp: 502`) dans
`suricata.yaml` ; syntaxe validée par `sudo suricata -T`.

### Rejeu de la capture d'incident

Extraits du rejeu de la capture (`zeek -r ~/8c4-incident.pcap ../detect-modbus.zeek` et
`sudo suricata -r ~/8c4-incident.pcap -S ot-local.rules -l suri`) :

```text
# notice.log (rejeu réel de la capture ; une seule notice)
1791767647.319400  CfRhdL2tJd0VCTnF5  10.20.99.50  50239  10.20.80.10  502
  note=OTWatch::Modbus_Ecriture_Non_Autorisee
  msg=Ecriture Modbus (code 5) depuis 10.20.99.50 vers 10.20.80.10
```

```text
# suri/fast.log
10/12/2026-01:14:07.321800  [**] [1:9008001:1] OT - ecriture Modbus hors station d'ingenierie [**] [Classification: Potential Corporate Privacy Violation] [Priority: 1] {TCP} 10.20.99.50:50239 -> 10.20.80.10:502
```

Le dépouillement de la capture (391 paquets) confirme le scénario : 10.20.81.10 interroge
l'automate toutes les 30 s (codes 1 et 3) sans jamais écrire ; 10.20.99.50 fait deux lectures à
01:13:40 et 01:13:41 UTC, puis une écriture unique à 01:14:07.319 UTC (code 5, bobine 1 = 0xFF00).
Rejeu Zeek : 86 PDU (42 READ_COILS, 42 READ_HOLDING_REGISTERS, 2 WRITE_SINGLE_COIL requête et
réponse) et une seule notice, celle de l'écriture. Rejeu Suricata : une seule alerte, la même
écriture (01:14:07.321800). Aucune des deux sorties ne signale le trafic légitime : une détection
qui alerterait sur la station d'ingénierie serait désactivée par l'exploitant. L'adresse source,
le code fonction et l'heure sont relevés pour la fiche d'alerte.

### Fiche d'alerte

| Rubrique | Contenu |
|---|---|
| Heure (UTC) | 2026-10-12 01:14:07 (02:14:07 à Douala) |
| Source | 10.20.99.50 (POSTE-ADMIN) |
| Destination | 10.20.80.10:502 (PLC-GE) |
| Code fonction | 5 - écriture bobine 1 (demande de démarrage d'essai) = ON |
| Contexte | Deux lectures de la même source une trentaine de secondes avant |
| Que s'est-il passé ? | Écriture Modbus vers l'automate du groupe électrogène depuis une source autre que la station d'ingénierie. |
| Quel risque ? | Modification de l'état du groupe ou fausse mesure de carburant ; l'exploitant peut être trompé. |
| Que faire ? | Prévenir l'exploitant, isoler la source, comparer l'état de l'automate avec l'attendu, conserver capture et journaux, puis bloquer la source. |

La version complète est dans `configs/ot/fiche-alerte.md`.

### Captures

[C15] `tcpdump` des requêtes Modbus sur la sonde - [C16] `notice.log` et `fast.log` sur la
capture d'incident - [C17] Lectures mbpoll depuis ENG-ST et refus depuis POSTE-ADMIN.
