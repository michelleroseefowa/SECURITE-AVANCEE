# Politique de gestion des vulnérabilités et des correctifs - équipements réseau

CamTrust Bank - approuvée par le RSSI. Version 1.0, 02/01/2027.
Périmètre : 40 routeurs d'agence (Cisco IOSv, VyOS), pare-feux de zones et équipements
d'administration associés (Ansible, dépôt Git, Oxidized, Batfish, Wazuh).
Références : PSSI CamTrust (M1), guide NSA 2022 sur la sécurité des équipements réseau
(§ 3, intégrité des équipements), référentiels CIS, catalogue KEV de la CISA.

## 1. Objectif

Connaître chaque équipement et sa version, recevoir les avis éditeur, décider vite,
corriger dans un délai tenu, et prouver la correction. Un équipement dont la version
n'est pas connue est traité comme vulnérable.

Intégrité des équipements (guide NSA, § 3) : vérifier que le système et les micrologiciels
sont authentiques (empreintes publiées par le fabricant, démarrage sécurisé quand il
existe) et que la configuration en cours correspond à celle qui est approuvée (contrôle
par Oxidized et Ansible).

## 2. Sources d'information

| Source | Usage | Fréquence |
|---|---|---|
| Avis Cisco Security Advisories (CVE, notation CVSS, versions corrigées) | Veille routeurs IOS/IOS XE | quotidienne, flux RSS / courriel |
| Avis VyOS (notes de version, failles de composants : OpenSSH, strongSwan) | Veille VyOS | hebdomadaire |
| NVD / MITRE CVE | Vérification de la gravité | à chaque avis |
| Catalogue KEV de la CISA | Priorisation : vulnérabilité réellement exploitée | à chaque avis, consultation KEV |
| CERT-FR | Alerte nationale, priorisation | selon publication |
| Inventaire Ansible (`version_cible`) et sortie `show version` / `show version` VyOS, collecte Oxidized | État réel des versions | mensuelle et à chaque changement |

L'exploitant qui reçoit un avis l'enregistre dans `registre-vulnerabilites.csv` sous 1 jour
ouvré. Le RSSI qualifie la criticité sous 2 jours ouvrés, sans attendre l'ordre de grandeur
du CVSS quand la CVE est dans le catalogue KEV.

## 3. Délais de correction (engagements)

| Criticité | Base | Délai de correction |
|---|---|---|
| Critique | CVSS >= 9,0 ou présence dans le catalogue KEV (exploitation active) | 72 heures, ou mesure de contournement sous 24 h |
| Élevée | CVSS 7,0 à 8,9 | 14 jours |
| Moyenne | CVSS 4,0 à 6,9 | 30 jours |
| Faible | CVSS < 4,0 | 90 jours ou prochaine fenêtre de maintenance |

Si le délai ne peut pas être tenu (pas de version corrigée, pas de fenêtre), le registre
porte une mesure de contournement, un responsable et une nouvelle date. Une exception
sans mesure de contournement est refusée.

## 4. Processus

1. **Détecter** : avis éditeur, scan de version ou test de configuration (Batfish).
2. **Qualifier** : CVE, CVSS, présence KEV, équipements touchés (via l'inventaire),
   exposition réelle (le plan d'administration n'est pas exposé sur Internet, ce qui peut
   réduire l'urgence sans supprimer le risque).
3. **Décider** : corriger, contourner, accepter. Toute acceptation est signée par le RSSI
   et datée.
4. **Tester** : version corrigée dans le lab (routeur témoin), politique Batfish, test
   de non-régression des flux.
5. **Déployer** : Ansible en lot par région, avec sauvegarde avant modification, hors
   heures ouvrées (fenêtre de changement déclarée dans `fenetres-changement.csv`).
6. **Vérifier** : `02-conformite.yml`, `show version`, alerte Wazuh, capture.
7. **Clore** : le registre porte la preuve (ticket, capture, commit Git) et la date.

## 5. Cas des équipements en fin de support

Un modèle ou une version sans support éditeur est remplacé dans un délai de 6 mois.
D'ici là, il est isolé dans une zone filtrée, sans accès Internet, et listé comme
risque accepté au comité.

## 6. Indicateurs mensuels (RSSI)

- Délai moyen de correction par criticité (jours).
- Pourcentage de correctifs critiques appliqués dans le délai (cible : 100 %).
- Portion des vulnérabilités critiques qui figuraient au catalogue KEV.
- Nombre d'équipements dont la version diffère de la version cible.
- Nombre de vulnérabilités ouvertes hors délai, avec mesure de contournement.

## 7. Preuves attendues pour l'audit

- `registre-vulnerabilites.csv` à jour, avec la colonne KEV ;
- tickets de changement et fenêtres déclarées ;
- commits Git des configurations corrigées et rapports Batfish ;
- captures de `show version` et du rapport de conformité ;
- relevé des empreintes des images système des équipements.
