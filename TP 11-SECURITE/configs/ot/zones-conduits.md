# Zones et conduits de l'agence de Douala (IEC 62443)

## Zones

| Zone | VLAN | Réseau | Équipements |
|---|---|---|---|
| Z0 - Internet / WAN | - | NAT VMware | - |
| Z1 - IoT | 70 | 10.20.70.0/24 | IOT-SIM (caméra, sondes) |
| Z2 - Services IoT | 71 | 10.20.71.0/24 | SRV-IOT (broker, Node-RED, NVR) |
| Z3 - OT contrôle | 80 | 10.20.80.0/24 | PLC-GE (automate du groupe électrogène) |
| Z4 - OT supervision | 81 | 10.20.81.0/24 | ENG-ST, SONDE-OT |
| Z5 - Administration | 99 | 10.20.99.0/24 | POSTE-ADMIN |

```text
                         Internet / WAN
                              │  ✕ aucun flux entrant
                        ┌─────┴─────┐
                        │  FW-DLA   │
                        │ OPNsense  │
                        └─┬──┬──┬──┬┘
          ┌───────────────┘  │  │  └────────────────┐
   Z1 IoT (70)        Z2 Services IoT (71)      Z5 Admin (99)
   IOT-SIM .20        SRV-IOT .10              POSTE-ADMIN .50
          │                 │  ▲                    │
          └── C1 ──────────►│  └──── C4 ◄───────────┘
                            │  ▲
                     F29    │  │
   Z4 OT supervision (81)   │  │      Z3 OT contrôle (80)
   ENG-ST .10  SONDE-OT .20─┘  │      PLC-GE .10
        │                     │          ▲
        └────── C2 Modbus 502 / web 8080 ─┘
                  (la sonde écoute une copie du VLAN 80, sans IP)
```

## Conduits

| Conduit | De | Vers | Flux autorisés | Justification |
|---|---|---|---|---|
| C1 | Z1 | Z2 | TCP 8883 (MQTT TLS), TCP 443 (mises à jour), UDP 123 vers le pare-feu | un objet publie ses mesures et se met à jour, rien de plus |
| C2 | Z4 | Z3 | TCP 502 (Modbus), TCP 8080 (interface web de l'automate) | la station d'ingénierie pilote l'automate |
| C3 | Z5 | Z2 | TCP 22 | administration du broker et de l'enregistreur |
| C4 | Z2 | Z5 | UDP 514 | journaux vers le collecteur de test |
| C5 (TP8c.4) | Z5 | Z4 | TCP 22 | bastion d'administration vers la station d'ingénierie |
| C6 (TP8c.4) | Z4 | Z5 | UDP 514 | alertes de la sonde OT vers le collecteur |
| C7 (TP8c.4) | Z4 | Z2 | TCP 8883 | F29 : copie du niveau de carburant vers le broker |

Principes : Z3 n'initie aucune connexion (l'automate ne fait que répondre) ; Z0 n'a aucun flux
entrant ; toute interface sans règle de passage refuse le trafic et journalise ses refus.
