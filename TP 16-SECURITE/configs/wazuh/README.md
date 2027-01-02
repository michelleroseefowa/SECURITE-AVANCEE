# Regles Wazuh - TP13.1 (surveillance des configurations)

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise a jour : 02/01/2027.

## Installation

1. Copier `local_rules-netdevops.xml` dans `/var/ossec/etc/rules/` du manager Wazuh.
2. Autoriser les messages syslog du serveur Oxidized et des routeurs dans `ossec.conf` :

```xml
<remote>
  <connection>syslog</connection>
  <port>514</port>
  <protocol>udp</protocol>
  <allowed-ips>10.10.99.0/24</allowed-ips>
  <allowed-ips>10.255.0.0/24</allowed-ips>
  <allowed-ips>10.40.99.0/24</local_ip>
  <local_ip>10.10.99.30</local_ip>
</remote>
```

3. Verifier la syntaxe et redemarrer :

```bash
/var/ossec/bin/wazuh-analysisd -t
systemctl restart wazuh-manager
```

## Regle 100400 (TP13.1 etape 3)

- Message de base envoye par Oxidized :
  `logger -n 10.10.99.30 -P 514 -t oxidized "Configuration modifiee : R-KRIBI"`
- Regle **100400** (niveau 7, gravite moyenne par defaut) sur le programme `oxidized`.
- Regle **100401** (niveau 12, gravite elevee) quand le message contient `HORS FENETRE`,
  c'est-a-dire hors des fenetres de changement declarees (script `verifier-derive.sh`).
  Pour une plage horaire fixe (M9), on peut aussi utiliser le test
  `wazuh-logtest` et un calendrier de maintenance ; la variante script est fournie pour
  que la comparaison aux fenetres declarees soit explicite.

## Test avec wazuh-logtest

```bash
/var/ossec/bin/wazuh-logtest
```

Exemples a coller :

```
# Message Oxidized standard -> regle 100400, niveau 7
oxidized: Configuration modifiee : R-KRIBI

# Message hors fenetre -> regle 100401, niveau 12
oxidized: Configuration modifiee : R-KRIBI commit=abc123 HORS FENETRE

# Changement Cisco IOS -> regle 100310, niveau 5
<190>Jan  2 18:12:00 R-KRIBI %SYS-5-CONFIG_I: Configured from console by netdevops on vty0 (10.10.99.10)
```

| Regle | Niveau | Evenement |
|---|---|---|
| 100400 | 7 (moyenne) | Configuration modifiee (message Oxidized) |
| 100401 | 12 (elevee) | Modification hors fenetre de changement planifiee |
| 100310 | 5 | Changement de configuration Cisco IOS (`%SYS-5-CONFIG_I`) |
| 100311 | 5 | Commit de configuration VyOS |
| 100312 | 4 | Refus ACL ou echec d'authentification reseau |
| 100331 | 8 | Echecs SSH repetes (5 en 2 minutes) |

Une alerte 100400/100401 se traite comme un incident potentiel : lire `git show`,
verifier la fenetre declaree, puis restaurer la version precedente ou relancer le
playbook Ansible.
