# Oxidized - sauvegarde, versionnement et detection (TP13.1)

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise a jour : 02/01/2027.

## Ce que fait Oxidized

Oxidized se connecte en SSH a chaque equipement (`interval: 3600`), recupere la
configuration (`show running-config` sur IOS, `show configuration commands` sur VyOS),
la stocke dans le depot Git `/home/oxidized/configs.git`. Chaque nouvelle configuration
devient un commit. Le crochet `post_store` envoie un message syslog au SIEM
(`10.10.99.30:514`) a chaque changement.

## Fichiers

| Fichier | Role |
|---|---|
| `config` | Configuration Oxidized (sans mot de passe en clair) |
| `router.db` | Une ligne par equipement au format `adresse:modele` (`ios` ou `vyos`) |
| `etape1-comptes-equipements.md` | Compte `oxidized` en lecture seule sur les routeurs |

## Installation sur le serveur

```bash
# 1. Config et liste des equipements
mkdir -p ~/.config/oxidized
cp config ~/.config/oxidized/config
cp router.db ~/.config/oxidized/router.db
# mot de passe : variable d'environnement OXIDIZED_PASSWORD, jamais dans le fichier

# 2. Premier passage
oxidized --no-daemon
git -C /home/oxidized/configs.git log --oneline

# 3. Test de modification manuelle
#    sur un routeur : ajouter une ligne puis sauvegarder
#    forcer une collecte : oxidized --no-daemon
git -C /home/oxidized/configs.git log --oneline -3
git -C /home/oxidized/configs.git show HEAD     # difference lisible

# 4. Restauration de la version precedente
git -C /home/oxidized/configs.git log --oneline -3
git -C /home/oxidized/configs.git revert --no-edit <hash-de-la-modification>
oxidized --no-daemon       # la collecte suivante confirme le retour a l'etat d'origine
```

## Detection et alerte

- Le crochet `alerte_siem` envoie `Configuration modifiee : <noeud>` au SIEM ;
  la regle Wazuh `100400` (niveau 7, moyenne) s'applique.
- Variante TP13.1 etape 3 : le script `../surveillance/verifier-derive.sh` compare
  l'heure du changement aux fenetres declarees (`fenetres-changement.csv`) et ajoute
  `HORS FENETRE` hors fenetre. La regle Wazuh `100401` (niveau 12, elevee) s'applique
  alors. Les deux messages commencent par `Configuration modifiee`.

## Comportement attendu (verifications du TP13.1)

1. `git log` montre une premiere version de chaque configuration, puis la version avec la
   modification manuelle.
2. `git show` affiche une difference lisible (ligne ajoutee).
3. Wazuh affiche l'alerte de la regle 100400 (ou 100401 hors fenetre).
4. Apres restauration, la collecte suivante revient a l'etat d'origine (nouveau commit ou
   etat identique a l'original verifie par `git diff`).

## Comptes equipements

Voir `etape1-comptes-equipements.md` : compte `oxidized` en lecture seule, autorise
uniquement depuis l'adresse du serveur Oxidized, option `ios_rbac: true` pour IOS.
