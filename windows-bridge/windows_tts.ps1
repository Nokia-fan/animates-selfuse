$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
[Console]::InputEncoding=[Text.UTF8Encoding]::new($false)
Add-Type -AssemblyName System.Speech
$synth=[System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $voices=@($synth.GetInstalledVoices() | Where-Object {$_.Enabled})
    $chinese=$voices | Where-Object {$_.VoiceInfo.Culture.Name -like 'zh-*'} | Select-Object -First 1
    if ($chinese) {$synth.SelectVoice($chinese.VoiceInfo.Name)}
    [Console]::WriteLine('{"ready":true}')
    while ($null -ne ($line=[Console]::ReadLine())) {
        $buffer=$null
        try {
            $request=$line | ConvertFrom-Json
            if ($request.text.Length -gt 2000) {throw 'TextTooLong'}
            if ($request.voice) {$synth.SelectVoice([string]$request.voice)}
            $synth.Rate=[Math]::Max(-5,[Math]::Min(10,[int]([double]$request.rate/10)))
            $buffer=[IO.MemoryStream]::new()
            $format=[System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(24000,[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,[System.Speech.AudioFormat.AudioChannel]::Mono)
            $synth.SetOutputToAudioStream($buffer,$format)
            $synth.Speak([string]$request.text)
            $synth.SetOutputToNull()
            @{pcm=[Convert]::ToBase64String($buffer.ToArray());sample_rate=24000;voice=$synth.Voice.Name}|ConvertTo-Json -Compress | ForEach-Object {[Console]::WriteLine($_)}
        } catch {[Console]::WriteLine('{"error":"WindowsTTSError"}')}
        finally {if ($buffer) {$buffer.Dispose()}}
    }
} finally {$synth.Dispose()}
