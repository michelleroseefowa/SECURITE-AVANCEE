# TP8c.4 - Conduits OT sur OPNsense (FW-DLA)

## Alias

| Alias | Type | Contenu |
|---|---|---|
| H_PLC | Host(s) | 10.20.80.10 |
| H_ENG | Host(s) | 10.20.81.10 |
| H_SONDE | Host(s) | 10.20.81.20 |

NET_IOT, H_SRVIOT et H_ADMIN du TP8c.1 restent utilisés.

## Règles

### Interface OTSUP

| # | Action | Source | Destination | Port | Description |
|---|---|---|---|---|---|
| 1 | Pass | H_ENG | H_PLC | TCP 502, 8080 | F26 Modbus et interface web de l'automate (conduit C2) |
| 2 | Pass | H_ENG | H_SRVIOT | TCP 8883 | F29 copie du niveau de carburant |
| 3 | Pass | H_SONDE | H_ADMIN | UDP 514 | F28 alertes de détection (collecteur de test) |
| 4 | Block (journalisé) | any | any | any | OTSUP - refus par défaut |

### Interface OTCTRL

| # | Action | Source | Destination | Port | Description |
|---|---|---|---|---|---|
| 1 | Block (journalisé) | any | any | any | OTCTRL - l'automate n'initie aucune connexion |

L'automate ne fait que répondre : le pare-feu, qui suit l'état des connexions, laisse passer ses
réponses sans règle de passage sur OTCTRL.

### Interface LAN

| # | Action | Source | Destination | Port | Description |
|---|---|---|---|---|---|
| 2 | Pass | H_ADMIN | H_ENG | TCP 22 | F27 administration (le bastion au siège) |

(F25, H_ADMIN vers H_SRVIOT en TCP 22, reste en place depuis le TP8c.1.)

## Vérification

```text
Firewall > Rules > OTSUP   : F26, F29, F28 + refus par défaut journalisé
Firewall > Rules > OTCTRL  : refus par défaut journalisé uniquement
Firewall > Rules > LAN     : F25 (SRV-IoT) et F27 (ENG-ST)
```
