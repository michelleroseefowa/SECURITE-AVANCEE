# Configuration du broker MQTT de Douala

Fichiers sources dans `../../configs/mqtt/`. Le fichier de mots de passe n'est jamais versionné.

## 1. `/etc/mosquitto/conf.d/camtrust.conf`

```conf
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

Le port 8883 sert aux objets, en TLS 1.2 minimum. Le port 1883 n'écoute que sur la boucle locale
pour Node-RED, et reste soumis aux comptes et aux ACL.

## 2. `/etc/mosquitto/acl`

```text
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

Chaque sonde écrit un seul sujet et ne lit rien. Node-RED lit l'arbre de l'agence et n'écrit rien.
Un compte absent du fichier n'a aucun droit.

## 3. Ajouter une nouvelle sonde (procédure, dix lignes)

```bash
sudo mosquitto_passwd /etc/mosquitto/passwd sonde-nouvelle
sudo nano /etc/mosquitto/acl
#   user sonde-nouvelle
#   topic write camtrust/douala/salle-serveurs/humidite
sudo systemctl reload mosquitto
# Sur la sonde : copier ca.crt dans /etc/iot-sim/ et ajouter au fichier /etc/hosts :
#   10.20.71.10 mqtt.dla.camtrust.lab
mosquitto_pub -h mqtt.dla.camtrust.lab -p 8883 --cafile /etc/iot-sim/ca.crt \
  -u sonde-nouvelle -P '<mot de passe>' -t camtrust/douala/salle-serveurs/humidite -m test
# Contrôle : mosquitto_sub -h 127.0.0.1 -p 1883 -u nodered -P '<mot de passe>' -t 'camtrust/douala/#' -v
```

Ne jamais utiliser `-c` sur `mosquitto_passwd` après la création du fichier : l'option écrase les
comptes existants.
