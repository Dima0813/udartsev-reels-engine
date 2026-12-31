$InputFile = $env:UDARTSEV_SPEECH_INPUT
$OutputDir = $env:UDARTSEV_SPEECH_OUTPUT
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$data = Get-Content -LiteralPath $InputFile -Raw -Encoding UTF8 | ConvertFrom-Json
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $voice = $synth.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq $data.lang } | Select-Object -First 1
    if ($null -eq $voice) { throw 'Matching offline voice is not installed' }
    $synth.SelectVoice($voice.VoiceInfo.Name)
    $synth.Rate = 0
    for ($i=0; $i -lt $data.texts.Count; $i++) {
        $file = Join-Path $OutputDir "$i.wav"
        $synth.SetOutputToWaveFile($file)
        $synth.Speak([string]$data.texts[$i])
        $synth.SetOutputToNull()
    }
} finally { $synth.Dispose() }
