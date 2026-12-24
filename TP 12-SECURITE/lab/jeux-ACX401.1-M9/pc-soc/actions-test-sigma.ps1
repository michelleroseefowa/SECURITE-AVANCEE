# ECNSA · ACX401.1 · M9 — TP9.4 : actions de test anodines et réversibles sur PC-SOC (10.10.99.70)
#
# À exécuter UNIQUEMENT sur la VM de laboratoire PC-SOC, dans une console PowerShell
# lancée en tant qu'administrateur. Chaque action produit l'événement Windows attendu
# par l'une des trois règles Sigma proposées dans l'énoncé, puis se défait.
#
#   .\actions-test-sigma.ps1 -Test AdminLocal   # 4732 (ajout au groupe Administrateurs) puis 4733 (retrait)
#   .\actions-test-sigma.ps1 -Test Service      # 7045 (nouveau service, journal System) puis suppression
#   .\actions-test-sigma.ps1 -Test Journal      # 1102 (journal Security effacé), après sauvegarde du journal
#   .\actions-test-sigma.ps1 -Test Tout
#
# Les groupes sont désignés par leur SID (S-1-5-32-544 = Administrateurs locaux) : le script
# fonctionne quelle que soit la langue de Windows. Compte et service de test fictifs.
# Prérequis : stratégie d'audit « Gestion des groupes de sécurité » activée (succès), sinon
# 4732/4733 ne sont pas écrits :  auditpol /set /subcategory:"{0CCE9237-69AE-11D9-BED3-505054503030}" /success:enable

param(
    [ValidateSet('AdminLocal', 'Service', 'Journal', 'Tout')]
    [string]$Test = 'Tout'
)

$ErrorActionPreference = 'Stop'
$CompteTest  = 'tp94-test'
$ServiceTest = 'TP94-ServiceTest'

function Pause-Wazuh([string]$quoi) {
    Write-Host "  -> $quoi : vérifiez maintenant l'alerte dans Wazuh et la recherche dans Graylog." -ForegroundColor Yellow
    Read-Host  "     Appuyez sur Entrée pour défaire l'action" | Out-Null
}

function Test-AdminLocal {
    Write-Host '[1] Ajout puis retrait d''un compte de test du groupe Administrateurs locaux' -ForegroundColor Cyan
    $grp = Get-LocalGroup -SID 'S-1-5-32-544'
    $mdp = ConvertTo-SecureString ([guid]::NewGuid().ToString() + 'aA1!') -AsPlainText -Force
    if (-not (Get-LocalUser -Name $CompteTest -ErrorAction SilentlyContinue)) {
        New-LocalUser -Name $CompteTest -Password $mdp -Description 'Compte de test TP9.4, à supprimer' | Out-Null
    }
    Add-LocalGroupMember -Group $grp -Member $CompteTest            # événement 4732
    Pause-Wazuh "4732 (ajout de $CompteTest à $($grp.Name))"
    Remove-LocalGroupMember -Group $grp -Member $CompteTest         # événement 4733
    Remove-LocalUser -Name $CompteTest                              # événement 4726
    Write-Host '    Défait : compte retiré du groupe et supprimé.' -ForegroundColor Green
}

function Test-Service {
    Write-Host '[2] Création puis suppression d''un service de test (sans effet : il ne démarre pas)' -ForegroundColor Cyan
    # Le binaire est l'outil « whoami » de Windows : rien n'est installé, le service reste arrêté.
    sc.exe create $ServiceTest binPath= "C:\Windows\System32\whoami.exe" start= demand DisplayName= "Service de test TP9.4" | Out-Null
    Pause-Wazuh '7045 (nouveau service installé, journal System)'
    sc.exe delete $ServiceTest | Out-Null
    Write-Host '    Défait : service supprimé.' -ForegroundColor Green
}

function Test-Journal {
    Write-Host '[3] Effacement du journal Security, après sauvegarde' -ForegroundColor Cyan
    $dest = "C:\TP94\Security-avant-effacement-$(Get-Date -Format yyyyMMdd-HHmmss).evtx"
    New-Item -ItemType Directory -Force -Path 'C:\TP94' | Out-Null
    wevtutil.exe epl Security $dest                                 # sauvegarde complète du journal
    Write-Host "    Journal sauvegardé dans $dest"
    wevtutil.exe cl Security                                        # événement 1102
    Write-Host '  -> 1102 (journal Security effacé) : vérifiez l''alerte dans Wazuh et Graylog.' -ForegroundColor Yellow
    Write-Host "    Réversibilité : les événements effacés restent consultables dans $dest" -ForegroundColor Green
    Write-Host '    (Observateur d''événements > Ouvrir le journal enregistré). Les copies déjà' -ForegroundColor Green
    Write-Host '    reçues par Wazuh et Graylog ne sont pas touchées : c''est tout l''intérêt du SIEM.' -ForegroundColor Green
}

switch ($Test) {
    'AdminLocal' { Test-AdminLocal }
    'Service'    { Test-Service }
    'Journal'    { Test-Journal }
    'Tout'       { Test-AdminLocal; Test-Service; Test-Journal }
}
