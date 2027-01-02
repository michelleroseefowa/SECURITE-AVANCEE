**FOWA NJAMI MICHELLE ROSEE - Chapitre 16 : Audit de conformité et automatisation NetDevOps**

Dépôt : https://github.com/michelleroseefowa/SECURITE-AVANCEE - dossier : https://github.com/michelleroseefowa/SECURITE-AVANCEE/tree/main/TP%2016-SECURITE
TP13.1 et TP13.2 - binôme. Rendu : 5 pages au plus, captures comprises, un seul fichier Word ou PDF.

# Contexte

CamTrust Bank exploite 40 routeurs : 20 Cisco IOSv d'accès WAN/MPLS et 20 VyOS de segmentation, répartis dans 20 agences. Le durcissement manuel du M3 n'est ni reproductible ni vérifiable à l'échelle. Le chapitre transforme les règles de sécurité en code : décrit dans Git, relu, vérifié sur un modèle, appliqué par Ansible, sauvegardé par Oxidized et surveillé par le SIEM. L'audit final prouve la conformité avec des preuves.

Scénario fil rouge : CamTrust ouvre trois agences en 2027 (Bafoussam, Bertoua, Kribi). Un routeur neuf doit être durci et conforme en moins de 5 minutes, et toute modification manuelle en production doit déclencher une alerte.

# TP13.1 - Sauvegarder, versionner, détecter (1 h)

Objectif : sauvegarder et versionner les configurations avec Oxidized, et lever une alerte SIEM sur toute modification non planifiée.

## Démarche

1. **Compte dédié `oxidized`** sur chaque routeur, en lecture seule : sur Cisco IOS, privilège 1, droit `show running-config view full`, ACL limitée à l'adresse du serveur Oxidized, option Oxidized `ios_rbac: true` ; sur VyOS, compte de niveau lecture (`operator`). Un outil de sauvegarde n'a pas besoin de modifier la configuration.
2. **Oxidized** (`configs/oxidized/config`) : collecte SSH toutes les heures (`interval: 3600`), source CSV `router.db` au format `adresse:modèle` (`ios` ou `vyos`), sortie Git dans `/home/oxidized/configs.git`, crochet `post_store` qui envoie au SIEM `logger -n 10.10.99.30 -P 514 -t oxidized "Configuration modifiee : $OX_NODE_NAME"`. Le mot de passe n'est pas dans le fichier.
3. **Règle SIEM Wazuh 100400** (`configs/wazuh/local_rules-netdevops.xml`) : gravité moyenne (niveau 7) par défaut sur les messages `oxidized` ; la règle **100401** (niveau 12, élevée) s'applique hors des fenêtres de changement déclarées (`configs/surveillance/fenetres-changement.csv`). Une modification manuelle sur un routeur, puis une collecte forcée : nouvelle version dans Git, différence lisible avec `git show`, alerte dans Wazuh.
4. **Restauration** : revenir à la version Git précédente (`git revert` ou checkout du commit), puis collecte suivante : Oxidized enregistre le retour à l'état d'origine.

## Vérifications et preuves

| Vérification demandée | Preuve | Capture |
|---|---|---|
| `git log` : première version de chaque configuration, puis version avec la modification manuelle | commits horodatés par équipement | C01, C02 |
| `git show` : différence lisible | ligne ajoutée visible | C02 |
| L'alerte de la règle 100400 apparaît dans Wazuh | alerte 100400 ou 100401 avec le nom du routeur | C03 |
| Après restauration, la collecte suivante revient à l'état d'origine | `git log` et `git diff` sans écart | C04 |

À rendre TP13.1 : la configuration Oxidized sans mot de passe (C05), l'historique Git avec la modification (C01, C02), la règle SIEM (fichier XML), la capture de l'alerte (C03).

# TP13.2 - Un routeur d'agence durci en moins de cinq minutes (1 h 30)

Objectif : amener le routeur d'agence de Kribi, livré avec une configuration minimale (adresse de gestion et SSH), à la configuration de référence par un playbook, après vérification Batfish de la matrice de flux.

## Étape 1 - Le dépôt `infra-camtrust`

- `inventaire.yml` : groupes `agences_ios` (`ansible_network_os: cisco.ios.ios`) et `agences_vyos` (`vyos.vyos.vyos`), connexion `ansible.netcommon.network_cli`, hôte `kribi` à `10.40.99.1`.
- `group_vars/all.yml` : valeurs communes (NTP `10.10.99.20`, collecteur syslog `10.10.99.30`, bannière, réseau d'administration `10.10.99.0/24`).
- `host_vars/kribi.yml` : plan de Kribi (`10.40.0.0/16`) : back-office VLAN 10 `10.40.10.0/24`, guichets VLAN 20 `10.40.20.0/24`, objets VLAN 40, invités VLAN 50, administration VLAN 99 `10.40.99.0/24` (R-KRIBI `10.40.99.1`), lien Internet `203.0.113.42/29`, core banking `10.10.100.15`, DNS `10.10.100.10-11`.
- Secrets : coffre `group_vars/all/vault.yml` créé par `ansible-vault create`. Aucun secret en clair : `git grep -i password` ne montre que des références `{{ vault_... }}` (capture C07).

## Étape 2 - Le playbook `playbooks/durcissement-ios.yml`

Grille M3 appliquée par `cisco.ios.ios_config`, avec assertion finale : bannière légale ; NTP vers le serveur du siège `10.10.99.20` (authentifié par clé) ; horodatage des journaux à la milliseconde avec fuseau (`WAT +1`) ; syslog vers le collecteur ; SSH version 2 seul ; services inutiles désactivés (HTTP/HTTPS, CDP, source-route, petits services) ; liste `ADMIN-SSH` limitant l'administration SSH à `10.10.99.0/24` avec `deny any log`, appliquée aux VTY ; liste `GUICHET-IN` sur le VLAN guichet (core banking 443 et DNS 53 seulement, le reste refusé) ; sous-interfaces VLAN et lien Internet selon le plan de Kribi ; comptes locaux de secours (`netdevops`, `secours`, secrets pré-hachés et poussés une seule fois avec `no_log`). Un playbook équivalent existe pour VyOS.

Exécution : `ansible-playbook -i inventaire.yml playbooks/durcissement-ios.yml --ask-vault-pass --check --diff`, lecture des différences (C08), puis application chronométrée (C09) : routeur nu à routeur conforme en moins de 5 minutes. Seconde exécution : `changed=0` (C10), le playbook est idempotent.

## Étape 3 - Vérifier avec Batfish avant de déployer

Le script `infra-camtrust/batfish/verifications_kribi.py` interroge `testFilters` sur les filtres `ADMIN-SSH` et `GUICHET-IN` du routeur `R-KRIBI` :

| Id | Flux testé | Filtre | Attendu |
|---|---|---|---|
| V1 | SSH 10.40.20.15 (guichet) -> 10.40.99.1 (R-KRIBI) | ADMIN-SSH | refusé (DENY) |
| V2 | SSH 10.40.10.20 (back-office) -> 10.40.99.1 | ADMIN-SSH | refusé (DENY) |
| V3 | SSH 10.10.99.10 (administration siège) -> 10.40.99.1 | ADMIN-SSH | autorisé (PERMIT) |
| V4 | TCP 443 10.40.20.15 (guichet) -> 10.10.100.15 (core banking) | GUICHET-IN | autorisé (PERMIT) |

Sur l'instantané de référence `snapshot/` (configuration obtenue après playbook), les 4 vérifications sont conformes (C11). L'instantané `snapshot-initial/` contient le routeur nu (configuration de livraison). Sur `snapshot-erreur/` (ligne `permit 10.40.20.0 0.0.0.255` ajoutée dans `ADMIN-SSH`), V1 passe à `ECHEC` : l'erreur est détectée avant tout déploiement (C12).

## Étape 4 - Le cycle complet

Le README du dépôt décrit les 8 étapes : branche Git, relecture par un pair, vérification Batfish, `--check --diff`, équipement pilote, autres équipements en déploiement progressif, enregistrement Oxidized, clôture avec preuves.

## Vérifications et preuves

| Vérification demandée | Preuve | Capture |
|---|---|---|
| `git grep -i password` ne renvoie aucun secret en clair | sortie vide ou références Vault uniquement | C07 |
| Sortie `--check --diff` lue avant application | diff commenté | C08 |
| Temps mesure : moins de cinq minutes | chronomètre + récapitulatif `failed=0` | C09 |
| Seconde exécution : aucun changement | `changed=0` | C10 |
| 4 vérifications Batfish conformes ; erreur volontaire détectée | sorties V1-V4 OK puis V1 ECHEC | C11, C12 |

À rendre TP13.2 : le dépôt `infra-camtrust` sans secrets, la sortie `--check --diff`, le temps mesuré, les 4 vérifications Batfish, la preuve de détection de l'erreur volontaire.

# Audit final, vulnérabilités et gestion du changement (synthèse)

- **Procédure de changement** : dépôt `infra-camtrust`, 8 étapes, hook `pre-push` qui refuse le push si Batfish échoue.
- **Vulnérabilités** : politique avec délais (critique 72 h ou contournement 24 h ; élevée 14 j ; moyenne 30 j), catalogue KEV de la CISA, registre des 4 CVE suivies (CVE-2023-20198, CVE-2023-20273, CVE-2023-48795, CVE-2024-6387).
- **Audit final** : lettre de mission (`00-lettre-mission-audit.md`, autorisation écrite, loi n° 2010/012), six étapes, 13 contrôles évalués, score 78 % avant plan d'action et 95 % cible. Écart critique : versions OpenSSH des 20 VyOS à qualifier et corriger.

Limites : les preuves C01 à C13 restent à produire dans le lab ; Batfish ne voit pas l'état dynamique ; le score après plan d'action est une cible.

> Captures à produire : C01 à C13 (`lab/CAPTURES-A-FAIRE.md`). Les manipulations dans le lab sont décrites dans `lab/MANIPULATIONS-LAB.md`.
