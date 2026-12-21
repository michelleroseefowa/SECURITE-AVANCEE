# Zones, conduits et matrice de flux - agence de Douala

Document de production, aligné sur IEC 62443 et sur ce qui est réellement configuré dans
`../../configs/pare-feu/`. Rendu de référence : `../LIVRABLE.md`.

## 1. Zones et niveau cible

Le niveau cible (SL-T) est le niveau de sécurité visé pour la zone, décidé par le RSSI après
évaluation du risque. Les niveaux atteints (SL-A) restent à mesurer.

| Zone | VLAN | Réseau | Niveau Purdue | SL-T | Justification |
|---|---|---|---|---|---|
| Z0 - Internet / WAN | - | NAT | 5 | 0 | Zone non fiable, aucun flux entrant |
| Z1 - IoT | 70 | 10.20.70.0/24 | 1-2 | 1 | Objets peu critiques mais compromettables, isolés |
| Z2 - Services IoT | 71 | 10.20.71.0/24 | 3,5 | 2 | Concentre le broker, l'enregistreur et les journaux |
| Z3 - OT contrôle | 80 | 10.20.80.0/24 | 2 | 3 | Agit sur le physique (groupe électrogène) |
| Z4 - OT supervision | 81 | 10.20.81.0/24 | 3 | 3 | Station d'ingénierie : accès privilégié aux automates |
| Z5 - Administration | 99 | 10.20.99.0/24 | 4 | 3 | Postes et comptes à hauts privilèges |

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

Aucun flux direct entre l'entreprise (Z5) et l'OT (Z3, Z4) : l'administration passe par des conduits
explicites et le contrôle n'initie jamais de connexion. Aucune redirection de port n'existe.

## 2. Conduits

| Conduit | De | Vers | Contenu | Règle pare-feu |
|---|---|---|---|---|
| C1 | Z1 | Z2 (et retour RTSP) | MQTT TLS, mises à jour, NTP, enregistreur vers caméras | IOT + SRVIOT du TP8c.1 |
| C2 | Z4 | Z3 | Modbus 502, interface web 8080 | OTSUP : H_ENG vers H_PLC |
| C3 | Z5 | Z2 | SSH d'administration | LAN : H_ADMIN vers H_SRVIOT |
| C4 | Z2 | Z5 | Journaux syslog | SRVIOT : H_SRVIOT vers H_ADMIN |
| C5 | Z5 | Z4 | SSH vers la station d'ingénierie | LAN : H_ADMIN vers H_ENG |
| C6 | Z4 | Z5 | Alertes de la sonde OT | OTSUP : H_SONDE vers H_ADMIN |
| C7 | Z4 | Z2 | Copie du niveau de carburant | OTSUP : H_ENG vers H_SRVIOT |

## 3. Matrice de flux F20 à F29

| Flux | Source | Destination | Port | Conduit | État configuré |
|---|---|---|---|---|---|
| F20 | IOT-SIM | SRV-IOT | TCP 8883 (MQTT TLS) | C1 | Pass NET_IOT -> H_SRVIOT (P_IOT_MONTANT) |
| F21 | SRV-IOT | IOT-SIM | TCP 8554 (RTSP) | C1 | Pass H_SRVIOT -> NET_IOT 8554 |
| F22 | IOT-SIM | SRV-IOT | TCP 443 (mises à jour) | C1 | Pass NET_IOT -> H_SRVIOT (P_IOT_MONTANT) |
| F23 | IOT-SIM | FW-DLA | UDP 123 (NTP) | C1 | Pass NET_IOT -> IOT address |
| F24 | SRV-IOT | POSTE-ADMIN | UDP 514 (syslog) | C4 | Pass H_SRVIOT -> H_ADMIN |
| F25 | POSTE-ADMIN | SRV-IOT | TCP 22 (SSH) | C3 | Pass H_ADMIN -> H_SRVIOT |
| F26 | ENG-ST | PLC-GE | TCP 502, 8080 | C2 | Pass H_ENG -> H_PLC |
| F27 | POSTE-ADMIN | ENG-ST | TCP 22 (SSH) | C5 | Pass H_ADMIN -> H_ENG |
| F28 | SONDE-OT | POSTE-ADMIN | UDP 514 (alertes) | C6 | Pass H_SONDE -> H_ADMIN |
| F29 | ENG-ST | SRV-IOT | TCP 8883 (carburant) | C7 | Pass H_ENG -> H_SRVIOT |

Tous les autres flux sont refusés et journalisés par la règle de refus par défaut de chaque
interface. Les réponses de l'automate (Z3) passent par le suivi d'état, sans règle sur OTCTRL.
