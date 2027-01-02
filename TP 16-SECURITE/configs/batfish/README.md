# Batfish - verifier les flux avant de deployer

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise a jour : 02/01/2027.

## Principe

Batfish lit les configurations sauvegardees (aucune connexion aux routeurs) et repond a
des questions : erreurs de configuration, references non definies, objets inutilises,
et surtout « un paquet peut-il aller de A vers B ? ». Un changement refuse par la
politique ne part pas en production : le hook `pre-push` (`configs/git-hooks/`) bloque
le push du depot de configurations.

## Fichiers

| Fichier | Role |
|---|---|
| `politiques/matrice-flux.json` | Politiques de flux interdits (traduction de la matrice M4) |
| `audit_flux.py` | Lance les controles structurels et les politiques de flux |
| `preparer_instantane.sh` | Construit un instantane Batfish depuis les sauvegardes Ansible/Oxidized |
| `snapshots/courant/` | Instantane pret pour Batfish (non versionne) |
| `resultats/` | Rapports JSON horodates (non versionnes) |

## Utilisation sur le serveur mutualise

```bash
# 1. Instantane a partir des sauvegardes (avant changement)
./preparer_instantane.sh avant

# 2. Verifier la politique
python audit_flux.py --snapshot snapshots/avant --host 172.23.102.138
# code 0 = conforme, code 1 = flux interdit ouvert, code 3 = lab non pret

# 3. Valider une politique sans Batfish (poste etudiant)
python audit_flux.py --dry-run

# 4. Apres deploiement Ansible : nouvel instantane et comparaison
./preparer_instantane.sh apres
python audit_flux.py --snapshot snapshots/apres --host 172.23.102.138
```

## Test de la porte de securite (C09, C10, C11)

1. Sur `R-GOU-C` ou `R-GOU-V`, creer volontairement une politique laissant passer
   `10.20.3.0/24` vers `10.20.1.0/24` (ou vers `10.255.0.0/24`), sauvegarder, preparer
   l'instantane `fautif`.
2. `python audit_flux.py --snapshot snapshots/fautif` doit renvoyer `ECHEC` sur
   `FLUX-03-GOU-DLA` (ou `FLUX-02`) et un code de sortie 1.
3. Le push est refuse par `pre-push`. Retirer la modification, relancer : `OK`.
4. Archiver la sortie et la capture C10.

## Limites a dire dans le rapport

- Batfish analyse les configurations, pas l'etat reel (routes dynamiques convergees,
  traductions NAT dynamiques). Le controle d'etat est fait par un test en lab.
- Les flux sont testes avec `applications` nommees (SSH, HTTP, etc.) ou `*` ; un service
  non standard doit etre ajoute a la main dans la politique.
- Le controle structurel `unusedStructures` peut signaler des objets herites du lab ;
  les accepter un par un avec un motif ecrit, pas en bloque.
- La politique `FLUX-03` globale (meme prefixe source/destination) n'est pas evaluable
  directement : elle est remplacee par des controles par paires d'agences.
