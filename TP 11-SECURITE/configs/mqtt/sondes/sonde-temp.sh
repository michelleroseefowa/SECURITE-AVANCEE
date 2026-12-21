#!/bin/bash
# Sonde de température de la salle serveurs - IOT-SIM
# Le mot de passe vient d'une variable d'environnement, jamais du script.
O="-h mqtt.dla.camtrust.lab -p 8883 --cafile /etc/iot-sim/ca.crt"
while true; do
  T=$(awk -v s=$RANDOM 'BEGIN{srand(s); printf "%.1f", 23+rand()*4}')
  mosquitto_pub $O -u sonde-temp -P "$PW_SONDE_TEMP" \
    -t camtrust/douala/salle-serveurs/temperature -m "$T"
  sleep 10
done
