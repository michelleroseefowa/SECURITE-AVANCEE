# TP13.1 etape 1 - Compte dedie oxidized sur les equipements

Auteure : FOWA NJAMI MICHELLE ROSEE. Mise a jour : 02/01/2027.

Un outil de sauvegarde n'a pas besoin de pouvoir modifier la configuration. On cree un
compte `oxidized` en lecture seule, autorise uniquement depuis l'adresse du serveur
Oxidized.

## Cisco IOS

Sur chaque routeur du binome :

```
! Compte en lecture seule (privilege 1), mot de passe fort
username oxidized privilege 1 secret 9 <hash>

! Droits minimaux : lecture de la configuration complete (IOS RBAC)
privilege exec level 1 show running-config view full
privilege exec level 1 show running-config

! Liste d'acces : serveur Oxidized seulement
ip access-list standard OXIDIZED-IN
 permit host <adresse_du_serveur_oxidized>
 deny any log
exit

! Lignes VTY dediees a Oxidized (ou ACL combinee si le lab n'a que 0 4)
line vty 10 15
 access-class OXIDIZED-IN in
 transport input ssh
 login local
 exec-timeout 5 0
```

- Adapter `line vty 10 15` au nombre de lignes VTY disponibles sur l'image IOSv.
- Si une seule plage VTY existe : mettre dans `OXIDIZED-IN` le reseau d'administration
  et l'adresse du serveur Oxidized, et garder `MGMT-IN` pour l'exploitant.
- Dans Oxidized, l'option `vars: { ios_rbac: true }` active l'appel a
  `show running-config view full` avec ce compte de faible privilege (reglage deja
  present dans `config/oxidized/config`).

## VyOS

```
set system login user oxidized authentication plaintext-password <mot_de_passe>
set system login user oxidized level operator
set firewall ipv4 name OXIDIZED-SSH default-action 'drop'
set firewall ipv4 name OXIDIZED-SSH rule 10 action 'accept'
set firewall ipv4 name OXIDIZED-SSH rule 10 protocol 'tcp'
set firewall ipv4 name OXIDIZED-SSH rule 10 destination port '22'
set firewall ipv4 name OXIDIZED-SSH rule 10 source address '<adresse_du_serveur_oxidized>'
set service ssh
commit
```

- `level operator` est le niveau de lecture de VyOS 1.4 (verifier la documentation de la
  version du lab ; sinon `level read-only` selon la version).
- Verifier que le compte ne peut pas `configure` : `configure` doit etre refuse.

## Verifications

1. Depuis le serveur Oxidized :
   `ssh oxidized@<routeur> "show running-config view full"` renvoie la configuration.
2. Depuis un autre poste : la connexion SSH est refusee (ACL ou filtre).
3. Le compte `oxidized` ne peut pas entrer en mode privilege / configuration.
