**FOWA NJAMI MICHELLE ROSEE - Chapitre 15 : Réponse à incident et forensique réseau**

Dépôt : https://github.com/michelleroseefowa/SECURITE-AVANCEE - dossier du TP : https://github.com/michelleroseefowa/SECURITE-AVANCEE/tree/main/TP%2015-SECURITE

# TP15.1 - Exercice sur table : la cellule de crise

Scénario : rançongiciel à l'agence CamTrust de Garoua, vendredi 25, jour de paie. Rôles tenus : directrice générale (DG), RSSI, administrateur réseau, juriste et délégué à la protection des données (DPO), responsable de la communication, responsable des opérations d'agence. Toute décision est inscrite à la main courante avec son heure, son auteur et sa justification.

## Main courante

| Heure | Auteur | Décision | Justification |
|---|---|---|---|
| 08:00 | DG | Ouverture de la cellule de crise et de la main courante. RSSI pilote technique, communication porte-parole unique. | Un seul décideur, une seule voix, chaque décision tracée. |
| 08:05 | RSSI | Confinement : coupure du lien WAN et du VPN de Garoua. Les VLAN internes restent en place. | Isoler l'agence sans détruire la mémoire ni les journaux. |
| 08:10 | Admin réseau | Isolement des postes par l'EDR (quarantaine réseau). Aucun poste n'est éteint ni formaté. | L'extinction efface les connexions et la clé de chiffrement éventuelle (RFC 3227). |
| 08:15 | Admin réseau | Blocage du compte prestataire dans l'annuaire, arrêt de ses sessions actives. | Compte utilisé la nuit selon les journaux. |
| 08:20 | Juriste / DPO | Ouverture du registre des preuves et de la chaîne de possession. Conservation des originaux, travail sur copies, empreinte SHA-256 à la collecte. | Preuve intègre, authentique et traçable. |
| 08:25 | RSSI | Collecte des artéfacts (Velociraptor) sur le serveur de fichiers et deux postes, et récupération des journaux distants. | Collecter du plus volatil au plus durable, avant toute remise en service. |
| 08:30 | Communication | Message interne n°1 : ne pas éteindre, ne pas publier de photo, signaler toute anomalie au RSSI. | Éviter la propagation et les rumeurs. |
| 08:35 | DG | Aucune communication externe hors du porte-parole. Pas de déclaration avant les faits établis. | Ne pas spéculer, protéger l'enquête. |
| 09:30 | DG | Activation du PCA : paie traitée depuis Douala par le VPN et les postes de secours. À Garoua, retraits d'urgence en mode papier avec contrôle a posteriori. | Les salaires de trois administrations doivent partir avant midi. |
| 09:35 | RSSI | Le VPN vers Douala est limité au flux de paie. Aucun pont entre le LAN de Garoua et le siège. | Empêcher la propagation de l'agence vers Douala. |
| 09:40 | Admin réseau | Contrôle d'intégrité des postes de secours et du serveur de paie de Douala. Changement des mots de passe de paie. | Ne pas réutiliser des secrets peut-être volés. |
| 09:45 | Juriste / DPO | Information factuelle des trois administrations clientes : incident informatique, paie traitée depuis Douala, aucune perte de données confirmée à ce stade. | Tenir informés les clients concernés sans rien promettre. |
| 09:50 | DG | Aucune promesse de délai de rétablissement. Prochain point à 11 h. | On ne promet pas ce que l'on ne sait pas encore. |
| 11:00 | DG, après avis juriste et assureur | Refus de payer la rançon. Aucune négociation directe. | Pas de garantie de récupération, financement de la criminalité, avis de l'assureur. |
| 11:05 | Juriste / DPO | Évaluation de la violation de données : exfiltration probable de données clients. Ouverture du registre des violations. Notification à l'autorité de protection et, selon le risque, aux personnes concernées ; délais à vérifier dans la loi n° 2024/017 et ses décrets. | Obligation légale de notification. |
| 11:10 | Communication | Message presse unique. L'accueil répond : « je vous transmets au service concerné ». | Une seule voix, des faits, un prochain rendez-vous. |
| 11:15 | RSSI | Conserver la preuve de la menace : message de rançon, capture d'écran, empreinte SHA-256. Informer l'assureur. | Preuve recevable et activation de la garantie cyber. |
| 11:20 | Juriste / DPO | Préparation de la plainte avec un officier de police judiciaire. | Conserver la voie pénale et l'expertise. |
| 16:00 | RSSI | Extension du périmètre au siège de Douala : analyse des journaux du compte prestataire pour mardi. Gel du compte sur tout l'annuaire. | Le même compte a servi au siège : le siège est peut-être touché. |
| 16:05 | Admin réseau | Rotation des secrets : compte prestataire, comptes d'administration utilisés pendant la période, comptes de service de l'agence, clés d'API du SOAR. Si l'annuaire est touché, KRBTGT renouvelé deux fois avec un intervalle. | Les comptes et secrets volés permettent à l'attaquant de revenir. |
| 16:10 | RSSI | Isolement du serveur de sauvegarde. Vérification de la copie hors ligne de la veille de l'exfiltration. Aucune restauration avant l'éradication. | Ne pas restaurer une sauvegarde infectée. |
| 16:15 | Juriste / DPO | Notifications : autorité de protection des données, CIRT national (ANTIC), régulateur bancaire, assureur. Notification complétée avec les faits nouveaux. | Obligations envers l'autorité, le régulateur et l'assureur. |
| 16:20 | DG | Message interne n°4 et message aux clients. Point de situation à 18 h. Retour d'expérience planifié. | Tenir les publics informés et préparer l'amélioration continue. |

## Messages rédigés (vérifiés par le juriste)

| Tour | Message |
|---|---|
| 1 - interne | « Un incident informatique touche l'agence de Garoua. Ne pas éteindre les postes, ne pas les débrancher, ne pas publier de photos. Contactez le RSSI pour toute anomalie. L'accueil des clients est maintenu selon les consignes. » |
| 2 - interne | « La paie des trois administrations sera traitée depuis Douala avant midi. Les opérations courantes se font en mode dégradé. Ne communiquez aucun délai de rétablissement. » |
| 3 - interne | « Nous confirmons que des données ont probablement été copiées. La direction a décidé de ne pas payer. Ne répondez pas à la presse : transmettez au service communication. » |
| 3 - presse | « CamTrust Bank traite un incident informatique sur son agence de Garoua. Les dépôts des clients ne sont pas affectés. La paie des clients concernés est traitée depuis Douala. Une enquête est en cours avec les autorités. Nous ne commenterons pas les données concernées avant vérification. Prochain point : aujourd'hui à 16 h. » |
| 4 - interne | « Le périmètre s'étend au siège. Changez les mots de passe des comptes concernés et n'utilisez plus les anciens. Signalez toute anomalie au RSSI. » |
| 4 - clients | « Un incident informatique a touché nos systèmes. Vos dépôts sont en sécurité. Vos paiements sont traités depuis notre site de Douala. Si vos données personnelles sont concernées, vous serez informés selon la procédure légale. » |

## Documents manquants identifiés

- Procédure de réponse par type d'incident (rançongiciel, fuite de données, compte compromis), avec actions de confinement pré-autorisées.
- Annuaire de crise (membres, suppléants, contacts hors du système compromis) et moyens de communication de secours.
- Modèles de messages validés à l'avance : interne, clients, presse, autorité, assureur.
- Modèle de notification de violation et registre des violations.
- Formulaire de chaîne de possession, procédure de collecte (ordre de volatilité, SHA-256) et coffre pour les supports.
- PCA et PRA avec RTO et RPO signés par les métiers.
- Politique de sauvegarde 3-2-1-1-0 et calendrier de tests de restauration.
- Inventaire des comptes de service, des prestataires et des secrets (clés d'API, KRBTGT).
- Liste des contacts : assureur, expert judiciaire, CIRT national (ANTIC), autorité de protection.
- Consigne « ne pas éteindre, isoler, appeler le SOC » affichée dans les salles ; règle des faits et porte-parole unique.
- Main courante type et calendrier des points de situation.

# TP15.2 - L'enquête technique

Lab PNETLab `TP15` : FW-OPNSENSE, SIEM-WAZUH (10.30.10.10), THEHIVE (10.30.10.30), ARKIME (10.30.10.31), VELOCIRAPTOR (10.30.10.32), FILE-SRV (10.30.10.20), BACKUP-SRV (10.30.10.40), PC-GUICHET1/2 (10.30.10.50/51), PC-QUARANTAINE (10.30.250.50). Schéma et accès : `lab/TOPOLOGIE-TP15.md`.

> Captures à produire : C06, C07, C13 à C18 (voir `lab/CAPTURES-A-FAIRE.md`). À compléter avec les traces du formateur (TheHive, SIEM, Arkime, résultats Velociraptor).

# TP15.3 - Confiner et restaurer

Procédures : `configs/tp12.3/regles-quarantaine-opnsense.md` (interface QUAR de FW-OPNSENSE, 10.30.250.1/24), `configs/tp12.3/rotation-secrets.md`, `configs/tp12.3/restauration-verification.md`. Commandes par machine : `configs/machines/CONFIGS-MACHINES.md`.

> Captures à produire : C02 à C05, C08 à C12, C19 à C22 (voir `lab/CAPTURES-A-FAIRE.md`). À compléter avec les preuves du lab (OPNsense, poste de test PC-QUARANTAINE, VM de restauration, agent FIM).
