#!/bin/bash
# Detecte une modification de configuration hors fenetre planifiee (variante TP13.1).
# Envoie un message syslog au SIEM Wazuh (10.10.99.30:514) sur le modele du crochet
# Oxidized de l'enonce : "Configuration modifiee : <noeud>".
# Regle 100400 par defaut (moyenne) ; regle 100401 (elevee) si HORS FENETRE.
set -u

DEPOT="${DEPOT_CONFIGS:-/home/oxidized/configs.git}"
FENETRES="${FENETRES_CHANGEMENT:-/etc/oxidized/fenetres-changement.csv}"
SIEM="${SIEM_SERVER:-10.10.99.30}"
NB=0

while IFS= read -r ligne; do
  [ -z "$ligne" ] && continue
  hash="$(echo "$ligne" | awk '{print $1}')"
  date_commit="$(git -C "$DEPOT" show -s --format=%ct "$hash")"
  fichier="$(git -C "$DEPOT" show --name-only --format= "$hash" | grep -E '\.cfg$|\.set$' | head -n 1)"
  [ -z "$fichier" ] && continue
  routeur="$(basename "$fichier" .cfg)"
  routeur="${routeur%.set}"
  routeur="$(echo "$routeur" | sed -E 's/-[0-9]{8}-[0-9]{6}$//')"

  dans_fenetre=0
  ticket="-"
  while IFS=, read -r motif debut fin tk; do
    [ "$motif" = "motif" ] && continue
    [ -z "$motif" ] && continue
    if [[ "$routeur" == $motif ]]; then
      d="$(date -d "$debut" +%s 2>/dev/null || echo 0)"
      f="$(date -d "$fin" +%s 2>/dev/null || echo 0)"
      if [ "$date_commit" -ge "$d" ] && [ "$date_commit" -le "$f" ]; then
        dans_fenetre=1
        ticket="$tk"
        break
      fi
    fi
  done < "$FENETRES"

  NB=$((NB + 1))
  if [ "$dans_fenetre" -eq 1 ]; then
    logger -n "$SIEM" -P 514 -d -t oxidized \
      "Configuration modifiee : $routeur commit=$hash fenetre=oui ticket=$ticket"
  else
    logger -n "$SIEM" -P 514 -d -t oxidized \
      "Configuration modifiee : $routeur commit=$hash HORS FENETRE date=$(date -d "@$date_commit" -Iseconds)"
  fi
done < <(git -C "$DEPOT" log --since="2 hours ago" --format="%H" -- '*.cfg' '*.set')

if [ "$NB" -eq 0 ]; then
  echo "aucune modification de configuration dans les 2 dernieres heures"
fi
exit 0
