# Analyse de la capture 8c4-incident.pcap

Capture fournie par le formateur (banc de test du segment OT contrôle). Horodatages UTC ;
Douala est en UTC+1. Analyse faite hors ligne sur le fichier, sans le rejouer sur les VM.

## Chiffres

- 391 paquets, dont 86 PDU Modbus/TCP entre 10.20.81.10, 10.20.99.50 et 10.20.80.10:502.
- Fenêtre : 2026-10-12 01:10:00 à 01:19:30 UTC.

## Trafic légitime

- 10.20.81.10 (ENG-ST) interroge l'automate toutes les 30 s : code 1 (bobines 0-1) puis code 3
  (registre 0). Aucune écriture ne vient de cette station.

## Trafic non autorisé

| Heure UTC | Source | Code | Détail |
|---|---|---|---|
| 01:13:40.513 | 10.20.99.50 | 1 | lecture de 2 bobines |
| 01:13:41.208 | 10.20.99.50 | 3 | lecture du registre 0 |
| **01:14:07.319** | **10.20.99.50** | **5** | **écriture bobine 1 = 0xFF00 (ON : demande de démarrage d'essai)** |

Deux lectures précèdent l'écriture d'une trentaine de secondes : c'est une reconnaissance avant
l'action. L'écriture est unique dans la capture.

## Rejeu Zeek (hors ligne)

Commande : `zeek -C -r 8c4-incident.pcap detect-modbus.zeek` (image `zeek/zeek`).

- `modbus.log` : 86 PDU - 42 READ_COILS, 42 READ_HOLDING_REGISTERS, 2 WRITE_SINGLE_COIL
  (requête et réponse).
- `notice.log` : une seule notice :

```text
1791767647.319400  CfRhdL2tJd0VCTnF5  10.20.99.50  50239  10.20.80.10  502
  note=OTWatch::Modbus_Ecriture_Non_Autorisee
  msg=Ecriture Modbus (code 5) depuis 10.20.99.50 vers 10.20.80.10
```

- Aucune notice pour les lectures de 10.20.81.10.

Les sorties complètes sont dans `preuves/zeek/`.

## Rejeu Suricata (hors ligne)

Commande : `suricata -r 8c4-incident.pcap -S ot-local.rules -l suri`, analyseur Modbus activé.

```text
10/12/2026-01:14:07.321800  [**] [1:9008001:1] OT - ecriture Modbus hors station d'ingenierie [**] [Classification: Potential Corporate Privacy Violation] [Priority: 1] {TCP} 10.20.99.50:50239 -> 10.20.80.10:502
```

Une seule alerte, la même écriture que Zeek. Sortie complète dans `preuves/suricata/fast.log`.

## Conclusion

Sur cette capture, seule l'écriture du 01:14:07 (code 5) peut déclencher les deux règles de
détection : les lectures, même non autorisées, ne sont pas des écritures. La source, le code
fonction et l'heure sont les trois informations à reporter dans la fiche d'alerte.
