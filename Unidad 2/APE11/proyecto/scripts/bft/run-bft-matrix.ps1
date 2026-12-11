<#
  A27/A28 - Runs the six evaluation scenarios (N=4/7 x f=0/1/2), three rounds each,
  with the same code and only CLI parameters changing. Output stays in the terminal.
  After each scenario it prints the comparative summary (bft-summary.ps1).
  The isolated APE11 cluster is rebuilt only when N changes and stopped at the end.

  Usage:  .\scripts\bft\run-bft-matrix.ps1            (all six scenarios)
          .\scripts\bft\run-bft-matrix.ps1 -Only S03  (one scenario)
          .\scripts\bft\run-bft-matrix.ps1 -KeepRunning
#>
param([string[]]$Only = @(), [switch]$KeepRunning)
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$run = Join-Path $PSScriptRoot 'run-bft.ps1'
$summary = Join-Path $PSScriptRoot 'bft-summary.ps1'

# Byzantine IDs never include the coordinator (highest ID, elected by Bully).
# Honest patterns per round vary the honest votes; round IDs vary the malicious pattern.
$scenarios = @(
    @{ Id='S01'; N=4; Byz=@();    Patterns=@('AllSI','AllNO','Split') },
    @{ Id='S02'; N=4; Byz=@(1);   Patterns=@('AllSI','AllNO','Alternating') },
    @{ Id='S03'; N=4; Byz=@(1,2); Patterns=@('Split','AllSI','AllNO') },
    @{ Id='S04'; N=7; Byz=@();    Patterns=@('AllSI','AllNO','Split') },
    @{ Id='S05'; N=7; Byz=@(1);   Patterns=@('AllSI','AllNO','Alternating') },
    @{ Id='S06'; N=7; Byz=@(1,2); Patterns=@('AllSI','AllNO','Split') }
)
if ($Only.Count) { $scenarios = @($scenarios | Where-Object { $Only -contains $_.Id }) }

$currentN = 0
$failed = @()
try {
    foreach ($s in $scenarios) {
        Write-Output ''
        Write-Output ('=' * 100)
        Write-Output "ESCENARIO $($s.Id): N=$($s.N) f=$($s.Byz.Count) bizantinos=[$($s.Byz -join ',')]"
        Write-Output ('=' * 100)
        $rounds = @()
        for ($i = 1; $i -le 3; $i++) {
            $roundId = "$($s.Id)-R$i"
            $rounds += $roundId
            $params = @{ N = $s.N; HonestPattern = $s.Patterns[$i - 1]; RoundId = $roundId }
            if ($s.Byz.Count) { $params.ByzantineIds = [int[]]$s.Byz }
            if ($currentN -ne $s.N) { $params.StartCluster = $true; $currentN = $s.N }
            Write-Output "--- ronda $roundId honestos=$($s.Patterns[$i - 1]) ---"
            try { & $run @params } catch { $failed += $roundId; Write-Output "ERROR ronda ${roundId}: $($_.Exception.Message)" }
        }
        & $summary -N $s.N -ByzantineIds ([int[]]$s.Byz) -RoundIds $rounds -Scenario $s.Id
    }
} finally {
    if (-not $KeepRunning) {
        Push-Location $project
        $ErrorActionPreference = 'Continue'
        try { docker compose -p ape11-bft --profile seven -f distributed/coordinator-cluster.yml -f ape11-network.yml down 2>&1 | Out-Null }
        finally { Pop-Location }
        Write-Output 'Contenedores APE11 (proyecto ape11-bft) detenidos.'
    }
}
if ($failed.Count) { Write-Output "Rondas fallidas: $($failed -join ', ')"; exit 1 }
Write-Output "Escenarios completados: $(@($scenarios | ForEach-Object Id) -join ', ') (3 rondas cada uno)."
