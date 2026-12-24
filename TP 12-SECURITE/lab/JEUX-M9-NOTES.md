# Pack formateur M9 (`ACX401.1-M9-lab`) - ce qu'il contient et son usage pour le TP12

Archive reçue le 24/12/2026 : `C:\Users\Hp\Downloads\ACX401.1-M9-lab (1).zip`.
Elle est décompressée telle quelle dans `lab/jeux-ACX401.1-M9/` (20 fichiers, 1,5 Mo).

C'est le matériel de labo du module M9 « journaux d'exemple du SIEM » (ECNSA / ACX401.1).
Il fournit les journaux que les consignes du livre citent en référence : TP9.1 (décodage),
TP9.2 (six cas d'usage), TP9.3 (mesure des faux positifs) et TP9.4 (trois règles Sigma).

## 1. Contenu de l'archive

| Chemin | Rôle |
|---|---|
| `LISEZMOI.txt` | Notice du formateur : copie des fichiers, procédure de rejeu |
| `jeux/cisco/cisco-siege.log` | TP9.1 : R-SIEGE (routeur Cisco IOS) et SW-CORE, en syslog |
| `jeux/fortigate/fgt-gar.log` | TP9.1 : FGT-GAR, pare-feu FortiGate de Garoua |
| `jeux/freeradius/radius.log` | TP9.1 : SRV-RADIUS, authentification Wi-Fi |
| `jeux/ad/dc01-security.json` | TP9.1 : DC01, journal Security en JSON (champs `win.system.*`) |
| `jeux/mqtt/srv-iot-mosquitto.log` | TP9.1 : SRV-IOT, broker MQTT Mosquitto |
| `jeux/semaine-type/*.log, *.json` | TP9.3 : la semaine type du 12 au 18/10/2026, 9 sources, 3212 lignes |
| `jeux/semaine-type/etiquettes.csv` | TP9.3 : la référence, 16 événements suspects (S01 à S16) |
| `jeux/semaine-type/maintenances-declarees.csv` | TP9.3 : 3 fenêtres de maintenance déclarées |
| `rejeu/rejouer.py` | TP9.3 : script de rejeu de la semaine (1 h de journal = 5 s) |
| `rejeu/localfile-semaine-type.conf` | TP9.3 : bloc `<localfile>` à ajouter à `ossec.conf` |
| `pc-soc/actions-test-sigma.ps1` | TP9.4 : actions de test PowerShell (4732, 7045, 1102) |

## 2. Les sources et leurs journaux

| Source | Adresse | Fichier | Format |
|---|---|---|---|
| R-SIEGE, SW-CORE | routeur / cœur de siège | `r-siege.log` | syslog Cisco (`%NTP-5-PEERSYNC`, etc.) |
| CHR-DLA | agence de Douala (MikroTik) | `chr-dla.log` | syslog (`dhcp,info`, `system,info,account`) |
| VYOS-GAR | routeur d'agence de Garoua | `vyos-gar.log` | syslog, resté en UTC (1 h de retard) |
| FGT-GAR | `10.30.99.1` | `fgt-gar.log` | key=value FortiGate (`dstcountry=`, `sentbyte=`, `logid=`) |
| SRV-RADIUS | `10.20.99.10` | `srv-radius.log` | journal FreeRADIUS |
| DC01 | contrôleur de domaine `camtrust.lab` | `dc01-security.json` | JSON Windows (`win.eventdata.*`) |
| SRV-IOT | `10.20.71.10` | `srv-iot.log` | syslog Mosquitto |
| BASTION | `10.10.99.10` | `bastion.log` | sshd |
| BASTION-PRESTA | `10.10.210.20` | `bastion-presta.log` | sshd (comptes prestataires) |

## 3. La référence du TP9.3 (16 événements étiquetés)

| Cas d'usage concerné (colonne de `etiquettes.csv`) | Nombre |
|---|---|
| Administration hors plage horaire | 6 (S01, S05, S08, S09, S12, S15) |
| Création de compte à privilèges | 2 (S06, S07) |
| Arrêt de la journalisation (T1562, T1070.001, règle d'absence) | 3 (S13, S14, S16) |
| Flux sortant vers un pays inattendu | 1 (S11) |
| Modification de configuration d'un routeur d'agence | 1 (S10) |
| Échecs RADIUS répétés | 1 (S03) |
| Aucun des six cas du TP9.2 (force brute, couverture à compléter) | 2 (S02, S04) |

Trois pièges sont signalés par le formateur et doivent figurer dans la mesure :
- le routeur VYOS-GAR est en UTC : ses lignes sont en retard d'une heure ;
- les balises `time` et `weekday` testent l'heure du rejeu, pas celle de la ligne ;
- une source silencieuse (S14, plus aucune ligne FGT-GAR après S13) est un événement
  en soi : il faut une règle d'absence ;
- 3 fenêtres de maintenance sont déclarées (MNT-2026-118, 119, 120) : tout le reste
  est hors maintenance.

## 4. Écart avec le dossier TP 12 actuel

Le dossier TP12 a été construit avant de recevoir ce pack. Deux différences :

1. **Les cas d'usage.** Nos règles 100101 à 100203 couvrent les cas du chapitre 12
   (SSH root, sudo vers shell, usermod sudo, arrêt rsyslog, CBS, VPN, force brute SSH,
   useradd, wget/curl). Les 16 étiquettes du pack portent sur d'autres cas
   (administration hors plage horaire, création de compte AD, flux sortant, etc.).
   Nos règles ne reconnaissent donc pas ces événements tels quels.
2. **Les journaux.** Notre corpus de test est synthétique (49 événements bénins,
   25 événements d'attaque). Le pack apporte 3212 lignes réelles et une vérité terrain.

## 5. Ce que le pack permet de faire maintenant

- Rejouer la semaine type sur la VM avec `rejeu/rejouer.py` et mesurer les alertes
  produites par nos règles face à `etiquettes.csv` : c'est la mesure du TP9.3.
- Ajouter les règles manquantes pour les 16 étiquettes (administration hors plage
  horaire, compte à privilèges AD, règle d'absence, flux sortant) si le rendu doit
  suivre exactement le pack du formateur.
- Utiliser `actions-test-sigma.ps1` et ses événements 4732 / 7045 / 1102 pour tester
  les trois règles Sigma du TP9.4.

À décider : garder le catalogue actuel (10 cas d'usage) ou l'aligner sur les cas du
pack. Voir le README pour l'état d'avancement.
