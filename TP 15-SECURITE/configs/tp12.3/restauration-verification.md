# TP12.3 - Restauration, verification d'integrite et RPO

## Sauvegarde a utiliser

Copie hors ligne de la veille de l'exfiltration (par exemple mercredi 23 h). Ne pas utiliser
une sauvegarde posterieure au premier acces de l'attaquant.

## 1. Verifier le manifeste avant restauration

```bash
cd /chemin/sauvegarde
sha256sum -c MANIFESTE.sha256        # doit afficher : OK pour chaque fichier
```

Si un fichier est FAILED, la sauvegarde est ecartee.

## 2. Restaurer sur la VM propre

```bash
sudo mkdir -p /srv/restauration/dossier
sudo tar -xzf sauvegarde-dossier.tar.gz -C /srv/restauration/dossier
```

## 3. Comparer les empreintes avec le manifeste

```bash
cd /srv/restauration/dossier
sha256sum -c /chemin/sauvegarde/MANIFESTE.sha256
# Controle : aucun executable ni script ajoute depuis le premier acces
find /srv/restauration/dossier -type f \( -perm -u+x -o -name '*.sh' -o -name '*.exe' -o -name '*.ps1' \) -ls
```

Attendu : toutes les lignes `OK`, et aucun fichier executable ou script inattendu.

## 4. Surveiller avec l'agent FIM (M11) pendant 15 minutes

```bash
sudo systemctl status wazuh-agent
sudo tail -f /var/ossec/logs/ossec.log
# Declencher un controle puis attendre 15 min dans Wazuh / l'agent FIM
sudo /var/ossec/bin/wazuh-control status
```

Attendu : aucune modification de fichier dans le dossier restaure pendant 15 minutes.
Joindre la capture du tableau de bord ou de `alerts.log` sans alerte sur ce dossier.

## 5. Calcul du RPO reel

RPO reel = date du dernier point de restauration sain - date de l'incident (ou de la derniere
modification saine connue).

Exemple : sauvegarde saine du 23 a 23 h 00, incident du 25 a 07 h 30 -> RPO reel = 1 j 8 h 30.
Comparer avec l'objectif fixe avec les metiers (par exemple 24 h) : ecart a justifier dans le
rapport.

## Rapport de restauration (modele)

| Controle | Attendu | Obtenu | Preuve |
|---|---|---|---|
| Manifeste avant restauration | Tous OK | | |
| Empreintes apres restauration | Tous OK | | |
| Fichiers executables ou scripts ajoutes | Aucun | | |
| FIM pendant 15 min | Aucun changement anormal | | |
| RPO reel | Compare a l'objectif | | |
