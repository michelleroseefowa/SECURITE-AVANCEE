# Verifications Batfish - agence de Kribi (TP13.2)

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise a jour : 02/01/2027.
Source du plan : `lab/ACX401.1-M13-lab/plan-agence-kribi.txt` (10.40.0.0/16).

## Principe

Batfish lit les fichiers de configuration dans `snapshot/configs/` et repond aux
questions de flux sans se connecter aux routeurs. Le script `verifications_kribi.py`
teste le filtre d'administration `ADMIN-SSH` et le filtre du VLAN guichet `GUICHET-IN`
du routeur `R-KRIBI`, avec les adresses du plan de Kribi.

| Id | Flux | Filtre | Attendu |
|---|---|---|---|
| V1 | SSH 10.40.20.15 (guichet) -> 10.40.99.1 (R-KRIBI) | ADMIN-SSH | DENY |
| V2 | SSH 10.40.10.20 (back-office) -> 10.40.99.1 | ADMIN-SSH | DENY |
| V3 | SSH 10.10.99.10 (administration siege) -> 10.40.99.1 | ADMIN-SSH | PERMIT |
| V4 | TCP 443 10.40.20.15 (guichet) -> 10.10.100.15 (core banking) | GUICHET-IN | PERMIT |

## Instantanes

| Dossier (racine du depot `infra-camtrust`) | Contenu |
|---|---|
| `snapshot/` | Configuration de reference apres playbook (a remplacer par la configuration obtenue dans le lab) |
| `snapshot-initial/` | Routeur nu, configuration de livraison (analyse "avant durcissement") |
| `snapshot-erreur/` | Copie avec erreur volontaire : `ADMIN-SSH` autorise `10.40.20.0/24` |

## Utilisation

```bash
# Sans Batfish : verifier la definition des controles et la presence des fichiers
python batfish/verifications_kribi.py --dry-run

# Sur le serveur (ou depuis le poste etudiant avec BATFISH_HOST)
export BATFISH_HOST=<adresse de l'instance Batfish>
python batfish/verifications_kribi.py --snapshot snapshot          # attendu : 4 OK, code 0
python batfish/verifications_kribi.py --snapshot snapshot-erreur   # attendu : V1 ECHEC, code 1
python batfish/verifications_kribi.py --snapshot snapshot-initial  # analyse avant : ecarts attendus
```

## Comment l'instantane est construit dans le lab

1. Le routeur `R-KRIBI` sort du lab avec la configuration de livraison
   (`lab/ACX401.1-M13-lab/R-KRIBI-config-initiale.cfg`) : elle est copiee dans
   `snapshot-initial/configs/R-KRIBI.cfg` pour l'analyse "avant".
2. Appliquer le playbook `playbooks/durcissement-ios.yml`.
3. Exporter la configuration obtenue (sortie Oxidized ou `show running-config`) et la
   placer dans `snapshot/configs/R-KRIBI.cfg` (en gardant l'en-tete du routeur `R-KRIBI`).
4. Relancer le script sur `snapshot` : les 4 verifications doivent etre `OK`.
5. Erreur volontaire : dans `snapshot-erreur/configs/R-KRIBI.cfg` (deja fourni), ajouter
   `permit 10.40.20.0 0.0.0.255` dans `ADMIN-SSH`. Relancer : V1 doit passer a `ECHEC`
   (PERMIT au lieu de DENY). C'est la preuve demandee au TP13.2 : l'erreur est detectee
   avant tout deploiement.

## Notes

- Le script utilise `bf.q.testFilters(headers=HeaderConstraints(...), filters="ADMIN-SSH")`
  comme dans l'enonce, et lit les colonnes `Action` et `Line_Content`.
- Les adresses viennent du plan : siege 10.10.0.0/16, Kribi 10.40.0.0/16, core banking
  10.10.100.15, DNS 10.10.100.10-11, NTP 10.10.99.20, SIEM 10.10.99.30.
- `snapshot-erreur` contient aussi la correction des adresses (10.10.99.30, 10.10.99.20)
  par rapport a la version precedente.
