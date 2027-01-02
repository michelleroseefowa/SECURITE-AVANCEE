# Démonstration guidée (10 minutes) - boucle NetDevOps complète

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise à jour : 02/01/2027.
Source : démonstration guidée du chapitre 16.

But : montrer en 10 minutes la boucle complète : Ansible déploie, Oxidized détecte une
modification manuelle, Git la conserve et Wazuh lève l'alerte, puis Ansible remet la
configuration conforme.

Routeurs témoins : trois routeurs du lab (par exemple `R-DLA-C`, `R-GOU-C`, `R-BAF-V`).
Les commandes s'exécutent depuis le dépôt `infra-camtrust/`. Pour la démonstration, ajouter
les trois routeurs dans un groupe `agences_ios` (ou adapter `--limit`).

## Déroulé minuté

| Temps | Étape | Action du formateur | Résultat visible |
|---|---|---|---|
| 0-2 min | 1. Déploiement | `ansible-playbook -i inventaire.yml playbooks/durcissement-ios.yml --ask-vault-pass --limit R-DLA-C,R-GOU-C,R-BAF-V` | Récapitulatif : 3 hôtes, `failed=0` ; `show running-config` montre bannière, NTP, syslog, SSH seul, comptes, filtre `ADMIN-SSH` |
| 2-3 min | 2. Idempotence | Relancer la même commande | Récapitulatif : `changed=0`, `failed=0` ; rien n'est réécrit |
| 3-5 min | 3. Modification manuelle | Se connecter sur `R-GOU-C` et ajouter une ligne bénigne (ex. `remark test demonstration`) dans une ACL, puis `write memory` | La modification est hors de toute fenêtre déclarée |
| 5-7 min | 4. Détection | Lancer Oxidized (`oxidized --no-daemon` ou attendre le passage) | Nouveau commit Oxidized ; `git show` montre la ligne ajoutée ; le crochet `post_store` envoie le syslog |
| 7-9 min | 5. Alerte SIEM | Consulter Wazuh | Alerte `100400` (niveau 7, moyenne) ou `100401` (niveau 12, élevée) avec le nom du routeur |
| 9-10 min | 6. Retour à la conformité | Relancer le playbook puis vérifier le rapport | `changed=1` sur le routeur fautif ; la collecte Oxidized suivante enregistre le retour |

## Commandes prêtes à copier

```bash
cd infra-camtrust

# 1. Deploiement sur trois routeurs
ansible-playbook -i inventaire.yml playbooks/durcissement-ios.yml --ask-vault-pass --limit R-DLA-C,R-GOU-C,R-BAF-V

# 2. Idempotence : rejouer, changed doit valoir 0
ansible-playbook -i inventaire.yml playbooks/durcissement-ios.yml --ask-vault-pass --limit R-DLA-C,R-GOU-C,R-BAF-V

# 3. Modification manuelle (sur R-GOU-C)
ssh netdevops@<adresse_de_R-GOU-C>
#   configure terminal
#    ip access-list standard ADMIN-SSH
#     remark test demonstration
#    exit
#   exit
#   write memory
#   exit

# 4. Collecte Oxidized et preuve Git
oxidized --no-daemon
git -C /home/oxidized/configs.git log --oneline -3
git -C /home/oxidized/configs.git show --stat HEAD
git -C /home/oxidized/configs.git show HEAD | grep -B3 -A3 demonstration

# 5. Alerte Wazuh
# Wazuh > Security events : regle 100400 / 100401, nom du routeur
# ou : tail -n 5 /var/ossec/logs/alerts/alerts.json | grep -E '100400|100401'

# 6. Retour a la conformite
ansible-playbook -i inventaire.yml playbooks/durcissement-ios.yml --ask-vault-pass --limit R-DLA-C,R-GOU-C,R-BAF-V
```

## Si la modification manuelle est faite dans une fenêtre déclarée

- Ajouter une ligne dans `configs/surveillance/fenetres-changement.csv` couvrant le
  routeur à l'heure du test, et utiliser le crochet `verifier-derive.sh` à la place du
  simple `logger` (voir `configs/oxidized/config`).
- Le message devient `Configuration modifiee : R-GOU-C ... fenetre=oui ticket=...` et
  seul la règle **100400** (niveau 7, moyenne) s'applique.

## Ce qu'il faut savoir expliquer

- **Idempotence** : rejouer le playbook ne change rien si l'équipement est déjà conforme.
- **Dérive** : écart entre l'état réel et l'état approuvé. Toute modification non liée à
  un changement planifié est un incident jusqu'à preuve du contraire.
- **Retour à la conformité** : restaurer la version Git précédente ou relancer le
  playbook Ansible ; la collecte Oxidized suivante confirme.
- Le même enchaînement sert dans les deux TP : Oxidized, Git et le SIEM au TP13.1 ; le
  playbook de durcissement et son idempotence au TP13.2.
