$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$projectRoot = $PSScriptRoot
$scenes = Get-Content -LiteralPath (Join-Path $projectRoot 'plan.json') -Raw -Encoding utf8 | ConvertFrom-Json
foreach ($scene in $scenes) {
    $speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
    try {
        $speaker.SelectVoice('Microsoft Zira Desktop')
        $speaker.Rate = -1
        $speaker.Volume = 100
        $speaker.SetOutputToWaveFile((Join-Path $projectRoot ('voice/' + $scene.id + '.wav')))
        $speaker.Speak([string]$scene.narration)
    } finally {
        $speaker.Dispose()
    }
}
Write-Output 'Recorded local computer-generated narration for every scene.'
