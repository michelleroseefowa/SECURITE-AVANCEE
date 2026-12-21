#!/bin/bash
# Sonde d'ouverture de porte - IOT-SIM
# Usage : PW_SONDE_PORTE='<mdp>' ./sonde-porte.sh [fermee|ouverte]
# Publie l'état (fermee par défaut) toutes les 10 s.
O="-h mqtt.dla.camtrust.lab -p 8883 --cafile /etc/iot-sim/ca.crt"
ETAT="${1:-fermee}"
while true; do
  mosquitto_pub $O -u sonde-porte -P "$PW_SONDE_PORTE" \
    -t camtrust/douala/salle-serveurs/porte -m "$ETAT"
  sleep 10
done
