# Deux tableaux de bord Wazuh - spécification et état

Auteur : FOWA NJAMI MICHELLE ROSEE. Date : 24/12/2026.

État : **non produits**. La VM a Wazuh 4.12.0 installé (manager actif), mais
`wazuh-indexer`, `wazuh-dashboard` et `filebeat` sont encore `inactive` (arrêtés), et
les `localfile` ne sont pas encore ajoutés à `ossec.conf`. Aucune alerte réelle n'a
donc encore été indexée, aucune capture n'existe. Ce document fixe la spécification
des deux tableaux de bord à créer pour que la suite soit rapide.

## Tableau de bord 1 - CamTrust : vue analyste N1

But : traiter les alertes du jour par gravité et par règle.

| Panneau | Type | Requête ou filtre | Utilité |
|---|---|---|---|
| Alertes du jour par règle | Histogramme | `rule.groups:camtrust` sur 24 h, regroupé par `rule.id` | Voir quel cas d'usage se déclenche |
| Répartition par gravité | Camembert | `rule.groups:camtrust`, regroupé par `rule.level` | Prioriser |
| Top 10 IP sources | Table | `rule.groups:camtrust`, termes `srcip`, 10 premiers | Voir les sources d'attaque |
| Chronologie des alertes | Courbe (timeseries) | `rule.groups:camtrust` par `rule.level` | Repérer les pics |
| Dernières alertes | Table | `rule.groups:camtrust`, colonnes heure, règle, description, `srcip` | Prise en main |

## Tableau de bord 2 - CamTrust : faux positifs et santé des sources

But : suivre le réglage (TP9.3) et la couverture des journaux.

| Panneau | Type | Requête ou filtre | Utilité |
|---|---|---|---|
| Exceptions déclenchées | Compteur | `rule.id:100199 OR rule.id:100299` | Compter les exceptions |
| Alertes par emplacement | Histogramme | `rule.groups:camtrust`, regroupé par `location` | Voir la source qui produit les alertes |
| Événements par source | Histogramme | `location:/var/log/camtrust/*`, `auth.log`, `syslog`, `audit.log` | Vérifier que chaque source écrit |
| Sources silencieuses | Table | comptage par `location` sur 24 h comparé à la veille | Détecter un arrêt de journalisation (cas C12-04) |
| Mesure avant/après | Texte (Markdown) | 15 FP -> 2 FP (-87 %) | Rappel de la mesure du TP9.3 |

## Ce qu'il reste à faire pour les produire

1. Ajouter les `localfile` (voir `configs/wazuh/ossec.conf.extrait`) dans
   `/var/ossec/etc/ossec.conf`, créer `/var/log/camtrust/{vpn,cbs}.log`.
2. Démarrer et sécuriser `wazuh-indexer` (mot de passe, certificats), `filebeat`, puis
   `wazuh-dashboard`.
3. Rejouer le corpus d'attaque sur la VM pour produire des alertes réelles.
4. Créer les deux tableaux de bord dans l'interface (Saved Objects), exporter les
   NDJSON dans `configs/dashboards/` et joindre les captures dans `livrable/captures/`.
