**FOWA NJAMI MICHELLE ROSEE - Chapitre 15 : Rapport d'incident et retour d'expérience**

# Rapport d'incident - Rançongiciel, agence CamTrust de Garoua

Classification : TLP:AMBER. Date de l'incident : vendredi 25. Périmètre : agence de Garoua et siège de Douala. Dépôt : https://github.com/michelleroseefowa/SECURITE-AVANCEE/tree/main/TP%2015-SECURITE

## 1. Résumé pour la direction

Le vendredi 25 au matin, jour de paie, les postes des guichetiers de Garoua étaient bloqués par un message de rançon et le serveur de fichiers de l'agence était chiffré. Les journaux montrent qu'un compte de prestataire a été utilisé la nuit et qu'un volume important est sorti vers l'extérieur le mercredi soir. Les attaquants menacent de publier des données clients.

La cellule de crise s'est réunie à 8 h. L'agence a été isolée sans extinction ni formatage des postes. La paie des trois administrations clientes a été traitée depuis Douala. La rançon a été refusée, après avis du juriste et de l'assureur. Les obligations de notification ont été ouvertes. L'enquête technique et la restauration restent à confirmer par les preuves (TP12.2 et TP12.3).

## 2. Chronologie (heure UTC+1)

| Heure | Source | Événement | Preuve | Statut |
|---|---|---|---|---|
| Mardi (soirée) | SIEM (injection tour 4) | Le compte prestataire a aussi servi au siège de Douala. | Identifiant d'authentification au bastion | À confirmer par les journaux |
| Mercredi 23, soirée | Journaux réseau | Volume important sorti vers l'extérieur. | Capture Arkime, flux sortant | Prouvé par les journaux, destination à confirmer |
| Nuit du jeudi 24 au vendredi 25 | Journaux | Compte prestataire utilisé la nuit. | Événement d'authentification | Prouvé par les journaux |
| Vendredi 25, 07:30 | Témoins | Postes bloqués par le message de rançon, serveur de fichiers chiffré. | Capture d'écran, artéfacts Velociraptor | Prouvé |
| 08:00 | DG | Ouverture de la cellule de crise et de la main courante. | Main courante | Prouvé |
| 08:05 | RSSI | Coupure du WAN et du VPN de Garoua, sans extinction des postes. | Journal OPNsense | Prouvé |
| 08:10-08:15 | Admin réseau | Isolement des postes par l'EDR, blocage du compte prestataire. | Console EDR, journal d'annuaire | Prouvé |
| 08:20-08:25 | Juriste / RSSI | Ouverture de la chaîne de possession, collecte des artéfacts et journaux. | Registre des preuves | Prouvé |
| 09:30-09:50 | DG, RSSI, opérations | Paie traitée depuis Douala, mode dégradé papier à Garoua, information des trois administrations. | Main courante, journaux de paie | Prouvé |
| 11:00 | DG | Refus de payer la rançon, pas de négociation. | Main courante | Prouvé |
| 11:05-11:15 | Juriste / Communication | Évaluation de la violation de données, message presse unique, plainte préparée. | Registre des violations, message | Prouvé |
| 16:00-16:20 | RSSI, Admin, Juriste | Extension au siège, rotation des secrets, isolement de la sauvegarde, notifications. | Main courante, tickets de rotation | Prouvé |

## 3. Cause racine

Cause la plus probable : l'utilisation d'un **compte de prestataire compromis** pour entrer sur le réseau de l'agence, puis un déplacement vers le serveur de fichiers la nuit, l'exfiltration le mercredi soir et le déclenchement du chiffrement avant 7 h 30 le vendredi. Point d'entrée précis, chemin de déplacement et heure exacte du chiffrement à confirmer par les artéfacts Velociraptor, la capture Arkime et les journaux SIEM (TP12.2). Cause de fond : absence de rotation des secrets, absence d'inventaire des comptes prestataires, et sauvegardes joignables depuis le domaine.

## 4. Impact

| Domaine | Impact |
|---|---|
| Métier | Agence de Garoua arrêtée le matin ; paie de trois administrations clientes due avant midi ; service client dégradé. |
| Données | Serveur de fichiers de l'agence chiffré ; exfiltration probable de données clients le mercredi soir ; menace de publication. |
| Financier (estimation de travail, FCFA) | Perte d'exploitation agence (10 agents x 2 jours x 20 000) : 400 000. Expertise forensique et restauration : 2 000 000. Assistance juridique : 1 000 000. Communication et hotline clients : 500 000. Rançon : 0 (refusée). **Total provisoire : 3 900 000**, hors amende éventuelle et perte commerciale. Montants à confirmer. |

## 5. Actions menées et heure

| Heure | Action | Auteur |
|---|---|---|
| 08:00 | Ouverture de la cellule de crise, main courante, porte-parole unique. | DG |
| 08:05 | Confinement réseau de l'agence (WAN et VPN coupés, VLAN conservés). | RSSI |
| 08:10 | Isolement des postes par l'EDR, sans extinction. | Admin réseau |
| 08:15 | Blocage du compte prestataire et arrêt de ses sessions. | Admin réseau |
| 08:20 | Chaîne de possession et collecte des preuves. | Juriste / DPO |
| 08:25 | Collecte Velociraptor et récupération des journaux distants. | RSSI |
| 09:30 | Paie traitée depuis Douala, mode dégradé papier à Garoua. | DG, opérations |
| 09:35 | VPN limité au flux de paie, aucun pont avec le LAN infecté. | RSSI |
| 11:00 | Refus de payer la rançon. | DG |
| 11:05 | Évaluation de la violation de données et registre. | Juriste / DPO |
| 11:10 | Message presse unique. | Communication |
| 16:00 | Extension du périmètre au siège, gel du compte prestataire. | RSSI |
| 16:05 | Rotation des secrets (prestataire, admin, service, clés API, KRBTGT si annuaire touché). | Admin réseau |
| 16:10 | Isolement du serveur de sauvegarde, contrôle de la copie hors ligne. | RSSI |

## 6. Obligations remplies

| Obligation | Destinataire | État |
|---|---|---|
| Notification de violation de données | Autorité de protection (loi n° 2024/017 et décrets, délais vérifiés par le DPO) | Ouverte, à compléter |
| Information des personnes à risque | Clients concernés | Prévue selon l'évaluation |
| Déclaration d'incident | CIRT national (ANTIC) | Ouverte |
| Information du régulateur | Régulateur bancaire | Ouverte |
| Déclaration à l'assureur | Assureur cyber | Faite |
| Plainte | Officier de police judiciaire | Préparée |

## 7. Retour d'expérience

**Ce qui a marché :** cellule réunie dès 8 h ; décisions tracées avec heure et auteur ; isolement sans extinction ni formatage ; refus de réinstaller avant l'enquête ; paie maintenue depuis Douala ; porte-parole unique et refus de spéculer ; refus de payer après avis juridique et de l'assureur.

**Ce qui a manqué :** annuaire de crise et numéros hors système compromis ; modèles de messages validés à l'avance ; formulaire de chaîne de possession ; consigne « ne pas éteindre » affichée ; inventaire des comptes de service et prestataires ; PCA/PRA testés avec RTO et RPO ; sauvegarde hors ligne ou immuable ; extension du périmètre au siège trop tardive (16 h) ; formation de l'accueil à la presse.

## 8. Plan d'amélioration

| Action | Responsable | Échéance |
|---|---|---|
| Rédiger la procédure de réponse par type d'incident (rançongiciel, fuite, compte compromis) | RSSI | 15 jours |
| Créer et imprimer l'annuaire de crise, tester les moyens de secours | DG | 15 jours |
| Préparer et faire valider les modèles de messages (interne, clients, presse, autorité, assureur) | Communication + Juriste | 30 jours |
| Mettre en place le formulaire de chaîne de possession, le coffre et la procédure SHA-256 | Juriste / DPO | 30 jours |
| Lister les comptes de service, prestataires et secrets, puis les renouveler | Admin réseau | 30 jours |
| Mettre en place une sauvegarde hors ligne ou immuable 3-2-1-1-0 et un test trimestriel | DSI | 60 jours |
| Définir PCA, PRA, RTO et RPO avec les métiers et les tester | DG + métiers | 60 jours |
| Afficher « ne pas éteindre, isoler, appeler le SOC » et former l'accueil | RSSI + Communication | 30 jours |
| Ajouter le siège au périmètre de chasse et automatiser l'alerte sur compte prestataire | RSSI | 60 jours |
| Exercice annuel de crise et revue du plan | DG | 12 mois |
