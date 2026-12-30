# TP12.3 - Liste des secrets a renouveler et rotation

## Liste des secrets

| Secret | Compte / cle | Priorite | Preuve attendue |
|---|---|---|---|
| Compte prestataire | `svc-prestataire` | 1 | ancien mot de passe refuse |
| Comptes d'administration utilises pendant la periode | `adm-*`, `admin` | 1 | ancien mot de passe refuse |
| Comptes de service de l'agence | `svc-fichiers`, `svc-sauvegarde` | 1 | ancien mot de passe refuse |
| Cles d'API du SOAR | TheHive / SOAR | 2 | ancienne cle refusee (401) |
| Compte KRBTGT (si annuaire touche) | `krbtgt` | 2 | renouvele deux fois avec intervalle |

## Rotation d'un compte local (Ubuntu / Linux du lab)

```bash
# 1. Verifier le compte
getent passwd svc-prestataire
# 2. Changer le mot de passe
sudo passwd svc-prestataire
# 3. Verifier que l'ancien mot de passe est refuse
su - svc-prestataire -c id        # saisir l'ancien mot de passe -> echec attendu
# 4. Verifier le nouveau
ssh svc-prestataire@127.0.0.1     # nouveau mot de passe -> connexion OK
```

Journaliser la date et l'auteur de chaque rotation dans la main courante.

## Compte de service applicatif

- Remplacer le mot de passe dans la configuration de l'application (fichier protege, jamais
  dans le depot Git).
- Redemarrer le service, verifier les journaux, puis tester l'ancien mot de passe : refuse.

## Compte d'annuaire (si AD / Samba)

```bash
sudo smbpasswd -a svc-prestataire
sudo pdbedit -L -v svc-prestataire
```

## Cles d'API SOAR

- Generer une nouvelle cle dans l'interface, mettre a jour le connecteur, revoquer l'ancienne.
- Tester l'ancienne cle : reponse 401 attendue.

## KRBTGT (annuaire Windows)

Renouveler deux fois, avec un intervalle (par exemple 10 heures), selon Microsoft.
Ne pas executer sans l'accord de l'administrateur de l'annuaire.

Preuve a joindre : capture des anciens mots de passe refuses et de la liste des secrets.
