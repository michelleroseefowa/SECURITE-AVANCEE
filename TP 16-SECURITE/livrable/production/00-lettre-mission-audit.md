# Lettre de mission - audit final de conformité CamTrust Bank

Auteure : FOWA NJAMI MICHELLE ROSEE. Date : 02/01/2027.
Principe : aucun test technique sans autorisation écrite (loi n° 2010/012 relative à la
cybersécurité et à la cybercriminalité au Cameroun). L'auditrice reste indépendante de
ce qu'elle audite : elle ne corrige pas les équipements pendant l'audit.

| Rubrique | Contenu |
|---|---|
| Commanditaire | Directeur des systèmes d'information (DSI) de CamTrust Bank, sur demande du comité des risques |
| Auditrice | FOWA NJAMI MICHELLE ROSEE, poste source 10.255.0.250 (MGMT) |
| Périmètre | 40 routeurs d'agence (20 Cisco IOSv, 20 VyOS), dépôt de configurations `infra-camtrust`, chaîne Ansible/Oxidized/Batfish, SIEM Wazuh `10.10.99.30` |
| Hors périmètre | Serveurs métier, postes clients, applications bancaires, réseau des trois nouvelles agences avant mise en service |
| Référentiel | PSSI CamTrust Bank (M1), matrice de flux (M4), guide NSA 2022 (§ 3 intégrité des équipements), ISO/IEC 27001:2022 annexes A.5.9, A.5.12, A.5.15, A.8.8, A.8.9, A.8.13, A.8.15, A.8.16, A.8.20, A.8.22, A.8.32, support de cours chapitre 16 |
| Calendrier | Lettre signée le [date] ; collecte du [date] au [date] ; restitution le [date] ; rapport remis le [date] ; suivi du plan d'action sous 30 jours |
| Travaux autorisés | Revue documentaire du dépôt ; lecture des configurations et journaux ; exécution des playbooks de contrôle en lecture seule (`02-conformite.yml`) ; interrogation de Batfish ; interrogation du SIEM ; entretien avec l'exploitant réseau |
| Travaux interdits | Modification de configuration sur les équipements de production, tests d'intrusion, attaque par dictionnaire, déni de service, copie de données clients, interception de trafic en production |
| Preuves | Chaque constat est étayé par une capture, un rapport d'outil, un commit Git ou un document, avec la date et l'auteur |
| Confidentialité | Rapport classé « interne », diffusé au DSI, au RSSI et au comité des risques |
| Contact d'urgence | RSSI de CamTrust Bank ; arrêt immédiat de l'audit en cas d'anomalie de service |

## Les six étapes suivies

| Étape | Contenu |
|---|---|
| 1. Lettre de mission | Périmètre, référentiel, calendrier, autorisations écrites (ce document) |
| 2. Collecte | Entretiens, documents, configurations, résultats Ansible/Oxidized/Batfish/Wazuh |
| 3. Analyse | Écart par rapport au référentiel, risque, gravité, note par contrôle |
| 4. Restitution | Réunion avec le DSI, le RSSI et l'exploitant ; validation des constats |
| 5. Rapport | Synthèse pour la direction, constats détaillés, recommandations priorisées (`02-rapport-audit-final.md`) |
| 6. Suivi | Plan d'action avec responsable, délai, preuve attendue (`03-plan-action-audit.csv`) |

Signature du commanditaire (DSI) : ______________________  Date : __________

Signature de l'auditrice : ______________________  Date : __________
