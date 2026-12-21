# TP8c.1 - Configuration OPNsense (FW-DLA)

## Interfaces (Interfaces > Assignments)

| Interface OPNsense | Segment VMware | Adresse IPv4 | Rôle |
|---|---|---|---|
| LAN | VMnet2 (host-only, VLAN 99) | 10.20.99.1/24 | Administration de l'agence |
| IOT | LS-IOT (VLAN 70) | 10.20.70.1/24 | Objets connectés (caméra, sondes) |
| SRVIOT | LS-SRVIOT (VLAN 71) | 10.20.71.1/24 | Broker, Node-RED, enregistreur |
| OTCTRL | LS-OTCTRL (VLAN 80) | 10.20.80.1/24 | Automate du groupe électrogène |
| OTSUP | LS-OTSUP (VLAN 81) | 10.20.81.1/24 | Station d'ingénierie, sonde OT |
| WAN | NAT VMware | DHCP | Préparation uniquement |

Chaque interface est activée avec une IPv4 statique. Le réseau d'administration est un réseau
host-only (DHCP VMware désactivé, carte de l'hôte en 10.20.99.2) : l'interface web
d'OPNsense s'ouvre depuis le PC hôte sur https://10.20.99.1.

## Alias (Firewall > Aliases)

| Alias | Type | Contenu |
|---|---|---|
| NET_IOT | Network(s) | 10.20.70.0/24 |
| H_SRVIOT | Host(s) | 10.20.71.10 |
| H_ADMIN | Host(s) | 10.20.99.50 |
| P_IOT_MONTANT | Port(s) | 8883, 443 |

## Règles de pare-feu

OPNsense applique les règles à l'entrée de l'interface qui reçoit le paquet, de haut en bas :
la première règle qui correspond l'emporte.

### Interface IOT

| # | Action | Source | Destination | Port | Description |
|---|---|---|---|---|---|
| 1 | Pass | NET_IOT | H_SRVIOT | TCP P_IOT_MONTANT | F20 MQTT TLS et F22 mises à jour |
| 2 | Pass | NET_IOT | IOT address | UDP 123 | F23 NTP |
| 3 | Block (journalisé) | any | any | any | IOT - refus par défaut |

### Interface SRVIOT

| # | Action | Source | Destination | Port | Description |
|---|---|---|---|---|---|
| 1 | Pass | H_SRVIOT | NET_IOT | TCP 8554 | F21 enregistreur vers caméras (RTSP labo) |
| 2 | Pass | H_SRVIOT | H_ADMIN | UDP 514 | F24 syslog (collecteur de test) |
| 3 | Block (journalisé) | any | any | any | SRVIOT - refus par défaut |

### Interface LAN

| # | Action | Source | Destination | Port | Description |
|---|---|---|---|---|---|
| 1 | Pass | H_ADMIN | H_SRVIOT | TCP 22 | F25 administration |

Après l'ajout de F25, les règles par défaut « LAN vers tout » (IPv4 et IPv6) sont désactivées.
La règle anti-verrouillage, qui garde l'accès à l'interface web depuis LAN, reste en place.

## Réglages complémentaires

- NTP actif sur l'interface IOT (Services > Network Time > General).
- Firewall > NAT > Port Forward : liste vide (aucune redirection).
- Firewall > Settings > Advanced : journalisation des règles de refus par défaut activée.

## Vérification de la configuration

```text
Firewall > Rules > IOT     : 3 règles (2 pass, 1 block log)
Firewall > Rules > SRVIOT  : 3 règles (2 pass, 1 block log)
Firewall > Rules > LAN     : F25 + anti-lockout, règles « LAN vers tout » désactivées
Firewall > NAT > Port Forward : aucune entrée
Services > Network Time  : interface IOT cochée
```
