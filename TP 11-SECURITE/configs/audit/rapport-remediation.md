# Rapport de remédiation - audit VLAN IoT (TP8c.3)

Ordre de mission n° [..], périmètre 10.20.70.0/24, source 10.20.99.50.
Objet audité : IOT-SIM 10.20.70.20, documentation fabricant VISIOTEK VT-C210 (fictive).

| N° | Constat | OWASP | Gravité | Preuve | Remédiation | Responsable | Délai |
|---|---|---|---|---|---|---|---|
| 1 | Telnet ouvert, identifiants d'usine valides, transmis en clair | I1, I2 | Critique | Capture tcpdump port 23 (mot de passe masqué) | Désactiver Telnet, mot de passe unique, administration depuis POSTE-ADMIN seulement | Moyens généraux et prestataire | 48 h |
| 2 | Page d'administration web protégée par admin / admin | I1, I2 | Critique | `curl -u admin:admin` -> HTTP 200 | Remplacer le mot de passe (`htpasswd`), compte nominatif, restreindre la source | Moyens généraux | 48 h |
| 3 | Flux vidéo RTSP lisible sans mot de passe | I2, I7 | Élevée | DESCRIBE -> 200 avec description du flux | Activer l'authentification MediaMTX, compte `nvr` en lecture depuis 10.20.71.10 | Prestataire vidéo | 1 semaine |
| 4 | Services de diffusion inutiles actifs (RTMP, HLS, WebRTC, SRT) | I2 | Moyenne | nmap 8c3-tcp et 8c3-udp-mediamtx | `rtmp: no`, `hls: no`, `webrtc: no`, `srt: no` | Prestataire vidéo | 2 semaines |
| 5 | SSH exposé sur l'objet, inutile à sa mission | I2 | Moyenne | nmap 22/tcp | Désactiver, ou restreindre au poste d'administration | Moyens généraux | 1 mois |
| 6 | Versions et bannières divulguées (OpenSSH, nginx, telnetd, MediaMTX) | I5 | Faible | nmap -sV | Mises à jour, filtrage des bannières | Moyens généraux et prestataire | 1 mois |
| 7 | Micrologiciel VT-FW 2.3.1 (juin 2019), mise à jour manuelle par fichier .bin non signé téléchargé en HTTP | I4, I5 | Élevée | Documentation fabricant, section 4 | Mise à jour signée, vérification d'intégrité, suivi des avis | Prestataire | 1 mois |
| 8 | Identifiants d'usine partagés entre l'accès web et Telnet | I1, I9 | Élevée | Documentation fabricant + tests | Mots de passe uniques par objet, conservés au coffre | Moyens généraux | 2 semaines |
| 9 | Journalisation locale seule (200 lignes), pas de syslog distant | I8 | Moyenne | Documentation fabricant, section 5 | Journalisation centralisée des objets ou détection réseau en amont | Prestataire et RSSI | 1 mois |
| 10 | Fin de support non communiquée, aucune adresse de signalement de vulnérabilité | I8 | Moyenne | Documentation fabricant, section 5 | Exiger un engagement de support, une adresse de contact, un plan de remplacement | Prestataire et achats | 3 mois |
| 11 | Pas de politique de rétention des images ; le reset usine n'efface pas la carte microSD | I6 | Moyenne | Documentation fabricant, sections 5 et 6 | Politique de rétention, effacement contrôlé des supports avant réforme | Moyens généraux | 1 mois |

Guide de gravité appliqué : critique si un inconnu peut prendre la main sur l'objet ; élevée s'il peut
lire des données personnelles (images) ou des secrets ; moyenne pour un service inutile exposé sans
faille connue ; faible pour une information divulguée (version, bannière).

## Ce que l'isolement du TP8c.1 compense déjà

Le pare-feu de l'agence empêche tout accès direct aux objets depuis l'administration et depuis
Internet : Telnet, la page web et le flux RTSP ne sont joignables que depuis le VLAN IoT lui-même.
La caméra n'est donc pas attaquable depuis l'extérieur de l'agence, ce qui réduit l'urgence sans
supprimer le risque : un autre objet du VLAN (sonde compromise, poste branché sur le segment)
peut encore exploiter ces services, et l'enregistreur lit le flux sans authentification.
Une mise à jour non signée acceptée par l'objet peut y installer un micrologiciel durable, que
changer un mot de passe ne corrigerait pas.
