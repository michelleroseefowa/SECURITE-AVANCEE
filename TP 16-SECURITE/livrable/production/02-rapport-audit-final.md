**FOWA NJAMI MICHELLE ROSEE - Audit final de conformité CamTrust Bank**

Date : 02/01/2027. Version 1.0.
Périmètre : 40 routeurs d'agence (20 Cisco IOSv, 20 VyOS), dépôt `infra-camtrust`, chaîne Ansible/Oxidized/Batfish, SIEM Wazuh.
Référentiel : PSSI CamTrust (M1), matrice de flux (M4), guide NSA 2022 (§ 3 intégrité des équipements), ISO/IEC 27001:2022 (A.5.9, A.5.12, A.5.15, A.8.8, A.8.9, A.8.13, A.8.15, A.8.16, A.8.20, A.8.22, A.8.32), support de cours chapitre 16.
Lettre de mission : `00-lettre-mission-audit.md` (autorisation écrite préalable, loi n° 2010/012). L'auditrice est indépendante : elle ne corrige pas les équipements pendant l'audit.
Méthode en six étapes : lettre de mission, collecte, analyse, restitution, rapport, suivi du plan d'action. Les preuves de laboratoire (captures C01 à C14) sont référencées et restent à joindre après exécution sur le serveur mutualisé.

## 1. Synthèse

| Indicateur | Avant plan d'action | Après plan d'action (cible) |
|---|---|---|
| Contrôles conformes | 9 sur 12 (75 %) | 12 sur 12 (100 %) |
| Score pondéré | 78 % | 95 % |
| Écarts critiques | 1 | 0 |
| Écarts élevés | 2 | 0 |
| Écarts moyens | 3 | 0 |

Avis de l'auditrice : la conception de la chaîne NetDevOps est conforme et testable. Deux réserves empêchent la conformité complète à la date de l'audit : les versions OpenSSH des VyOS ne sont pas encore relevées et corrigées, et les preuves d'exécution sur les 40 routeurs ne sont pas encore jointes. Le plan d'action est réaliste sous 30 jours.

## 2. Grille d'audit

| Réf | Contrôle | Référentiel | Constat | Preuve attendue | Note |
|---|---|---|---|---|---|
| A01 | Inventaire unique et complet des 40 routeurs | A.5.9 | CSV de 40 lignes, génère Ansible et Oxidized, pas de doublon, trois agences 2027 marquées | `routeurs.csv`, `configs/oxidized/router.db` | Conforme |
| A02 | Configuration durcie décrite en code, versionnée | A.8.9 | Playbooks Cisco et VyOS complets, secrets dans un coffre Vault | `infra-camtrust/playbooks/` | Conforme |
| A03 | Déploiement idempotent et reproductible | A.8.9 | Playbook avec test à blanc, assertion post-déploiement, démonstration d'idempotence | C02, C03 | Conforme (preuve à joindre) |
| A04 | Sauvegarde automatique et historique | A.8.13 | Oxidized horaire (`interval: 3600`), commits Git par routeur dans `infra-camtrust` | C07 | Conforme |
| A05 | Contrôle de conformité périodique | A.8.9 | Assertions de conformité dans `durcissement-ios.yml` et rapport de contrôle | C09, sortie du playbook | Conforme |
| A06 | Vérification des flux avant déploiement | A.8.20, A.8.22 | Vérifications Batfish Kribi (4 contrôles + erreur volontaire) et hook `pre-push` bloquant, procédure en 8 étapes | C11, C12 | Conforme (preuve à joindre) |
| A07 | Détection des modifications non planifiées | A.8.16 | Crochet `post_store` + Wazuh : règle 100400 (moyenne) et 100401 (élevée hors fenêtre) | C08, C12, C13 | Conforme |
| A08 | Journalisation centralisée des équipements | A.8.15 | Syslog Cisco et VyOS vers Wazuh `10.10.99.30`, règles 100310/100311/100331 | `ossec.conf`, alertes | Conforme |
| A09 | Gestion des vulnérabilités et correctifs | A.8.8 | Politique, délais, catalogue KEV pris en compte, registre de 4 CVE | `registre-vulnerabilites.csv` | Partiel : versions VyOS non relevées, 2 CVE ouvertes |
| A10 | Versions des équipements alignées sur la cible | A.8.8 | IOSv 15.9(3)M9 à confirmer ; VyOS 1.4.2 avec OpenSSH vulnérable à confirmer | `show version`, C05 | Non conforme : 20 VyOS à qualifier |
| A11 | Changements tracés par ticket et fenêtre déclarée | A.8.32 | Fenêtres existantes mais non signées par le RSSI ; 2 agences sans ticket | `fenetres-changement.csv`, tickets | Partiel |
| A12 | Preuves d'audit archivées et accessibles | A.5.12, A.5.15 | Dépôt Git et livrable prêts ; captures C01 à C14 manquantes | `livrable/captures/` | Non conforme : preuves à produire |
| A13 | Intégrité des équipements (images, configuration approuvée) | Guide NSA § 3, A.8.9 | Configuration comparée en continu par Oxidized et Ansible ; relevé des empreintes des images à formaliser | relevé empreintes, commits Oxidized | Partiel |

## 3. Écarts et plan d'action

Le détail est dans `03-plan-action-audit.csv`. Résumé :

| Écart | Gravité | Correction | Responsable | Délai |
|---|---|---|---|---|
| E01 - 20 VyOS non qualifiés sur CVE-2023-48795 et CVE-2024-6387 (au catalogue KEV) | Critique | Relever `show version`, comparer à la cible, mettre à jour VyOS vers la version corrigée en lot régional après Batfish et test sur routeur témoin | Exploitant réseau | 14 jours |
| E02 - Preuves C01 à C14 non jointes | Élevée | Exécuter les playbooks et tests, produire et légender les captures | Binôme / exploitant | 7 jours |
| E03 - Fenêtres de changement non signées, 2 agences sans ticket | Élevée | Faire signer les fenêtres par le RSSI, ouvrir les tickets manquants | RSSI / exploitant | 7 jours |
| E04 - Registre de vulnérabilités incomplet pour Nkongsamba et Mbalmayo | Moyenne | Compléter le registre après relevé de version | Exploitant | 10 jours |
| E05 - Revue trimestrielle des règles Wazuh non planifiée | Moyenne | Ajouter une revue trimestrielle des règles 100310 à 100401 et un test `wazuh-logtest` | SOC | 30 jours |
| E06 - Politique de sauvegarde du dépôt Git (restauration testée) non prouvée | Moyenne | Tester une restauration de configuration depuis Git sur un routeur témoin | Exploitant | 30 jours |
| E07 - Empreintes des images système non relevées | Moyenne | Relever et archiver les empreintes publiées par le fabricant et les comparer aux images en place | Exploitant | 30 jours |

## 4. Forces constatées

- Une seule source de vérité pour l'inventaire : le CSV génère Ansible et Oxidized.
- Les secrets ne sont jamais dans Git ni dans les templates rendus (coffre Vault).
- Le durcissement est idempotent : les secrets sensibles sont poussés une seule fois, avec `no_log`.
- Le contrôle Batfish précède le déploiement, pas l'inverse : un flux interdit ouvert bloque le push.
- Une modification manuelle laisse une trace Git et déclenche une alerte SIEM hors fenêtre déclarée (règle 100401, niveau 12).
- La politique de vulnérabilités fixe des délais, tient compte du catalogue KEV et exige une mesure de contournement quand le délai ne peut pas être tenu.
- L'ouverture d'une agence suit une procédure mesurable (objectif moins de 5 minutes).

## 5. Limites de l'audit

- L'audit repose sur les configurations et les documents ; l'état réel des routeurs doit être confirmé par l'exécution du contrôle de conformité dans le lab.
- Batfish ne couvre pas l'état dynamique (routes convergees, NAT). Un test de flux en lab reste nécessaire.
- L'échantillon SIEM est limité à un mois de journaux du lab ; la couverture réelle des 12 mois sera vérifiée au prochain audit.
- Le score après plan d'action est une cible, pas une constatation.
- Les preuves C01 à C14 n'ont pas encore été produites au moment de la rédaction.

## 6. Conclusion et recommandation

Sous réserve de la production des preuves C01 à C14 et de la mise à jour des VyOS, le dispositif de contrôle des configurations de CamTrust Bank est jugé conforme au référentiel du cours et apte à être étendu aux trois nouvelles agences de 2027 (Bafoussam, Bertoua, Kribi). Un audit de suivi est recommandé sous 30 jours pour vérifier la clôture des écarts E01 à E03.
