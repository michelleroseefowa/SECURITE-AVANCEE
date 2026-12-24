# Mesure des faux positifs - CamTrust Bank (TP9.3)

FOWA NJAMI MICHELLE ROSEE. Date : 24/12/2026.
Outil : `configs/tests/mesure_fp.py` (envoi de chaque événement à `wazuh-logtest`,
Wazuh 4.12.0, VM `10.0.137.233`).

## 1. Méthode

- Deux corpus écrits pour le TP : `configs/tests/corpus-benin.log` (49 événements
  d'activité légitime) et `configs/tests/corpus-attaque.log` (25 événements d'attaque
  simulée, avec contrôles négatifs).
- Chaque événement est passé une fois à `wazuh-logtest`. Le script compte les alertes des
  règles du catalogue et les classe par cas d'usage.
- Deux séries de mesures : « avant » (règles naïves, sans exclusion,
  `configs/wazuh/local_rules.xml`) et « après » (règles réglées,
  `configs/wazuh/local_rules.regle.xml`).
- Un faux positif = alerte du catalogue sur un événement du corpus bénin.

## 2. Résultats

| Mesure | Événements | Alertes catalogue | Faux positifs | Cas d'usage détectés |
|---|---|---|---|---|
| Avant, corpus bénin | 49 | 15 | 15 | - |
| Après, corpus bénin | 49 | 0 | 0 | - |
| Après, corpus attaque | 25 | 11 | - | 10 / 10 |

Réduction mesurée : 15 -> 0 faux positif, soit **-100 %**.

Source : `configs/tests/resultats/avant-benin.csv`, `apres-benin.csv`,
`apres-attaque.csv`, `avant-attaque.csv`.

## 3. Détail des faux positifs avant réglage

| Règle | Nom | Occurrences | Cause | Réglage |
|---|---|---|---|---|
| 100101 | SSH root | 2 | Sauvegarde nocturne depuis 10.0.137.10 | Exclusion de l'IP `@srcip negate="yes"` |
| 100102 | sudo vers shell | 2 | Scripts `/bin/bash /opt/backup/run.sh` de svc-backup | Exception niveau 0 (100199) |
| 100105 | Bénéficiaire par API | 2 | Modifications validées par un superviseur | Filtre `validation=aucune` |
| 100106 | Virement hors plafond | 3 | Virements validés par un superviseur | Filtre `validation=aucune` |
| 100109 | Échecs VPN répétés | 1 | Fautes de frappe du helpdesk 10.0.137.77 | Exclusion de l'IP |
| 100201 | Force brute SSH | 1 | Sonde de supervision 10.0.137.50 | Exclusion de l'IP |
| 100202 | Création de compte local | 2 | Comptes système UID 998 et 999 | Filtre `UID=\d\d\d\d` |
| 100203 | wget/curl | 2 | Miroir interne `mirror.camtrust.local` | Exception niveau 0 (100299) |

Les 15 faux positifs initiaux se répartissent sur 8 règles : 2 + 2 + 2 + 3 + 1 + 1 + 2 + 2
= 15.

## 4. Faux positifs après réglage

Après application des règles réglées, aucune des 49 lignes du corpus bénin ne déclenche de
règle du catalogue. Les règles 100107 et 100108 (briques VPN de niveau 3 et 4) se
déclenchent sur les connexions VPN normales, ce qui est leur rôle ; elles ne sont pas
comptées comme faux positifs car elles ne figurent pas au catalogue.

Le corpus d'attaque donne toujours 11 alertes et 10 cas d'usage : le réglage n'a pas créé
de faux négatif sur les scénarios testés.

## 5. Limites

- La mesure porte sur un corpus écrit pour le TP (49 + 25 événements) et non sur la
  semaine type du pack formateur M9 (`lab/jeux-ACX401.1-M9/`, 3212 lignes, 9 sources,
  16 événements étiquetés). Ce rejeu n'a pas été fait : les noms de sources et
  d'événements du pack ne correspondent pas encore aux décodeurs CamTrust (voir
  `lab/JEUX-M9-NOTES.md`).
- Les règles de corrélation (`frequency`, `timeframe`) dépendent de l'ordre et de l'heure
  de réception : le script envoie les lignes dans un seul processus pour conserver le
  contexte.
