# TP16 - Manipulations a faire dans le lab (PNETLab)

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise a jour : 02/01/2027.

Ce fichier liste les manipulations a executer sur le serveur mutualise pour produire
les preuves du TP. Chaque etape correspond a une capture de `CAPTURES-A-FAIRE.md`.

## Avant de commencer

1. Demander au formateur l'adresse du serveur Oxidized et l'adresse de l'instance Batfish.
2. Le plan de Kribi est dans `lab/ACX401.1-M13-lab/plan-agence-kribi.txt` (deja reporte
   dans `infra-camtrust/host_vars/kribi.yml` et `group_vars/all.yml`) :
   - R-KRIBI : `10.40.99.1` (VLAN 99) ; guichets `10.40.20.0/24` (test `10.40.20.15`) ;
     back-office `10.40.10.0/24` (test `10.40.10.20`) ; WAN `203.0.113.42/29` ;
   - siege : NTP `10.10.99.20`, SIEM `10.10.99.30`, bastion `10.10.99.10`,
     core banking `10.10.100.15`, DNS `10.10.100.10-11`.
3. Allumer les routeurs du binome, le serveur Oxidized, le SIEM Wazuh et l'acces Batfish.

## TP13.1 - Oxidized, Git, SIEM (1 h)

1. **Compte oxidized sur les routeurs** : appliquer `configs/oxidized/etape1-comptes-equipements.md`.
   Verifier depuis le serveur Oxidized que `ssh oxidized@<routeur> "show running-config view full"`
   fonctionne, et que la modification est refusee. (C06 optionnel)
2. **Installer Oxidized** sur le serveur : copier `configs/oxidized/config` vers
   `~/.config/oxidized/config`, `configs/oxidized/router.db` vers `~/.config/oxidized/router.db`
   (remplacer ou completer avec les adresses des routeurs du binome), mettre le mot de
   passe dans une variable d'environnement. Lancer `oxidized --no-daemon`.
3. **Premier historique** : `git -C /home/oxidized/configs.git log --oneline` -> capture C01.
4. **Modification manuelle** : sur un routeur, ajouter une ligne benigne (ex. un `remark`
   dans une ACL) puis sauvegarder. Forcer une collecte (`oxidized --no-daemon`).
   `git log --oneline -3` et `git show HEAD` -> captures C02 (et C01 mis a jour).
5. **Regle SIEM** : declarer `configs/wazuh/local_rules-netdevops.xml`, recharger Wazuh.
   Faire `wazuh-logtest` avec `oxidized: Configuration modifiee : R-KRIBI`.
   Puis chercher l'alerte dans Wazuh -> capture C03 (regle 100400 niveau 7, ou 100401 si
   le script de fenetres est utilise et que l'heure est hors fenetre).
6. **Restauration** : `git -C /home/oxidized/configs.git revert --no-edit <hash>` puis
   `oxidized --no-daemon`. Montrer `git log` et `git diff` sans ecart avec l'etat initial
   -> capture C04.

## TP13.2 - Kribi en moins de 5 minutes (1 h 30)

1. **Depot** : copier `infra-camtrust/` sur le poste etudiant, initialiser Git si besoin.
   `git grep -i password` -> capture C07.
2. **Coffre** : `ansible-vault create infra-camtrust/group_vars/all/vault.yml` avec les
   variables de `vault.yml.exemple`. Ne jamais committer ce fichier.
3. **Test a blanc** :
   `cd infra-camtrust && ansible-playbook -i inventaire.yml playbooks/durcissement-ios.yml --ask-vault-pass --check --diff`
   -> capture C08.
4. **Chronometre** : lancer le meme playbook SANS `--check --diff`, chronometrer du
   demarrage a la fin (`failed=0`) -> capture C09. Objectif < 5 minutes : si le routeur
   n'est pas encore configure (adresse/SSH), compter depuis l'application du playbook.
5. **Idempotence** : relancer -> `changed=0` -> capture C10.
6. **Batfish** : la configuration de livraison est dans `snapshot-initial/configs/R-KRIBI.cfg`
   (analyse avant). Exporter la configuration obtenue dans `snapshot/configs/R-KRIBI.cfg`
   (remplacer l'exemple), puis depuis `infra-camtrust/` :
   `BATFISH_HOST=<adresse> python batfish/verifications_kribi.py --snapshot snapshot`
   -> 4 OK, capture C11.
   L'instantane `snapshot-erreur/` contient l'erreur volontaire (`permit 10.40.20.0 0.0.0.255`
   dans `ADMIN-SSH`) : lancer `--snapshot snapshot-erreur` -> V1 ECHEC, capture C12.
7. **Cycle** : montrer le README du depot (8 etapes) et un commit sur une branche -> capture C13.

## Envoyer les preuves

Deposer les captures dans `TP 16-SECURITE/livrable/captures/` avec les noms `Cxx-...png`,
puis le signaler : je complete le livrable et regenere le Word.
