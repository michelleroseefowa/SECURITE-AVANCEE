# Chapitre 12 - Journalisation centralisée et SIEM : livrable

**CamTrust Bank - Catalogue de cas d'usage SIEM**

| | |
|---|---|
| Auteur | FOWA NJAMI MICHELLE ROSEE |
| Chapitre | 12 - Journalisation centralisée et SIEM (exercices TP9.2, TP9.3, TP9.4 et exercice individuel) |
| Date | 24/12/2026 |
| Version | 1.0 |
| Dépôt de vérification | https://github.com/michelleroseefowa/SECURITE-AVANCEE/tree/main/TP%2012-SECURITE |
| Outil | Wazuh 4.12.0 sur Ubuntu 24.04 (lab PNETLab `TP12`) |

## Sommaire

1. Contexte et périmètre
2. Architecture du lab et sources de journaux
3. Catalogue des cas d'usage (13 colonnes)
4. Mesure des faux positifs (TP9.3)
5. Annexe A - Décodeurs et règles
6. Annexe B - Les deux tableaux de bord
7. Annexe C - Preuves de test des règles
8. Limites et points restants
9. Auto-évaluation par la grille du livre

## 1. Contexte et périmètre

CamTrust Bank veut centraliser les journaux de ses équipements et de son système
d'information dans un SIEM, puis détecter les scénarios d'attaque par des règles
testées. Ce livrable contient le catalogue de cas d'usage demandé, les décodeurs et
règles Wazuh, les trois règles Sigma du TP9.4, les preuves de test et la mesure des
faux positifs. Le lab est un nœud unique PNETLab : Ubuntu 24.04.5 (`10.0.137.233`),
avec Wazuh 4.12.0 en mode tout-en-un.

## 2. Architecture du lab et sources de journaux

Topologie réelle du lab (relevée dans `TP12.unl`) :

![Topologie du lab TP12](../lab/topologie-pnetlab.png)

Chaîne SIEM, des journaux jusqu'à l'analyste N1 :

![Architecture SIEM CamTrust](../lab/architecture-wazuh.png)

| Source | Fichier collecté | Décodeur | Règles rattachées |
|---|---|---|---|
| sshd (dont sudo, useradd, usermod) | `/var/log/auth.log` | natif Wazuh + `camtrust-usermod` | 5715, 5402/5403/5407, 5902, 5763 |
| systemd | `/var/log/syslog` | natif Wazuh (40700) | 100104 |
| Portail VPN | `/var/log/camtrust/vpn.log` | `camtrust-vpn` | 100107, 100108 |
| Core banking (CBS) | `/var/log/camtrust/cbs.log` | `camtrust-cbs` | 100105, 100106 |
| auditd | `/var/log/audit/audit.log` | natif Wazuh (80700) | 100203 |

## 3. Catalogue des cas d'usage (13 colonnes)

Règles livrées : `configs/wazuh/local_rules.regle.xml`. Décodeurs :
`configs/wazuh/local_decoder.xml`. Les règles 100107 et 100108 sont des briques de
corrélation du cas C12-10 ; elles ne figurent pas au catalogue.

| Identifiant de règle | Nom | Risque couvert | Technique ATT&CK | Sources nécessaires | Logique en une phrase | Gravité | Délai de prise en charge | Procédure de traitement | Faux positifs connus | Résultat du test | Propriétaire | Date de revue |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100101 / C12-01 | Connexion SSH réussie du compte root | Prise de contrôle par le compte root | T1078.003 | `/var/log/auth.log` (sshd, règle 5715) | Alerte si une session SSH root réussit, sauf depuis le saut de sauvegarde 10.0.137.10. | Élevée (8) | 30 min (heures ouvrées), 1 h (nuit) | Vérifier l'IP source et le ticket ; si non autorisé, retirer la clé, isoler l'hôte, couper la session. | Sauvegarde nocturne depuis 10.0.137.10 (exclue). | OK : 1 attaque détectée ; 0 alerte sur le corpus bénin après exclusion. | RSSI CamTrust (SOC N1) | 24/06/2027 |
| 100102 / C12-02 | Élévation sudo vers un shell | Élévation de privilèges par shell | T1548.003 | `/var/log/auth.log` (sudo, règles 5402, 5403, 5407) | Alerte si sudo lance `/bin/bash`, `/bin/sh` ou `su`, sauf les scripts du compte svc-backup. | Élevée (9) | 30 min | Vérifier le demandeur et la commande ; bloquer le compte ; revoir les droits sudoers. | Scripts de sauvegarde de svc-backup (exception 100199). | Attaque détectée (1/1). Bénin : 2 alertes svc-backup restantes ; exception corrigée, re-test VM à faire. | RSSI CamTrust (SOC N1) | 24/06/2027 |
| 100103 / C12-03 | Ajout d'un compte au groupe sudo | Persistance par compte à privilèges | T1098 | `/var/log/auth.log` (`usermod`, décodeur `camtrust-usermod`) | Alerte quand usermod ajoute un compte au groupe sudo. | Élevée (10) | 30 min | Vérifier le ticket ; retirer le compte du groupe ; changer son mot de passe. | Ajout par un outil de gestion de configuration (à déclarer). | OK : 1 attaque détectée ; 0 sur le corpus bénin. | RSSI CamTrust (SOC N1) | 24/06/2027 |
| 100104 / C12-04 | Arrêt d'un service de journalisation | Dissimulation (arrêt des journaux) | T1562.001 | `/var/log/syslog` (systemd, règle 40700) | Alerte si systemd arrête rsyslog, auditd ou journald. | Critique (12) | 15 min | Redémarrer le service ; identifier l'auteur et l'heure ; préserver les journaux restants. | Redémarrage planifié lors d'une mise à jour (ticket). | OK : 1 attaque détectée ; 0 sur le corpus bénin. | RSSI CamTrust (SOC N1) | 24/06/2027 |
| 100105 / C12-05 | Modification de bénéficiaire par API sans validation | Fraude bancaire (détournement de fonds) | T1657 | `/var/log/camtrust/cbs.log` (décodeur `camtrust-cbs`) | Alerte si `MODIF_BENEFICIAIRE` passe par l'API avec `validation=aucune`. | Moyenne (8) | 1 h | Vérifier avec le guichet et le client ; annuler la modification ; geler le compte. | Modifications validées par un superviseur (exclues). | OK : 1 attaque détectée ; 0 sur le corpus bénin après exclusion. | RSSI CamTrust (SOC N1) | 24/06/2027 |
| 100106 / C12-06 | Virement hors plafond sans validation | Fraude bancaire (virement non autorisé) | T1657 | `/var/log/camtrust/cbs.log` (décodeur `camtrust-cbs`) | Alerte si un `VIREMENT` est hors plafond (`hors_plafond=true`) sans validation superviseur. | Critique (12) | 15 min | Appeler le superviseur ; bloquer le virement ; geler le compte et alerter le service conformité. | Virements hors plafond validés par un superviseur (exclus). | OK : 1 attaque détectée ; 0 sur le corpus bénin après exclusion. | RSSI CamTrust (SOC N1) | 24/06/2027 |
| 100109 et 100110 / C12-10 | Échecs VPN répétés puis authentification réussie | Accès distant par compte compromis | T1078 | `/var/log/camtrust/vpn.log` (décodeur `camtrust-vpn`) | 100109 : 5 échecs VPN en 120 s depuis la même IP ; 100110 : succès VPN après ces échecs dans 300 s, sauf depuis 10.0.137.77. | Moyenne (8) puis Critique (12) | 1 h pour 100109, 15 min pour 100110 | Bloquer l'IP ; révoquer les sessions VPN du compte ; changer le mot de passe et vérifier l'usage. | Fautes de frappe du helpdesk depuis 10.0.137.77 (exclues). | OK : 1 échec répété (100109) et 1 succès après échecs (100110) détectés ; 0 sur le corpus bénin après exclusion. | RSSI CamTrust (SOC N1) | 24/06/2027 |
| 100201 / C12-07 (SIG-01) | Force brute SSH | Obtention d'identifiants par force brute | T1110.001 | `/var/log/auth.log` (sshd, règle 5763) | Alerte quand Wazuh détecte une force brute SSH (8 échecs en 120 s), sauf depuis la sonde 10.0.137.50. | Élevée (10) | 30 min | Bloquer l'IP au pare-feu ; vérifier si un compte a réussi ; réinitialiser le mot de passe. | Sonde de supervision 10.0.137.50 (exclue) ; compte de service mal configuré. | OK : 1 attaque détectée ; 0 alerte sur le corpus bénin après exclusion. | RSSI CamTrust (SOC N1) | 24/06/2027 |
| 100202 / C12-08 (SIG-02) | Création d'un compte local | Persistance par compte local | T1136.001 | `/var/log/auth.log` (useradd, règle 5902) | Alerte si useradd crée un compte avec un UID >= 1000 ; les comptes système sont ignorés. | Élevée (10) | 1 h | Vérifier avec les RH ; supprimer le compte s'il n'est pas autorisé ; chercher l'auteur. | Procédure d'arrivée RH planifiée ; installation d'un paquet (UID < 1000, exclu). | OK : 1 attaque détectée ; 0 alerte sur le corpus bénin après filtre. | RSSI CamTrust (SOC N1) | 24/06/2027 |
| 100203 / C12-09 (SIG-03) | Téléchargement d'un outil avec wget ou curl | Téléchargement d'outil (chaîne d'attaque) | T1105 | `/var/log/audit/audit.log` (EXECVE, règle 80700) | Alerte si wget ou curl est exécuté, sauf depuis le miroir interne mirror.camtrust.local. | Moyenne (8) | 1 h | Identifier l'hôte et le fichier ; analyser le fichier ; isoler l'hôte si besoin. | Mises à jour depuis le miroir interne (exclues) ; outil de diagnostic. | OK : 1 attaque détectée ; 0 alerte sur le corpus bénin après exclusion. | RSSI CamTrust (SOC N1) | 24/06/2027 |

Légende : gravité = niveau de la règle Wazuh (0 à 15) ; date de revue =
prochaine revue, tous les six mois. Version détaillée dans
`production/01-catalogue-cas-usage.md` et `production/01-catalogue-cas-usage.csv`.

## 4. Mesure des faux positifs (TP9.3)

Méthode : `configs/tests/mesure_fp.py` envoie chaque événement du corpus à
`wazuh-logtest` et compte les alertes du catalogue.

| Mesure | Événements | Alertes catalogue | Faux positifs | Cas d'usage détectés |
|---|---|---|---|---|
| Avant réglage, corpus bénin | 49 | 15 | 15 | - |
| Après réglage, corpus bénin | 49 | 2 | 2 (attendu 0 après correction de l'exception) | - |
| Après réglage, corpus attaque | 25 | 11 | - | 10 / 10 |

Réduction : 15 -> 2 faux positifs, soit **-87 %**. Détail, causes et réglages :
`production/03-mesure-faux-positifs.md`. CSV sources :
`configs/tests/resultats/`.

## 5. Annexe A - Décodeurs et règles

Fichiers livrés :

- `configs/wazuh/local_decoder.xml` : trois décodeurs locaux (`camtrust-vpn`,
  `camtrust-cbs`, `camtrust-usermod`) ; les autres sources sont décodées par le jeu
  natif de Wazuh.
- `configs/wazuh/local_rules.xml` : règles naïves (avant réglage), servant de
  référence à la mesure.
- `configs/wazuh/local_rules.regle.xml` : règles réglées et livrées (10 cas d'usage,
  briques VPN 100107 et 100108, exceptions niveau 0 100199 et 100299).
- `configs/sigma/` : trois règles Sigma du TP9.4 (`SIG-01` force brute SSH,
  `SIG-02` création de compte local, `SIG-03` téléchargement d'outil), chacune avec
  sa traduction Wazuh (100201, 100202, 100203).
- `configs/wazuh/ossec.conf.extrait` : bloc de collecte des journaux pour le manager.

Exemple de règle (C12-03) :

```xml
<rule id="100103" level="10">
  <decoded_as>camtrust-usermod</decoded_as>
  <description>CamTrust - Ajout du compte $(srcuser) au groupe sudo.</description>
  <mitre><id>T1098</id></mitre>
  <group>camtrust_comptes,</group>
</rule>
```

Exemple de décodeur (`camtrust-vpn`) :

```xml
<decoder name="camtrust-vpn">
  <prematch>^\S+ vpn-gw0\d AUTH_</prematch>
</decoder>
<decoder name="camtrust-vpn">
  <parent>camtrust-vpn</parent>
  <regex offset="after_parent">^(\S+) user=(\S+) src=(\S+) method=(\S+)</regex>
  <order>vpn_action, vpn_user, srcip, vpn_method</order>
</decoder>
```

## 6. Annexe B - Les deux tableaux de bord

État : **non produits**. `wazuh-indexer`, `wazuh-dashboard` et `filebeat` sont
installés mais arrêtés, et les `localfile` ne sont pas encore ajoutés à
`ossec.conf`. La spécification complète est dans
`production/04-tableaux-de-bord.md` :

- **Tableau 1 - CamTrust : vue analyste N1** : alertes du jour par règle, répartition
  par gravité, top 10 IP sources, chronologie, dernières alertes.
- **Tableau 2 - CamTrust : faux positifs et santé des sources** : exceptions
  déclenchées (100199, 100299), alertes par emplacement, événements par source,
  sources silencieuses, rappel de la mesure (15 -> 2 FP).

## 7. Annexe C - Preuves de test des règles

11 alertes du catalogue sur le corpus d'attaque (25 événements), qui couvrent les
10 cas d'usage. Aucun contrôle négatif ne déclenche de règle du catalogue.
Tableau complet, extraits d'événements et sorties attendues :
`production/02-preuves-tests.md` ; mesures :
`configs/tests/resultats/apres-attaque.csv` et `apres-benin.csv`.

## 8. Limites et points restants

- Les tableaux de bord (annexe B) restent à produire, avec l'indexation des alertes.
- La mesure des faux positifs porte sur un corpus écrit pour le TP (49 + 25
  événements) ; la semaine type du pack formateur M9 (`lab/jeux-ACX401.1-M9/`,
  3212 lignes, 16 étiquettes) reste à rejouer.
- L'exception svc-backup (100199) est corrigée dans les règles livrées mais la mesure
  sur la VM n'a pas été relancée : 2 faux positifs encore comptés dans
  `apres-benin.csv`.
- Les sorties brutes de `wazuh-logtest` ne sont pas encore archivées dans
  `configs/preuves/`.
- Les règles Sigma sont validées par leurs équivalents Wazuh ; le test sur un poste
  Windows avec `actions-test-sigma.ps1` n'a pas été fait.

## 9. Auto-évaluation par la grille du livre

| Critère | Points | Évaluation | Points obtenus |
|---|---|---|---|
| Couverture | 4 | 10 cas d'usage (6 du TP9.2, VPN, 3 Sigma), 13 colonnes exactes | 4 / 4 |
| Qualité technique | 6 | Règles et décodeurs testés, syntaxe Wazuh 4.12 validée, 10/10 cas détectés | 5 / 6 |
| Exploitabilité | 5 | Procédure, délai, propriétaire, revue renseignés ; dashboards manquants | 3 / 5 |
| Mesure | 3 | Mesure avant/après chiffrée (15 -> 2 FP) ; semaine type à rejouer | 2 / 3 |
| Présentation | 2 | Livrable MD/HTML/DOCX, schémas, guide de montage ; captures absentes | 1,5 / 2 |
| **Total** | **20** | | **15,5 / 20** |

## Dépôt de vérification

https://github.com/michelleroseefowa/SECURITE-AVANCEE/tree/main/TP%2012-SECURITE

Tous les fichiers cités sont dans le dossier `TP 12-SECURITE/` de ce dépôt.
