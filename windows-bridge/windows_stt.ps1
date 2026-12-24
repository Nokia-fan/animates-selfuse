param([ValidateSet('zh-CN','en-US')][string]$Language='zh-CN',[switch]$List,[switch]$Live,[int]$SampleRate=16000,[int]$Channels=1)
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
try {
    $stage='load-engine'
    Add-Type -AssemblyName System.Speech
    if($Live){
        $stage='live-recognition'
        Add-Type -Path (Join-Path $PSScriptRoot 'windows_stt_live.cs') -ReferencedAssemblies @('System.dll','System.Core.dll',[System.Speech.Recognition.SpeechRecognitionEngine].Assembly.Location)
        [WindowsLiveSpeech]::Run($Language,$SampleRate,$Channels)
        exit 0
    }
    $installed=@([System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers())
    if($List){@{recognizers=@($installed|ForEach-Object{@{id=$_.Id;language=$_.Culture.Name}})}|ConvertTo-Json -Compress -Depth 4;exit 0}
    $info=$installed|Where-Object{$_.Culture.Name -eq $Language}|Select-Object -First 1
    if(-not $info){throw 'RecognizerUnavailable'}
    $buffer=[IO.MemoryStream]::new()
    [Console]::OpenStandardInput().CopyTo($buffer)
    $buffer.Position=0
    $engine=[System.Speech.Recognition.SpeechRecognitionEngine]::new($info)
    try {
        $stage='load-grammar'
        $engine.LoadGrammar([System.Speech.Recognition.DictationGrammar]::new())
        $engine.SetInputToWaveStream($buffer)
        $stage='recognize'
        # PTT submits one completed utterance. Calling Recognize again at EOF can
        # throw after a successful result and discard that result.
        $result=$engine.Recognize([TimeSpan]::FromSeconds(10))
        $text=if($null -ne $result){$result.Text}else{''}
        @{text=$text;provider='windows';language=$Language}|ConvertTo-Json -Compress
    } finally {$engine.Dispose();$buffer.Dispose()}
} catch {
    @{error='WindowsSpeechRecognitionFailed';stage=$stage;type=$_.Exception.GetBaseException().GetType().Name;hresult=$_.Exception.GetBaseException().HResult}|ConvertTo-Json -Compress
    exit 1
}
