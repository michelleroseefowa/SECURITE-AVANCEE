# infra-camtrust - depot du binome

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise a jour : 02/01/2027.
TP13.2 - amener le routeur d'agence de Kribi a la configuration de reference en moins de
cinq minutes, apres verification Batfish.

## Contenu du depot

```
infra-camtrust/
├── ansible.cfg
├── requirements.yml            <- cisco.ios, vyos.vyos, ansible.netcommon, ansible.utils
├── inventaire.yml              <- groupes agences_ios et agences_vyos (hote kribi 10.40.99.1)
├── group_vars/
│   ├── all.yml                 <- NTP 10.10.99.20, syslog 10.10.99.30, banniere, 10.10.99.0/24
│   ├── agences_ios.yml         <- network_cli + cisco.ios.ios
│   ├── agences_vyos.yml        <- network_cli + vyos.vyos.vyos
│   └── all/vault.yml.exemple   <- variables du coffre (vault.yml chiffre n'est pas dans Git)
├── host_vars/
│   ├── kribi.yml               <- plan de l'agence de Kribi (10.40.0.0/16)
│   └── kribi-vyos.yml          <- adresses propres a Kribi (routeur VyOS)
├── playbooks/
│   ├── durcissement-ios.yml    <- grille M3 + VLAN + filtres ADMIN-SSH et GUICHET-IN
│   └── durcissement-vyos.yml   <- meme grille sur VyOS
├── snapshot/                   <- configuration de reference (obtenue dans le lab)
├── snapshot-initial/           <- routeur nu (configuration de livraison)
├── snapshot-erreur/            <- configuration avec erreur volontaire
├── batfish/
│   ├── verifications_kribi.py  <- 4 verifications de la matrice de flux
│   └── README.md
└── README.md                   <- ce fichier + procedure de changement
```

## Utilisation (TP13.2)

```bash
# 1. Installer les collections et creer le coffre
pip install ansible pybatfish
ansible-galaxy collection install -r requirements.yml
ansible-vault create group_vars/all/vault.yml

# 2. Verifier qu'aucun secret n'est en clair
git grep -i password        # ne montre que des references {{ vault_... }}, aucune valeur

# 3. Lire les differences sans rien changer
ansible-playbook -i inventaire.yml playbooks/durcissement-ios.yml --ask-vault-pass --check --diff

# 4. Appliquer (chronometre : objectif moins de 5 minutes)
ansible-playbook -i inventaire.yml playbooks/durcissement-ios.yml --ask-vault-pass

# 5. Relancer : aucun changement attendu (idempotence)
ansible-playbook -i inventaire.yml playbooks/durcissement-ios.yml --ask-vault-pass

# 6. Verifier les flux avec Batfish
python batfish/verifications_kribi.py --dry-run
export BATFISH_HOST=<adresse de Batfish>
python batfish/verifications_kribi.py --snapshot snapshot-initial  # routeur nu (avant)
python batfish/verifications_kribi.py --snapshot snapshot          # configuration obtenue : 4 OK
python batfish/verifications_kribi.py --snapshot snapshot-erreur   # V1 ECHEC attendu
```

## Plan de l'agence de Kribi (plan-agence-kribi.txt)

- Site `10.40.0.0/16` : back-office VLAN 10 `10.40.10.0/24`, guichets VLAN 20
  `10.40.20.0/24`, objets VLAN 40 `10.40.40.0/24`, invites VLAN 50 `10.40.50.0/24`,
  administration VLAN 99 `10.40.99.0/24` ; R-KRIBI `10.40.99.1`.
- Lien Internet/VPN `203.0.113.40/29` : R-KRIBI `203.0.113.42`, passerelle `203.0.113.41`.
- Siege : administration `10.10.99.0/24`, NTP `10.10.99.20`, SIEM `10.10.99.30`,
  bastion `10.10.99.10`, core banking `10.10.100.15`, DNS `10.10.100.10-11`.
- Matrice M4 : F04 guichets -> core banking 443 ; F05 DNS 53 ; F07 SSH siege -> R-KRIBI ;
  F08 syslog 514 ; NTP 123 ; F09 invites -> Internet 80/443. Le reste est refuse
  (guichets/back-office -> R-KRIBI 22/23, guichets -> 10.10.110.10:1521, invites -> 10.0.0.0/8).

## Procedure de changement (etape 4 du TP13.2)

Tout changement suit les huit etapes ci-dessous. Aucune modification n'est appliquee
directement sur un equipement de production.

| Etape | Action | Commande / preuve |
|---|---|---|
| 1. Branche Git | Creer une branche depuis `main`, modifier modeles et variables, commiter avec le numero de ticket | `git switch -c chg-2027-0001` ; `git diff main...` |
| 2. Relecture | Un pair relit la difference, verifie le ticket et la fenetre declaree | accord ecrit dans le ticket |
| 3. Batfish | Verifier la matrice de flux (M4) avant de deployer | `python batfish/verifications_kribi.py --snapshot snapshot` ; code 0 |
| 4. `--check --diff` | Lire les differences que le playbook appliquerait, sans rien changer | sortie `--check --diff` relue (capture) |
| 5. Equipement pilote | Appliquer sur le routeur de Kribi seul, verifier le service | `--limit kribi` ; chronometre ; rapport d'assertion |
| 6. Autres equipements | deployer progressivement par agence ou region, sauvegarde avant modification | `--limit` ; commit Git de sauvegarde |
| 7. Oxidized | Enregistrer automatiquement la configuration dans Git | commit Oxidized, `git log` ; controle de conformite |
| 8. Cloture | Clore la demande avec les preuves | ticket clos, sortie `--check --diff`, temps mesure, resultat Batfish, capture |

## Regles

- Aucun secret en clair dans le depot : coffre Ansible ou variable d'environnement.
- Les secrets qui ne doivent pas changer a chaque passage (secret enable, comptes) sont
  des hashes pre-calcules dans le coffre, pousses une seule fois avec `no_log`.
- Une fenetre de changement declaree existe avant l'application.
- Une modification hors fenetre declenche une alerte Wazuh (regle 100400/100401).
- Retour a la conformite : restaurer la version Git precedente ou relancer le playbook ;
  la collecte Oxidized suivante confirme.

## Resultats a remplir dans le lab

| Verification | Resultat |
|---|---|
| `git grep -i password` | a completer (capture) |
| Sortie `--check --diff` lue avant application | a completer (capture) |
| Temps mesure routeur nu -> routeur conforme | ____ min ____ s (objectif < 5 min) |
| Seconde execution : `changed=0` | a completer (capture) |
| V1 a V4 Batfish conformes | a completer (capture) |
| Erreur volontaire detectee (V1 ECHEC) | a completer (capture) |
