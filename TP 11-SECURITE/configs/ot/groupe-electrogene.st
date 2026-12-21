(* ===========================================================================
   ECNSA - ACX401.1 - M8c, TP8c.4 : programme de l'automate PLC-GE (OpenPLC Runtime v3)
   Groupe electrogene simule de l'agence de Douala - CamTrust Bank (banque fictive).
   Programme pedagogique : il ne pilote aucun materiel reel.

   Correspondance des donnees (OpenPLC numerote les adresses Modbus a partir de 0) :
     %QX0.0  bobine 0                Groupe en marche                  (lecture : code 1)
     %QX0.1  bobine 1                Demande de demarrage d'essai      (ecriture : code 5)
     %QW0    registre de maintien 0  Niveau de carburant (%)           (lecture : code 3)
   Entree supplementaire, non utilisee dans le TP (aucun capteur au laboratoire) :
     %IX0.0  entree discrete 0       Perte de tension secteur          (lecture : code 2)

   Fonctionnement :
     - le groupe tourne si le secteur est perdu ou si un essai est demande ;
     - un essai s'arrete tout seul au bout de 5 minutes (la bobine 1 repasse a 0) ;
     - en marche, le niveau de carburant baisse de 1 % toutes les 2 minutes.
   Chargement : interface web d'OpenPLC (port 8080) > Programs > Upload Program,
   puis Start PLC.
   =========================================================================== *)

PROGRAM groupe_electrogene
  VAR
    perte_secteur AT %IX0.0 : BOOL;
    groupe_en_marche AT %QX0.0 : BOOL;
    demande_essai AT %QX0.1 : BOOL;
    niveau_carburant AT %QW0 : INT := 62;
  END_VAR
  VAR
    duree_essai : TON;
    conso : TON;
  END_VAR

  (* Fin automatique de l'essai apres 5 minutes *)
  duree_essai(IN := demande_essai, PT := T#5m);
  IF duree_essai.Q THEN
    demande_essai := FALSE;
  END_IF;

  (* Marche du groupe *)
  groupe_en_marche := perte_secteur OR demande_essai;

  (* Consommation : -1 % toutes les 2 minutes de marche *)
  conso(IN := groupe_en_marche AND NOT conso.Q, PT := T#2m);
  IF conso.Q AND niveau_carburant > 0 THEN
    niveau_carburant := niveau_carburant - 1;
  END_IF;
END_PROGRAM


CONFIGURATION Config0

  RESOURCE Res0 ON PLC
    TASK task0(INTERVAL := T#100ms,PRIORITY := 0);
    PROGRAM instance0 WITH task0 : groupe_electrogene;
  END_RESOURCE
END_CONFIGURATION
