# TP16 - Captures et preuves a produire (rendu 5 pages au plus)

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise a jour : 02/01/2027.

Regles : une capture = une verification demandee. Format PNG. Nom : `Cxx-titre.png`.
Enregistrer dans `livrable/captures/`. Recadrer sur l'essentiel. Masquer les mots de passe
et les jetons. Une legende sous chaque capture dans le livrable.

## TP13.1 - Sauvegarder, versionner, detecter

| Id | Machine | Action | Ce que la capture doit montrer | A rendre |
|---|---|---|---|---|
| C01 | Serveur Oxidized | `git -C /home/oxidized/configs.git log --oneline` apres le premier passage | Une premiere version de chaque configuration (IOS et VyOS) | oui |
| C02 | Serveur Oxidized | Modification manuelle sur un routeur puis collecte forcee : `git show HEAD` | La difference est lisible (ligne ajoutee) | oui |
| C03 | Wazuh | Alerte apres la modification manuelle | Regle `100400` (niveau 7, moyenne) ou `100401` (niveau 12, elevee) avec le nom du routeur | oui |
| C04 | Serveur Oxidized | Restauration de la version precedente puis collecte suivante | La collecte revient a l'etat d'origine (`git log` et `git diff` vide ou commit de retour) | oui |
| C05 | Fichier | Configuration Oxidized sans mot de passe | Bloc `output.git`, `source.csv`, crochet `post_store` ; mot de passe masque | oui (fichier joint) |
| C06 | Routeur | Compte `oxidized` en lecture seule | `show running-config` : compte privilege 1, ACL limitee au serveur Oxidized ; tentative de modification refusee | optionnel |

## TP13.2 - Routeur d'agence Kribi durci en moins de 5 minutes

| Id | Machine | Action | Ce que la capture doit montrer | A rendre |
|---|---|---|---|---|
| C07 | Depot `infra-camtrust` | `git grep -i password` | Aucun secret en clair (seulement des references `{{ vault_... }}`, aucune valeur) | oui |
| C08 | Poste etudiant | `--check --diff` avant application | Differences lisibles lues avant d'appliquer | oui |
| C09 | Poste etudiant | Chronometre du routeur nu au routeur conforme + sortie du playbook | Temps mesure affiche (objectif < 5 min), `failed=0` | oui |
| C10 | Poste etudiant | Seconde execution du playbook | `changed=0`, `failed=0` (idempotence) | oui |
| C11 | Batfish | `verifications_kribi.py --snapshot snapshot` | Les 4 verifications `OK` (V1, V2 refuses ; V3, V4 autorises) sur le plan de Kribi | oui |
| C12 | Batfish | `verifications_kribi.py --snapshot snapshot-erreur` | L'erreur volontaire est detectee : `V1 ECHEC` (PERMIT au lieu de DENY) | oui |
| C12b | Batfish | `verifications_kribi.py --snapshot snapshot-initial` | Analyse du routeur nu avant durcissement (ecarts visibles) | optionnel |
| C13 | Depot Git | README du depot et historique | Procedure de changement (8 etapes), branche, commit | oui (fichier joint) |

Total à rendre : 11 captures (C01 à C04, C07 à C13) + la configuration Oxidized (C05) +
le depot `infra-camtrust`. Tenir dans 5 pages : regrouper deux captures proches sur une
page si besoin, garder les legendes courtes.

## Mini-evaluation (30 min, individuel)

Voir `livrable/production/04-mini-evaluation.md` (sujet et corrige). A faire en seance.

## Exercice individuel (1 h, hors seance)

Voir l'enonce fourni par le formateur. Pistes : ajouter un controle de conformite a la
grille M3, ajouter une verification Batfish dans `verifications_kribi.py`, rediger une
fiche CVE dans `configs/vulnerabilites/registre-vulnerabilites.csv`.

## Apres les captures

1. Copier les PNG dans `livrable/captures/`.
2. Completer `livrable/LIVRABLE.md` avec la legende de chaque capture.
3. Regenerer les Word : `python "TP 16-SECURITE/tools/md2docx.py"`.
4. Mettre a jour le README et pousser sur GitHub.
