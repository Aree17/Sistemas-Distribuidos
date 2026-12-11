param(
    [ValidateSet(4,7)][int]$N = 4,
    [int[]]$ByzantineIds = @(),
    [ValidateSet('AllSI','AllNO','Split','Alternating')][string]$HonestPattern = 'AllSI',
    [string]$RoundId = "R-$([guid]::NewGuid().ToString('N').Substring(0,8))",
    [switch]$StartCluster
)
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Push-Location $project
try {
    $composeFiles = @('-f','distributed/coordinator-cluster.yml','-f','ape11-network.yml')
    $allCompose = @('-p','ape11-bft','--profile','seven') + $composeFiles
    $baseCompose = @('-p','ape11-bft') + $(if ($N -eq 7) { @('--profile','seven') } else { @() }) + $composeFiles
    if ($StartCluster) {
        # docker compose reports progress on stderr; do not treat it as a PowerShell error.
        $ErrorActionPreference = 'Continue'
        & docker compose @allCompose down 2>&1 | ForEach-Object { "$_" } | Out-Null
        if ($LASTEXITCODE -ne 0) { throw 'Failed stopping only the previous APE11 Compose project' }
        & docker compose @baseCompose up -d --build 2>&1 | ForEach-Object { "$_" } | Select-String 'Started|Running|error' | ForEach-Object { "COMPOSE $($_.Line.Trim())" }
        if ($LASTEXITCODE -ne 0) { throw 'Compose up failed' }
        $ErrorActionPreference = 'Stop'
    }

    $stable = $false
    $states = @()
    for ($attempt=0; $attempt -lt 75 -and -not $stable; $attempt++) {
        try {
            $states = @(1..$N | ForEach-Object { Invoke-RestMethod -Uri "http://localhost:809$($_)/api/coordinator/status" -TimeoutSec 2 })
            $stable = $states.Count -eq $N -and @($states | Where-Object { -not $_.active -or $_.coordinatorId -ne $N -or $_.electionInProgress }).Count -eq 0
        } catch { $stable = $false }
        if (-not $stable) { Start-Sleep -Seconds 2 }
    }
    if (-not $stable) { throw "Bully cluster did not converge to node $N within 150 seconds" }
    if ($ByzantineIds | Where-Object { $_ -lt 1 -or $_ -ge $N } | Measure-Object | Select-Object -ExpandProperty Count) { throw 'Byzantine IDs must be distinct non-coordinator participants' }
    if (@($ByzantineIds | Select-Object -Unique).Count -ne $ByzantineIds.Count) { throw 'Byzantine IDs must be unique' }
    if ($ByzantineIds.Count -gt 2) { throw 'This CLI permits at most two Byzantine nodes' }

    Write-Output "BFT round=$RoundId N=$N f=$($ByzantineIds.Count) coordinator=$N Bully=stable"
    $salt = ($RoundId.ToCharArray() | ForEach-Object { [int]$_ } | Measure-Object -Sum).Sum
    foreach ($sender in 1..$N) {
        $recipients = @{}
        foreach ($recipient in 1..$N) {
            if ($ByzantineIds -contains $sender) {
                $vote = if ((($recipient + $salt) % 2) -eq 0) { 'SI' } else { 'NO' }
            } else {
                switch ($HonestPattern) {
                    'AllSI' { $vote = 'SI' }
                    'AllNO' { $vote = 'NO' }
                    'Split' { $vote = if (($sender % 2) -eq 0) { 'SI' } else { 'NO' } }
                    'Alternating' { $vote = if ((($sender + $salt) % 2) -eq 0) { 'SI' } else { 'NO' } }
                }
            }
            $recipients[[string]$recipient] = $vote
        }
        $plan = @{ roundId=$RoundId; transactionId="fictitious-$RoundId"; proposal="Aprobar Transacci$([char]0x00F3)n"; recipients=$recipients }
        $body = $plan | ConvertTo-Json -Depth 8 -Compress
        $sent = Invoke-RestMethod -Method Post -Uri "http://localhost:809$($sender)/api/bft/emit" -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body)) -TimeoutSec 10
        Write-Output "EMITTER node=$sender deliveries=$($sent.sent.Count) votes=$((($sent.sent | ForEach-Object { "$($_.recipientId):$($_.vote)" }) -join ','))"
    }

    $coordUrl = "http://localhost:809$N/api/bft/decide"
    $simple = Invoke-RestMethod -Method Post -Uri $coordUrl -ContentType 'application/json' -Body (@{roundId=$RoundId;participants=$N;mode='simple';timeoutMs=750} | ConvertTo-Json -Compress) -TimeoutSec 20
    $reinforced = Invoke-RestMethod -Method Post -Uri $coordUrl -ContentType 'application/json' -Body (@{roundId=$RoundId;participants=$N;mode='reinforced';timeoutMs=750} | ConvertTo-Json -Compress) -TimeoutSec 20
    foreach ($result in @($simple,$reinforced)) {
        $label = $result.mode.ToUpperInvariant()
        Write-Output "$label round=$RoundId coordinator=$($result.coordinatorId) N=$N q=$($result.threshold) SI=$($result.yes) NO=$($result.no) missing=$($result.missing) equivocation=$($result.equivocators -join ',') excluded=$($result.excluded -join ',') decision=$($result.decision) timeout=$($result.timedOut) N>=3f+1(f_real=$($ByzantineIds.Count))=$($N -ge (3 * $ByzantineIds.Count + 1))"
        $groups = $result.views | Group-Object recipientId
        foreach ($group in $groups) {
            $observed = $group.Group | Sort-Object senderId | ForEach-Object { "$($_.senderId):$($_.vote)" }
            Write-Output "VIEW receiver=$($group.Name) [$($observed -join ',')]"
        }
    }
    $publishBody = $reinforced | ConvertTo-Json -Depth 20 -Compress
    foreach ($receiver in 1..$N) {
        Invoke-RestMethod -Method Post -Uri "http://localhost:809$($receiver)/api/bft/round/$RoundId/publish" -ContentType 'application/json' -Body $publishBody -TimeoutSec 10 | Out-Null
        $nodeView = Invoke-RestMethod -Uri "http://localhost:809$($receiver)/api/bft/round/$RoundId`?participants=$N" -TimeoutSec 10
        Write-Output "NODE node=$receiver tentative=$($nodeView.tentativeDecision) published=$($nodeView.decision.decision)"
    }
    Write-Output "PUBLISHED mode=reinforced to honest/participating node views; check each /api/bft/round/$RoundId"
} finally { Pop-Location }
