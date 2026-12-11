<#
  A29/A30 - Read-only comparative summary of rounds already executed by run-bft.ps1.
  Only issues GET requests to the running APE11 cluster: it never starts, stops or
  writes to nodes, and never writes files. Run it while the cluster for N is still up
  (before run-bft-matrix.ps1 restarts it for the next N).

  Example:
    .\scripts\bft\bft-summary.ps1 -N 4 -ByzantineIds 1,2 -RoundIds S03-R1,S03-R2,S03-R3 -Scenario S03

  -ByzantineIds is used ONLY to label honest nodes when measuring agreement among
  honest nodes; the algorithm (decide) never receives it.
#>
param(
    [Parameter(Mandatory)][ValidateSet(4,7)][int]$N,
    [int[]]$ByzantineIds = @(),
    [Parameter(Mandatory)][string[]]$RoundIds,
    [string]$Scenario = ''
)
$ErrorActionPreference = 'Stop'

function Get-NodeView([int]$node, [string]$round) {
    Invoke-RestMethod -Uri "http://localhost:809$node/api/bft/round/$round`?participants=$N" -TimeoutSec 10
}

function Get-SimpleFromCoordinator($decision, [int]$coordinator, [int]$n) {
    # Strict majority over the coordinator's own receptions (same rule as mode=simple).
    $votes = @{}
    foreach ($o in @($decision.views)) {
        if ([int]$o.recipientId -eq $coordinator -and [int]$o.senderId -ge 1 -and [int]$o.senderId -le $n) {
            $k = [int]$o.senderId
            if (-not $votes.ContainsKey($k)) { $votes[$k] = New-Object System.Collections.Generic.HashSet[string] }
            [void]$votes[$k].Add([string]$o.vote)
        }
    }
    $single = @($votes.Values | Where-Object { $_.Count -eq 1 } | ForEach-Object { @($_)[0] })
    $yes = @($single | Where-Object { $_ -eq 'SI' }).Count
    $no = @($single | Where-Object { $_ -eq 'NO' }).Count
    $q = [math]::Floor($n / 2) + 1
    $dec = if ($yes -ge $q) { 'APROBADA' } elseif ($no -ge $q) { 'RECHAZADA' } else { 'SIN_CONSENSO' }
    [pscustomobject]@{ Yes = $yes; No = $no; Q = $q; Decision = $dec }
}

function Compare-Decisions([string]$a, [string]$b) {
    if ($a -eq $b) { return 'IGUAL' }
    if ($a -eq 'SIN_CONSENSO' -or $b -eq 'SIN_CONSENSO') { return 'UNA_SIN_DECISION' }
    return 'INCOMPATIBLES'
}

$f = $ByzantineIds.Count
$tolerated = [math]::Floor(($N - 1) / 3)
$need = 3 * $f + 1
$meets = $N -ge $need
$honest = @(1..$N | Where-Object { $ByzantineIds -notcontains $_ })

Write-Output ("RESUMEN {0} N={1} f_real={2} bizantinos=[{3}] 3f+1={4} N>=3f+1={5} F_tolerable=floor((N-1)/3)={6} q_simple={7} Q_reforzado={8}" -f `
    $Scenario, $N, $f, ($ByzantineIds -join ','), $need, $(if ($meets) { 'SI' } else { 'NO' }), $tolerated, ([math]::Floor($N / 2) + 1), ([math]::Floor(($N + $tolerated) / 2) + 1))

$rows = foreach ($round in $RoundIds) {
    $coordView = Get-NodeView $N $round
    $published = $coordView.decision
    if (-not $published -or -not $published.decision) {
        [pscustomobject]@{ Ronda = $round; Coord = $N; Contradic = '-'; Simple = 'SIN DATOS'; Reforzado = 'SIN DATOS'; Simple_vs_Ref = '-'; Honestos = 'ronda no encontrada en el cluster activo' }
        continue
    }
    $simple = Get-SimpleFromCoordinator $published ([int]$published.coordinatorId) $N
    $honestDecisions = @($honest | ForEach-Object { [string](Get-NodeView $_ $round).decision.decision })
    $distinct = @($honestDecisions | Where-Object { $_ } | Select-Object -Unique)
    $agreement = if ($honestDecisions.Count -ne @($honestDecisions | Where-Object { $_ }).Count) { 'INCOMPLETO (honesto sin decision publicada)' }
        elseif ($distinct.Count -gt 1) { 'DESACUERDO: ' + ($distinct -join '/') }
        elseif ($distinct[0] -eq 'SIN_CONSENSO') { "SIN_DECISION en $($honest.Count) honestos (no es acuerdo exitoso)" }
        else { "ACUERDO $($distinct[0]) en $($honest.Count)/$($honest.Count) honestos" }
    [pscustomobject]@{
        Ronda         = $round
        Coord         = $published.coordinatorId
        Contradic     = $(if (@($published.equivocators).Count) { 'emisores ' + (@($published.equivocators) -join ',') } else { 'ninguna' })
        Simple        = "q=$($simple.Q) SI=$($simple.Yes) NO=$($simple.No) -> $($simple.Decision)"
        Reforzado     = "Q=$($published.threshold) excl=[$(@($published.excluded) -join ',')] SI=$($published.yes) NO=$($published.no) -> $($published.decision)"
        Simple_vs_Ref = Compare-Decisions $simple.Decision ([string]$published.decision)
        Honestos      = $agreement
    }
}
$rows | Format-Table -AutoSize -Wrap | Out-String -Width 220
Write-Output 'Leyenda: IGUAL = ambos modos deciden lo mismo; UNA_SIN_DECISION = un modo se abstiene (ausencia de decision, no conflicto); INCOMPATIBLES = APROBADA vs RECHAZADA. Decision publicada = modo reforzado.'
if (-not $meets) { Write-Output "AVISO: N=$N con f=$f esta fuera de N>=3f+1; un resultado correcto aqui puede ser casual y no implica garantia." }
