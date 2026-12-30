# Chapitre 15 - Reponse a incident et forensique reseau

TP 15 - CamTrust Bank, agence de Garoua : rançongiciel un vendredi de paie. Cellule de crise,
enquete technique (TheHive, SIEM, Arkime, Velociraptor), confinement et restauration
(OPNsense, rotation des secrets, controle d'integrite).

Auteure : FOWA NJAMI MICHELLE ROSEE.

Depot GitHub : https://github.com/michelleroseefowa/SECURITE-AVANCEE
Dossier du TP : https://github.com/michelleroseefowa/SECURITE-AVANCEE/tree/main/TP%2015-SECURITE
Rapport : [`livrable/LIVRABLE.docx`](livrable/LIVRABLE.docx) (aussi en `.md`).

## Etat du TP (mise a jour 30/12/2026)

| Element | Ou le trouver | Statut |
|---|---|---|
| TP15.1 - Main courante, messages, documents manquants | `livrable/LIVRABLE.md` | fait |
| Production - Rapport d'incident et retour d'experience | `livrable/production/RAPPORT-INCIDENT.md` | fait |
| Lab PNETLab `TP15` - topologie physique | `lab/TOPOLOGIE-TP15.md` + `lab/topologie-tp15.png` | fait (10 noeuds, 3 reseaux, liens poses) |
| Configuration des machines (IP, services, agents) | `configs/machines/CONFIGS-MACHINES.md` | commandes pretes, a executer dans le lab |
| TP15.2 - Enquete technique (TheHive, SIEM, Arkime, Velociraptor) | `livrable/LIVRABLE.md` | a completer avec les traces du formateur |
| TP15.3 - Regles de quarantaine OPNsense | `configs/tp12.3/regles-quarantaine-opnsense.md` | procedure prete, a appliquer dans le lab |
| TP15.3 - Secrets et rotation | `configs/tp12.3/rotation-secrets.md` | procedure prete |
| TP15.3 - Restauration, empreintes, FIM, RPO | `configs/tp12.3/restauration-verification.md` | procedure prete |
| Outil de conversion Markdown vers Word | `tools/md2docx.py` | fait |

## Avancement (30/12/2026) - environ 50 %

| Partie | Poids | Fait | Reste |
|---|---|---|---|
| TP15.1 - Cellule de crise, messages, documents manquants | 25 % | fait | - |
| Rapport de production (REX) | 15 % | fait | - |
| Lab PNETLab TP15 - topologie, schema, plan d'adressage | 20 % | fait | - |
| Configuration des machines (IP, services, agents) | 15 % | commandes pretes | executer et capturer |
| TP15.2 - Enquete technique (traces formateur, captures) | 15 % | cadre pret | traces et captures C06, C07, C13 a C18 |
| TP15.3 - Confinement et restauration (preuves) | 10 % | procedures pretes | executer et capturer C02 a C05, C08 a C12, C19 a C22 |

Liste des captures a faire soi-meme : `lab/CAPTURES-A-FAIRE.md` (22 captures, une par
verification, classees par partie, avec machine, action, ce que la capture doit montrer).

## Le lab PNETLab

- Adresse : `http://172.23.102.138`, compte `admin` / `pnet`.
- Lab : `TP15` (cree par copie de `TP12`), session admin uniquement.
- Ouvrir : Workspace > `TP15.unl`, puis `/legacy/topology`.
- Topologie : FW-OPNSENSE (WAN Net, LAN 10.30.10.1, QUARANTAINE 10.30.250.1),
  LAN-GAROUA 10.30.10.0/24 (SIEM-WAZUH .10, FILE-SRV .20, THEHIVE .30, ARKIME .31,
  VELOCIRAPTOR .32, BACKUP-SRV .40, PC-GUICHET1 .50, PC-GUICHET2 .51),
  QUARANTAINE 10.30.250.0/24 (PC-QUARANTAINE .50).
- Detail, schema et etapes d'acces : `lab/TOPOLOGIE-TP15.md`.
- **Le lab reste prive** : seul `admin` peut l'ouvrir et l'editer. Le fichier `TP15.unl`
  n'est pas dans Git (`.gitignore` bloque `*.unl`, `*.pcap`, cles et sauvegardes).
  Le depot ne contient que des documents. Pour rendre aussi les documents prives, passer
  le depot en prive dans GitHub (Settings > General > Danger Zone > Change visibility > Private).

## Pour continuer avec une autre IA

1. Ouvrir `lab/TOPOLOGIE-TP15.md` : etat exact du lab, plan d'adressage, acces aux machines.
2. Ouvrir `configs/machines/CONFIGS-MACHINES.md` : commandes par machine.
3. Demarrer les VM dans PNETLab (bouton `START` ou clic droit > Start), puis executer les
   commandes, avec une capture par verification.
4. Completer `livrable/LIVRABLE.md` (TP15.2 et TP15.3) avec les traces et les captures.
5. Mettre a jour ce README et l'historique a chaque changement.
6. Regenerer les Word : `python "TP 15-SECURITE/tools/md2docx.py"`.

## Organisation du dossier

```
TP 15-SECURITE/
├── README.md                        <- ce fichier (etat et reprise)
├── .gitignore                       <- bloque le lab et les secrets
├── lab/
│   ├── TOPOLOGIE-TP15.md            <- topologie, plan d'adressage, acces
│   ├── CAPTURES-A-FAIRE.md          <- liste des 22 captures a produire
│   ├── topologie-tp15.png           <- schema physique
│   └── diagrammes.py                <- genere le schema
├── configs/
│   ├── machines/CONFIGS-MACHINES.md <- configuration par machine
│   └── tp12.3/                      <- quarantaine, secrets, restauration
├── livrable/
│   ├── LIVRABLE.md                  <- rapport (un seul fichier, 5 pages au plus)
│   └── production/
│       └── RAPPORT-INCIDENT.md      <- production TP15.1 : rapport complet et REX
└── tools/
    └── md2docx.py                   <- genere le .docx
```

## Consignes de rendu

- Un seul fichier PDF ou Word, 5 pages au plus, captures comprises, nom en en-tete.
- Une capture par verification demandee, recadree et legendee.
- Chaque partie du TP a son fichier de travail (TP15.1, TP15.2, TP15.3).

## Historique

- v0.1 - Dossier cree, TP15.1 redige, procedures TP15.3 preparees.
- v0.2 - Rapport de production ajoute, lien du depot GitHub dans le livrable et le README.
- v0.4 - Livrable renomme en TP15.1/15.2/15.3, liste des captures a faire, avancement.
