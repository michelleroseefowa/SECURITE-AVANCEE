**FOWA NJAMI MICHELLE ROSEE - Mini-évaluation pratique (30 min, individuel)**

Nom : ______________________  Date : __________

## Consignes

Durée 30 minutes, sans document autre que les fichiers du dossier `configs/`. Une réponse
courte et justifiée vaut mieux qu'une réponse longue. Barème sur 20.

## Partie 1 - Ansible (6 points)

1. (2 pts) Le playbook `durcissement-ios.yml` est relancé juste après le premier passage.
   Le récapitulatif affiche `changed=3` sur `R-DLA-V01`. Expliquez pourquoi et proposez
   une correction.
2. (2 pts) Pourquoi le secret `enable` est-il écrit sous forme de hash `5` dans le
   template plutôt que le mot de passe en clair ?
3. (2 pts) On ajoute une agence `KAE` avec deux routeurs. Listez les commandes à lancer
   pour qu'elle soit prise en compte par Ansible et Oxidized sans saisie manuelle.

## Partie 2 - Batfish (6 points)

4. (2 pts) Le rapport Batfish affiche `[ECHEC] FLUX-03-GOU-DLA : 3 flux accepte(s)`.
   Que fait le hook `pre-push` ? L'auditeur doit-il bloquer le déploiement ?
5. (2 pts) Pourquoi la politique `FLUX-03` globale (10.20.0.0/16 vers 10.20.0.0/16) est-elle
   remplacée par des contrôles par paires ? Donnez une autre limite de Batfish.
6. (2 pts) Écrire la ligne JSON d'une politique interdisant Telnet (port 23) entre le LAN
   de Garoua (10.20.3.0/24) et le LAN de Douala (10.20.1.0/24).

## Partie 3 - SIEM et gestion des vulnérabilités (8 points)

7. (2 pts) Une alerte Wazuh `100401` arrive à 02 h 17 pour `R-GOU-C01`. Quelles
   informations devez-vous lire avant d'appeler l'exploitant ? Que vérifiez-vous dans Git ?
8. (2 pts) Le journal porte `Configuration modifiee : R-KRIBI commit=... fenetre=oui ticket=CHG-2027-0001`,
   mais le ticket a été créé l'après-midi après le changement. Quel est le problème et
   quelle règle de processus corriger ?
9. (4 pts) Le registre contient : CVE-2024-6387, CVSS 8,1, exploitation active, 20 VyOS,
   contournement « SSH restreint au réseau MGMT ». Le délai est de 14 jours. Décidez :
   alerte critique à 72 h ou correctif à 14 j ? Justifiez avec la politique.

## Partie 4 - Audit (2 points bonus, hors barème)

10. Citez deux causes d'organisation du cas Equifax et la contre-mesure CamTrust correspondante.

---

## Corrigé

### Partie 1

1. Un changement persiste au second passage : la tâche la plus probable est celle des
   utilisateurs ou de SNMPv3 si le test de présence ne correspond pas à la sortie réelle
   (`show running-config` sur IOS, `show configuration commands` sur VyOS), ou une ligne
   de template dont la casse/le format diffère de la configuration en cours. Correction :
   vérifier le diff exact avec `--check --diff`, aligner le test sur la sortie réelle
   (ex. `username netdevops ` sur Cisco, `user netdevops ` sur VyOS), et ne jamais mettre
   dans le template une ligne dont la configuration en cours réécrit le format (mot de passe
   en clair, hash salé). Un `changed=3` sur un seul hôte signifie trois lignes ou tâches
   encore différentes.
2. Le hash pré-calculé est identique d'une exécution à l'autre : la ligne du template
   correspond à la ligne de `show running-config`, donc aucun changement au second passage.
   Un mot de passe en clair est stocké haché avec un sel aléatoire : la comparaison échoue
   à chaque passage et le secret serait aussi exposé dans les journaux et les diffs.
3. Ajouter les deux lignes dans `configs/inventaire/routeurs.csv`, puis
   `python tools/generer_routerdb.py` (régénère `router.db` au format adresse:modèle), copier
   `router.db` sur le serveur Oxidized et redémarrer Oxidized, puis
   `ansible-playbook -i inventaire.yml playbooks/durcissement-ios.yml --ask-vault-pass --check --diff`.
   Le playbook vise le groupe `agences_ios` : rien d'autre à modifier.

### Partie 2

4. Le script `audit_flux.py` renvoie le code 1 ; le hook `pre-push` refuse le push du
   dépôt de configurations. Oui, l'auditeur bloque le déploiement : trois flux acceptés
   entre le LAN de Garoua et celui de Douala violent la matrice M4. Il faut corriger la
   politique sur le routeur concerné, régénérer l'instantané et obtenir `OK`.
5. Une question `reachability` avec le même préfixe en source et destination ne distingue
   pas les deux LAN : elle inclut le trafic intra-LAN, autorisé. D'où des contrôles par
   paires (GOU vers DLA, etc.). Autre limite : Batfish analyse les configurations, pas
   l'état dynamique réel (routes convergees, NAT dynamique) ; il ne remplace pas un test
   en lab.
6. Exemple de ligne :
   `{"id":"FLUX-06-GOU-DLA","libelle":"Telnet interdit entre Garoua et Douala","srcIps":"10.20.3.0/24","dstIps":"10.20.1.0/24","applications":"TELNET","verdict":"interdit","reference":"M4"}`
   (ou `applications: "TCP/23"` selon la notation acceptée par la version de Batfish).
   Accepter `dstPorts`/`ipProtocols` dans `HeaderConstraints` est aussi correct.

### Partie 3

7. Lire le nom du routeur, l'heure et le hash du commit dans l'alerte ; vérifier dans le
   SIEM si d'autres modifications ou échecs SSH (100331) ont eu lieu au même moment ; dans
   Git, faire `git show <hash> --stat` puis `git show <hash>` pour voir la différence
   exacte, et vérifier `fenetres-changement.csv` et les tickets pour savoir si un changement
   était autorisé. Si rien n'est déclaré : traiter comme un incident de configuration,
   éventuellement restaurer la version précédente, changer les identifiants si une règle
   d'accès a été ouverte.
8. Le changement a été fait avant l'autorisation : le ticket couvre le changement a
   posteriori. La règle est qu'une fenêtre déclarée et un ticket validé existent avant le
   changement ; le script ne doit accepter que les fenêtres du fichier signé, et tout
   changement hors fenêtre est une dérive même si un ticket est créé après coup.
9. La politique classe critique si exploitation active ou CVSS >= 9,0 ; ici CVSS 8,1 et
   exploitation active : la politique dit « critique si CVSS >= 9,0 **ou** exploitation
   active observée ». Donc délai 72 h ou mesure de contournement sous 24 h. Le
   contournement existe (SSH restreint à MGMT, règle locale ADMIN, alerte 100331) : il est
   valide s'il est écrit, testé et daté dans le registre. Le correctif reste dû à 14 jours
   (criticité élevée) ou 72 h si le RSSI confirme l'exploitation active en priorité
   critique. Réponse attendue : appliquer le contournement sous 24 h, le prouver (test SSH
   depuis un LAN d'agence refusé, alerte 100331), puis déployer la version corrigée dans
   le délai et clore avec preuve.

### Partie 4

Deux exemples parmi : inventaire des actifs incomplet -> inventaire unique CSV qui génère
Ansible et Oxidized ; certificat expiré non surveillé -> contrôle de conformité périodique
et collecte syslog ; correctif non appliqué -> politique de vulnérabilités avec délais et
registre ; exfiltration non vue -> Batfish sur la matrice M4 et alertes SIEM.
