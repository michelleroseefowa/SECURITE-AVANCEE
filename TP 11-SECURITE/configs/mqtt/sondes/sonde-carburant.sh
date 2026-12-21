#!/bin/bash
# Sonde de niveau de carburant du groupe électrogène - IOT-SIM
# Le mot de passe vient d'une variable d'environnement, jamais du script.
O="-h mqtt.dla.camtrust.lab -p 8883 --cafile /etc/iot-sim/ca.crt"
while true; do
  N=$(awk -v s=$RANDOM 'BEGIN{srand(s); printf "%d", 40+int(rand()*50)}')
  mosquitto_pub $O -u sonde-carburant -P "$PW_SONDE_CARBURANT" \
    -t camtrust/douala/groupe/carburant -m "$N"
  sleep 30
done
