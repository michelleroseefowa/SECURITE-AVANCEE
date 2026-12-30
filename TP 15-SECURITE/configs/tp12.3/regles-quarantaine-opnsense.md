# TP15.3 - Reseau de quarantaine OPNsense

Objectif : un reseau `QUARANTAINE` (10.30.250.0/24) porte par l'interface e2 (OPT1) de
FW-OPNSENSE. Seuls la console de l'EDR et le serveur de collecte sont joignables. Tout le
reste est refuse et journalise.

## Parametres du lab TP15

| Parametre | Valeur |
|---|---|
| Interface | e2 (OPT1), reseau bridge `QUARANTAINE` de PNETLab |
| Passerelle QUARANTAINE | 10.30.250.1/24 |
| Console EDR | `10.30.10.30` (THEHIVE) |
| Serveur de collecte | `10.30.10.10` (SIEM-WAZUH) et `10.30.10.32` (VELOCIRAPTOR) |
| Poste de test | PC-QUARANTAINE, 10.30.250.50 |

## Creation

1. Interfaces > Assignments : assigner e2 en OPT1, description `QUAR`.
2. Interfaces > OPT1 : activer, IPv4 statique `10.30.250.1/24`.
3. Services > DHCPv4 > QUAR : plage `10.30.250.50` a `10.30.250.100`.
4. Firewall > Aliases : `H_EDR` = `10.30.10.30`, `H_COLLECTE` = `10.30.10.10`, `H_VELO` = `10.30.10.32`, `NET_QUAR` = `10.30.250.0/24`.

## Regles de l'interface QUAR (dans cet ordre)

| Action | Source | Destination | Port | Description |
|---|---|---|---|---|
| Pass | NET_QUAR | H_EDR | TCP 443, 8443 | Console EDR |
| Pass | NET_QUAR | H_COLLECTE | TCP 22, 443, 5044, 1514, 1515 | Collecte des artéfacts (Wazuh) |
| Pass | NET_QUAR | H_VELO | TCP 22, 8000, 8889 | Collecte Velociraptor |
| Pass | NET_QUAR | QUARANTAINE address | UDP 67, 68 | DHCP |
| Block, log | any | any | any | QUARANTAINE - refus par defaut |

Important : aucune regle « LAN vers tout » ne doit s'appliquer a ce VLAN. Desactiver toute
regle generale qui autoriserait QUARANTAINE a sortir.

## Verification depuis le poste de test

```bash
# doit reussir
nc -zv -w 3 EDR_IP 443
nc -zv -w 3 COLLECTE_IP 22
# doit echouer et apparaitre dans Firewall > Log Files > Live View
nc -zv -w 3 1.1.1.1 443
nc -zv -w 3 10.30.10.10 445
ping -c 2 10.30.250.1
```

Preuve attendue : capture des regles, capture des refus journalises, test du poste de test.

## Retour arriere

Supprimer les regles, desassigner le VLAN, le supprimer dans Interfaces > Other Types > VLAN.
