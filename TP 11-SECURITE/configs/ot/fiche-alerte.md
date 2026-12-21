# Fiche d'alerte OT

| Rubrique | Contenu |
|---|---|
| N° d'alerte | OT-2026-10-12-01 |
| Heure (UTC) | 2026-10-12 01:14:07 (02:14:07 à Douala, UTC+1) |
| Source | 10.20.99.50 (POSTE-ADMIN) |
| Destination | 10.20.80.10:502 (PLC-GE, Modbus/TCP) |
| Code fonction | 5 - écriture d'une bobine |
| Détail | Bobine 1 (demande de démarrage d'essai) = 0xFF00 (ON) |
| Contexte | Deux lectures (codes 1 et 3) depuis la même source à 01:13:40 et 01:13:41 UTC, une trentaine de secondes avant l'écriture |
| Détecté par | Zeek (notice.log) et Suricata (fast.log) |

## Que s'est-il passé ?

Une requête d'écriture Modbus a été envoyée à l'automate du groupe électrogène depuis une adresse
autre que la station d'ingénierie (10.20.81.10), seule source autorisée par le conduit C2. Elle
force la bobine 1, qui demande un démarrage d'essai du groupe.

## Quel risque ?

L'automate commande le groupe électrogène : une écriture non prévue peut modifier son état
(démarrage, arrêt, niveau de carburant affiché) et tromper l'exploitant. Pendant l'incident, la
disponibilité du groupe et la fiabilité des mesures sont en jeu ; si la source est compromise,
elle peut répéter les écritures.

## Que faire ?

1. Ne pas couper l'automate en production ; prévenir l'exploitant du groupe.
2. Identifier la source de l'écriture (poste, compte) et l'isoler du réseau.
3. Comparer l'état de l'automate avec celui attendu par l'exploitant avant de reprendre.
4. Conserver la capture et les journaux (preuve), puis bloquer la source sur le pare-feu.
5. Relever l'adresse source, le code fonction et l'heure : ce sont les trois informations
   nécessaires pour décider d'arrêter ou non le groupe.
