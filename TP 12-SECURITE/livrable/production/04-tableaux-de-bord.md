# Les deux tableaux de bord - CamTrust Bank

FOWA NJAMI MICHELLE ROSEE. Date : 24/12/2026.

Les deux tableaux de bord sont construits à partir des alertes réelles du manager Wazuh
(`/var/ossec/logs/alerts/alerts.json`, 38 alertes CamTrust dont 13 alertes du catalogue),
exportées dans `configs/preuves/alertes-manager-camtrust.json`. Les images sont dans
`livrable/captures/`. Le script de génération est `tools/tableaux_de_bord.py` et la
définition des panneaux est dans `configs/dashboards/definition-tableaux-de-bord.json`.

L'interface web Wazuh (indexeur, Filebeat, dashboard) n'a pas été démarrée sur la VM :
avec 4 Go de mémoire, l'indexeur et le dashboard ne tiennent pas en même temps que le
manager. Les vues ci-dessous sont donc dessinées directement à partir des alertes du
manager, avec les mêmes indicateurs et les mêmes requêtes que celles prévues pour
l'interface.

## Tableau de bord 1 - Vue analyste N1

![Tableau de bord 1 - vue analyste N1](../captures/tableau-de-bord-1-analyste-n1.png)

| Panneau | Type | Requête ou filtre | Utilité |
|---|---|---|---|
| Alertes par règle | Histogramme | `rule.groups:camtrust` et `rule.id:(100101 ... 100203)`, regroupé par `rule.id` | Voir quel cas d'usage se déclenche |
| Répartition par gravité | Anneau | `rule.groups:camtrust`, regroupé par `rule.level` (12, 9-10, 8) | Prioriser |
| Top IP sources | Barres | `rule.groups:camtrust`, terme `data.srcip` | Voir les sources d'attaque |
| Dernières alertes | Table | `rule.groups:camtrust`, colonnes heure, règle, description, `srcip` | Prise en main |
| Alertes par emplacement | Barres | `rule.groups:camtrust`, regroupé par `location` | Voir le journal d'origine |

## Tableau de bord 2 - Faux positifs et santé des sources

![Tableau de bord 2 - faux positifs et santé des sources](../captures/tableau-de-bord-2-fp-sante-sources.png)

| Panneau | Type | Requête ou filtre | Utilité |
|---|---|---|---|
| Compteurs | Cartes | faux positifs restants, alertes catalogue, cas détectés, exceptions | Vue d'ensemble |
| Mesure avant / après | Barres | 15 -> 0 faux positif sur 49 événements bénins | Rappel du TP9.3 |
| Alertes par emplacement | Barres | `rule.groups:camtrust`, regroupé par `location` | Voir la source qui produit les alertes |
| Événements collectés par source | Barres | comptage par fichier (`auth.log` 34, `vpn.log` 25, `cbs.log` 11, `audit.log` 3, `syslog` 1) | Vérifier que chaque source écrit |
| Santé des sources | Table | état et nombre d'événements par source | Détecter une source silencieuse (cas C12-04) |

Aucune source silencieuse : les 5 journaux alimentent le manager.
