# Étude de cas Equifax (2017) - leçons pour l'automatisation réseau

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise à jour : 02/01/2027.

## Chronologie des faits établis

| Date | Fait | Source publique |
|---|---|---|
| 7 mars 2017 | Publication de CVE-2017-5638 (Apache Struts 2, exécution de code à distance, CVSS 10,0). Le correctif sort le même jour. | Avis Apache, rapport du Congrès américain |
| Mars-avril 2017 | Le serveur de litige (ACIS) n'est pas corrigé. La procédure existe, la responsabilité de l'équipe sécurité n'est pas claire. | Rapport Mandiant, auditions |
| 13 mai 2017 | Premier accès non autorisé au serveur de litige par la faille Struts. | Rapport Mandiant |
| Mai-juillet 2017 | Exfiltration de données personnelles (noms, dates de naissance, numéros de sécurité sociale, permis, cartes de crédit pour une partie). | Rapport Mandiant |
| 29 juillet 2017 | Fin de l'accès malveillant, découverte par l'équipe sécurité. | Rapport Mandiant |
| 7 septembre 2017 | Annonce publique : environ 147 millions de personnes concernées (chiffre initial 143 millions). | Communiqué Equifax |
| Septembre 2017 | Démission du PDG et du RSSI. Sanctions de l'autorité britannique (ICO) en 2018, accord amiable aux États-Unis en 2019 (jusqu'à 425 à 700 millions de dollars). | ICO, FTC |

## Trois défaillances d'organisation, pas seulement une faille technique

1. **Inventaire incomplet et surveillance non fiable.** Le certificat TLS d'inspection du trafic était expiré depuis environ 10 mois, ce qui empêchait la détection de l'exfiltration. Un inventaire des actifs et des certificats à jour aurait rendu le problème visible. La faille Struts elle-même n'était pas répertoriée de façon actionnable sur ce serveur.
2. **Correctif non appliqué sans contrôle automatique.** Le correctif existait le jour de l'avis. Rien ne vérifiait, de façon répétable et prouvable, que chaque serveur exposé avait la version corrigée. Un scan de conformité ou une gestion de configuration automatisée aurait signalé l'écart en heures, pas en mois.
3. **Absence de détection du trafic sortant.** Les données ont quitté le réseau par des flux chiffrés non analysés pendant des semaines. Sans analyse des flux et sans alerte sur un volume sortant anormal, l'exfiltration est restée invisible.

## Ce que CamTrust Bank transpose

| Défaillance Equifax | Contre-mesure au chapitre 16 | Preuve attendue |
|---|---|---|
| Inventaire des actifs incomplet | Inventaire unique des 40 routeurs en CSV, génère Ansible et Oxidized ; toute agence absente est vue par le contrôle de conformité | `configs/inventaire/routeurs.csv`, rapport 40/40 |
| Correctif disponible non appliqué | Politique de vulnérabilités avec délais et registre CVE ; version cible contrôlée par `02-conformite.yml` | registre, rapport de conformité, commits Git |
| Modification non contrôlée | Tout changement passe par Git et Batfish ; un changement manuel hors fenêtre alerte le SIEM | commits Oxidized, alerte Wazuh 100401 |
| Surveillance du trafic sortant défaillante | Matrice de flux M4 vérifiée par Batfish avant déploiement ; collecte syslog et alertes Wazuh | rapports Batfish, alertes SIEM |
| Procédure inconnue des équipes | Playbooks relus, testés à blanc, idempotents, documentés dans le README | captures C01 à C14 |

## Ce que le cas Equifax ne dit pas

Le cas Equifax ne montre pas qu'un outil aurait tout empêché. Les outils n'ont de valeur que
si l'inventaire est complet, si les délais sont tenus et si quelqu'un répond aux alertes.
L'audit final de CamTrust mesure précisément ces trois points, pas seulement la présence
d'outils.
