# Politique de sécurité des objets connectés - CamTrust Bank

Version 1.0 - [date] - Rédigée pour le RSSI, à approuver par la Direction générale.
Fichier de référence : ce document s'applique tel quel dans les services achats, moyens généraux et
informatique.

## 1. Champ d'application

Tout équipement connecté qui n'est ni un poste de travail ni un serveur : caméras IP, sondes,
automates, capteurs, équipements de bâtiment, badges, imprimantes connectées, objets des
prestataires. La politique couvre toutes les agences, le siège et les sous-traitants. Un objet
acheté, loué ou fourni entre dans le champ dès qu'il se raccorde au réseau de la banque.

## 2. Rôles et responsabilités

| Rôle | Qui | Ce qu'il fait |
|---|---|---|
| Propriétaire | Direction métier qui exprime le besoin | Décide de l'achat, finance, assume le risque résiduel |
| Exploitant | Moyens généraux | Installe, gère les comptes, applique les mises à jour, retire les objets |
| Prestataire | Fournisseur ou intégrateur | Documente, maintient, intervient à distance par le bastion, sous contrat |
| RSSI | Sécurité | Cadre, valide les exceptions, surveille, audite ; peut bloquer un raccordement |
| Informatique | DSI | Héberge les services, applique la segmentation, fournit bastion et SIEM |

## 3. Règles d'achat

- Aucun bon de commande d'objet connecté sans la **checklist d'achat** remplie et l'avis du RSSI.
- Exigences minimales : identifiants uniques et modifiables, mises à jour signées et durée de
  support annoncée, pas de cloud du fabricant obligatoire, protocoles locaux documentés
  (RTSP/ONVIF), journalisation, possibilité de désactiver les services inutiles.
- Le fournisseur remet la documentation de sécurité et une adresse de signalement.
- Tout matériel refusé est motivé par écrit.

## 4. Mise en service - les huit étapes

Aucun objet ne se raccorde au réseau avant les étapes 1 à 4.

1. **Inventaire et classement** : qui l'utilise, à quoi il sert, quelles données il traite.
2. **Vérification de l'achat** : checklist, contrat, documentation, support.
3. **Segmentation et adressage** : VLAN dédié, passerelle du segment, jamais d'accès Internet direct.
4. **Durcissement avant raccordement** : mots de passe uniques, services inutiles coupés,
   micrologiciel à jour.
5. **Comptes et certificats** : compte nominatif, TLS pour les objets qui le supportent.
6. **Journalisation et supervision** : flux vers le collecteur, alertes connues du RSSI.
7. **Tests de recette** : flux autorisés, refus des flux non prévus, alerte de détection.
8. **Registre et formation** : fiche d'inventaire, étiquette, formation de l'exploitant, revue annuelle.

## 5. Interdits

- Redirection de port (NAT) vers un objet, même temporaire.
- Accès cellulaire (4G/5G) non déclaré.
- Cloud du fabricant sans décision écrite du RSSI.
- Identifiants d'usine conservés, comptes partagés, mots de passe dans un document ou un script.
- Télémaintenance hors du bastion.
- Branchement d'un objet sur le réseau des postes ou des guichets.

Toute dérogation est écrite, datée, limitée dans le temps, signée par le RSSI et revue.

## 6. Télémaintenance

Uniquement par le bastion d'administration, avec compte nominatif, journalisation de la session,
fenêtre validée et présence de l'exploitant. Le prestataire n'obtient jamais d'accès direct aux
objets ni de compte partagé.

## 7. Surveillance

Les flux des zones IoT et OT sont journalisés et envoyés au SIEM. Sont alertés : un objet qui
cherche Internet, une écriture Modbus hors station d'ingénierie, une nouvelle source, une sonde
muette. L'exploitant est prévenu, le RSSI traite l'alerte et décide de l'isolement. Les refus sont
revus chaque mois, la matrice de flux chaque année.

## 8. Fin de vie

Retrait du réseau d'abord, puis effacement des données (supports locaux et cloud), suppression des
comptes, désactivation des radios. Le registre est mis à jour et le matériel rejoint la filière de
recyclage. Un objet dont le support fabricant est terminé entre dans un plan de remplacement sous
six mois, ou fait l'objet d'une exception signée du RSSI.

## 9. Cadre légal

La loi n° 2010/012 (cybersécurité et cybercriminalité), la loi n° 2010/013 (communications
électroniques) et la loi n° 2024/017 (protection des données personnelles) encadrent ces
traitements. Les images des caméras et les journaux peuvent contenir des données personnelles :
finalité limitée, conservation bornée, accès restreint et tracé. Tout incident est signalé au RSSI,
qui saisit les autorités compétentes. En cas de doute, le service juridique tranche.

---

Approuvée par : ______________________ (RSSI)   Date : __________
