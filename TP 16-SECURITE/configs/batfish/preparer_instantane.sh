#!/bin/bash
# Prepare un instantane Batfish a partir des sauvegardes Ansible/Oxidized.
# Usage : ./preparer_instantane.sh [nom_instantane]
set -eu

ICI="$(cd "$(dirname "$0")" && pwd)"
NOM="${1:-courant}"
SAUVEGARDES="$ICI/../sauvegardes"
DEST="$ICI/snapshots/$NOM/configs"

rm -rf "$DEST"
mkdir -p "$DEST"

nb=0
for f in "$SAUVEGARDES"/*/*.cfg; do
  [ -f "$f" ] || continue
  # Ignorer les archives horodatees, garder la copie courante <routeur>.cfg
  base="$(basename "$f")"
  case "$base" in
    *-avant-*|*-[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]-*) continue ;;
  esac
  cp "$f" "$DEST/$base"
  nb=$((nb + 1))
done

# Fichier de roles Batfish : aucun equipement n'est un pare-feu dans cet instantane.
# (Cisco IOSv = routeur, VyOS = routeur a filtrage local ; le filtrage est analyse
#  par les questions reachability, pas comme noeud firewall dedie.)
{
  echo "node,role"
  for f in "$DEST"/*.cfg; do
    [ -f "$f" ] || continue
    r="$(basename "$f" .cfg)"
    case "$r" in
      *-V) echo "$r,router" ;;
      *)   echo "$r,router" ;;
    esac
  done
} > "$ICI/snapshots/$NOM/node_roles.txt"

# Fichier de topologie : cree vide, les routes sont deduites des configurations.
: > "$ICI/snapshots/$NOM/layers/if_absent.json" 2>/dev/null || true

echo "instantane $NOM pret : $nb configurations"
[ "$nb" -gt 0 ] || { echo "ERREUR : aucune sauvegarde dans $SAUVEGARDES" >&2; exit 1; }
