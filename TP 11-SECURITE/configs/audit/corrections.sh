#!/bin/bash
# Corrections appliquées après l'audit (intervention distincte, accord de l'exploitant).
# À exécuter sur IOT-SIM. Copie de travail : les commandes réellement passées sont
# recopiées dans le rapport avec leur sortie.

## 1. Telnet : identifier, arrêter et désactiver le service
sudo ss -tlnp | grep ':23 '
# L'unité affichée dépend du paquet installé (telnet.socket, inetd, ...) :
sudo systemctl disable --now telnet.socket      # adapter à l'unité trouvée
sudo passwd admin                              # nouveau mot de passe unique

## 2. Interface web : remplacer le mot de passe d'usine
sudo htpasswd /etc/nginx/.htpasswd admin

## 3. MediaMTX : couper les services inutiles, restreindre la lecture
# Éditer /opt/mediamtx/mediamtx.yml (extrait dans mediamtx.yml.extrait) :
#   rtmp: no / hls: no / webrtc: no / srt: no
#   authInternalUsers : publication locale, lecture nvr depuis 10.20.71.10
sudo pkill -f mediamtx
cd /opt/mediamtx && ./mediamtx &
# relancer la diffusion de test :
ffmpeg -re -f lavfi -i testsrc=size=640x360:rate=10 -c:v libx264 -preset ultrafast \
  -tune zerolatency -f rtsp rtsp://127.0.0.1:8554/cam1 &

## 4. Enregistreur : relancer avec le compte nvr
# Sur SRV-IOT :
# ffmpeg -rtsp_transport tcp -i rtsp://nvr:<mot de passe>@10.20.70.20:8554/cam1 \
#   -c copy -f segment -segment_time 60 -reset_timestamps 1 /srv/nvr/cam1-%03d.mp4 &

## 5. Vérification : la lecture sans identifiant doit maintenant répondre 401
# curl -s -i --rtsp-request DESCRIBE rtsp://10.20.70.20:8554/cam1 | head -n 5
