$ErrorActionPreference='Stop'
$env:TEMP='G:\animates\work\download_tmp\android_toolchain'
$env:TMP=$env:TEMP
$speechFixtureDir='G:\animates\work\android_mod\fixtures'
New-Item -ItemType Directory -Path $speechFixtureDir -Force | Out-Null
Add-Type -AssemblyName System.Speech
$speechFixtureSynth = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $speechFixtureSynth.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender]::Female,[System.Speech.Synthesis.VoiceAge]::Adult,0,[System.Globalization.CultureInfo]::GetCultureInfo('zh-CN'))
    $speechFixtureFormat = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(24000,[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,[System.Speech.AudioFormat.AudioChannel]::Mono)
    $speechFixtureSynth.SetOutputToWaveFile((Join-Path $speechFixtureDir 'speech-test.wav'),$speechFixtureFormat)
    $speechFixtureSynth.Speak('这是一条用于验证语音接口的本机合成样本。')
} finally { $speechFixtureSynth.Dispose() }
Get-Item -LiteralPath (Join-Path $speechFixtureDir 'speech-test.wav') | Select-Object FullName,Length
