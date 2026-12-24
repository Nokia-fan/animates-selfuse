"""Validated, atomic local configuration. The console never reads back secrets."""
import json
import math
import os
from pathlib import Path
import tempfile
import re
from urllib.parse import urlsplit
from conversation_text import VOICE_STYLE

DEFAULTS = {
    'llm_api_base': 'https://api.example.com/v1', 'llm_model': 'deepseek-v4.1-flash',
    'llm_api_key': '', 'temperature': 0.7, 'max_tokens': 256, 'context_turns': 6,
    'system_prompt': '你是Animates桌宠伴侣，说话自然亲切、简洁生动。'+VOICE_STYLE,
    'stream': True, 'tts_enabled': True, 'tts_voice': 'zh-CN-XiaoxiaoNeural',
    'include_local_context': False, 'emotion_enabled': True, 'tts_fallback_windows': True,
    'auto_reflection': False,'reflection_every_turns':6,
    'memory_pipeline_enabled': False, 'summary_send_to_api': False, 'memory_idle_seconds': 300,
    'llm_memory_enabled':False, 'diary_daily_enabled':False, 'diary_hour':2, 'diary_minute':0,
    'followup_enabled':False,'followup_delay_seconds':30,'followup_max_attempts':1,
    'reasoning_profiles': {},
    'telegram_enabled':False,'telegram_api_key':'','telegram_allowed_chats':[], 'telegram_character':'local_ani',
    'qq_enabled':False,'qq_api_base':'http://127.0.0.1:3000','qq_api_key':'','qq_event_api_key':'','qq_allowed_users':[],'qq_character':'local_ani',
    'tts_provider': 'edge', 'tts_api_base': '',
    'tts_api_key': '', 'tts_model': 'tts-1',
    'vision_enabled': False, 'vision_api_base': '', 'vision_api_key': '', 'vision_model': '',
    'stt_enabled': False, 'stt_provider': 'openai', 'stt_language': 'zh-CN', 'stt_api_base': '', 'stt_api_key': '', 'stt_model': '', 'stt_timeout': 60, 'stt_local_preview':True,
    'vad_min_rms': 12, 'vad_noise_ratio': 3, 'vad_start_ms': 200, 'vad_end_ms': 800,
    'tts_rate': 0, 'first_segment_chars': 14, 'segment_chars': 50,
    'tts_text_wait_ms': 450, 'tts_playback_buffer_ms': 900, 'context_budget_bytes': 24000,
    'tts_phrase_policy':'hybrid','tts_audio_reserve_ms':1200,
    'tts_prefetch':2,'tts_coalesce_wait_ms':80,'tts_tail_stretch_ms':120,
    'tts_stream_audio':True,'tts_first_audio_timeout':12,
    'tts_voice_profiles': {},
    'stt_realtime':True,'stt_realtime_model':'qwen3-asr-flash-realtime',
    'llm_timeout': 60, 'tts_timeout': 30, 'port': 18081, 'sample_rate': 24000,
}


class ConfigError(ValueError):
    pass


def validate(values):
    result = dict(values)
    for name, low, high, integer in (
        ('temperature', 0, 2, False), ('max_tokens', 16, 32768, True),
        ('context_turns', 0, 30, True), ('tts_rate', -50, 100, True),
        ('context_budget_bytes', 3000, 192000, True),
        ('tts_text_wait_ms', 100, 2000, True), ('tts_playback_buffer_ms', 0, 2500, True),
        ('tts_audio_reserve_ms',0,4000,True),
        ('tts_prefetch',1,2,True),('tts_coalesce_wait_ms',0,400,True),('tts_tail_stretch_ms',0,200,True),
        ('tts_first_audio_timeout',3,30,True),
        ('first_segment_chars', 4, 80, True), ('segment_chars', 12, 200, True),
        ('llm_timeout', 5, 180, True), ('tts_timeout', 5, 120, True), ('stt_timeout', 5, 180, True),
        ('vad_min_rms', 3, 3000, True), ('vad_noise_ratio', 1.5, 10, False), ('vad_start_ms', 100, 1000, True), ('vad_end_ms', 300, 3000, True),
        ('reflection_every_turns',2,30,True),
        ('memory_idle_seconds',30,86400,True),
        ('diary_hour',0,23,True), ('diary_minute',0,59,True),
        ('followup_delay_seconds',10,3600,True), ('followup_max_attempts',1,3,True),
    ):
        value = result[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ConfigError(f'{name}: 请输入有效数字')
        if not low <= value <= high or (integer and int(value) != value):
            raise ConfigError(f'{name}: 范围 {low}–{high}')
        result[name] = int(value) if integer else value
    for name in ('stream', 'tts_enabled', 'include_local_context', 'vision_enabled', 'stt_enabled','auto_reflection','stt_local_preview','emotion_enabled','tts_fallback_windows','telegram_enabled','memory_pipeline_enabled','summary_send_to_api','llm_memory_enabled','diary_daily_enabled','followup_enabled','tts_stream_audio','stt_realtime'):
        if not isinstance(result[name], bool):
            raise ConfigError(f'{name}: 需要开关值')
    if result['tts_phrase_policy'] not in ('legacy','words','hybrid'):raise ConfigError('语音分句策略无效')
    for name, limit in (('llm_api_base', 2048), ('tts_api_base', 2048), ('vision_api_base', 2048), ('stt_api_base', 2048),
                        ('llm_model', 200), ('tts_model', 200), ('vision_model', 200), ('stt_model', 200),
                        ('tts_voice', 200), ('stt_realtime_model',200), ('system_prompt', 8000), ('llm_api_key', 4096), ('tts_api_key', 4096),
                        ('vision_api_key', 4096), ('stt_api_key', 4096)):
        if not isinstance(result[name], str) or len(result[name]) > limit:
            raise ConfigError(f'{name}: 内容无效或过长')
    result['llm_api_base'] = result['llm_api_base'].strip().rstrip('/')
    if not isinstance(result['qq_enabled'],bool):raise ConfigError('QQ启用项需要开关值')
    for name in ('qq_api_key','qq_event_api_key'):
        if not isinstance(result[name],str) or len(result[name])>4096:raise ConfigError('QQ密钥无效')
    if not isinstance(result['qq_api_base'],str) or len(result['qq_api_base'])>2048:raise ConfigError('QQ接口地址无效')
    target=urlsplit(result['qq_api_base'])
    if target.scheme not in ('https','http') or not target.hostname or target.username or target.password or target.query or target.fragment or (target.scheme=='http' and target.hostname not in ('127.0.0.1','localhost')):raise ConfigError('QQ接口应为本机HTTP或HTTPS地址')
    result['qq_api_base']=result['qq_api_base'].rstrip('/')
    users=result['qq_allowed_users']
    if not isinstance(users,list) or len(users)>50 or any(not isinstance(x,str) or not re.fullmatch(r'[1-9][0-9]{0,19}',x) for x in users):raise ConfigError('QQ私聊白名单应为数字账号列表')
    if result['qq_enabled'] and (not users or len(result['qq_event_api_key'])<16):raise ConfigError('启用QQ前请设置私聊白名单和至少16位事件签名密钥')
    from native_control import CHARACTERS
    if not isinstance(result['qq_character'],str) or result['qq_character'] not in CHARACTERS:raise ConfigError('QQ角色无效')
    if not isinstance(result['telegram_character'],str) or result['telegram_character'] not in CHARACTERS:raise ConfigError('Telegram角色无效')
    if not isinstance(result['telegram_api_key'],str) or len(result['telegram_api_key'])>300:raise ConfigError('Telegram Token格式无效')
    if result['telegram_api_key'] and not re.fullmatch(r'[0-9]+:[A-Za-z0-9_-]+',result['telegram_api_key']):raise ConfigError('请填写BotFather提供的机器人Token')
    chats=result['telegram_allowed_chats']
    if not isinstance(chats,list) or len(chats)>50 or any(not isinstance(x,str) or not re.fullmatch(r'[1-9][0-9]{0,19}',x) for x in chats):raise ConfigError('Telegram仅支持私聊，请填写数字chat_id列表')
    if result['telegram_enabled'] and (not result['telegram_api_key'] or not chats):raise ConfigError('启用Telegram前请填写Token和允许的私聊chat_id')
    profiles = result['reasoning_profiles']
    if not isinstance(profiles, dict) or len(profiles) > 100:
        raise ConfigError('思考配置无效')
    for key, profile in profiles.items():
        if not isinstance(key, str) or len(key) > 2300 or not isinstance(profile, dict) or set(profile) != {'protocol', 'mode', 'effort'}:
            raise ConfigError('每个模型的思考配置必须包含协议、开关和强度')
        if profile['protocol'] not in ('default', 'deepseek', 'openai') or profile['mode'] not in ('default', 'on', 'off'):
            raise ConfigError('思考协议或开关无效')
        efforts = ('default', 'low', 'high', 'max') if profile['protocol'] == 'deepseek' else ('default', 'minimal', 'low', 'medium', 'high', 'xhigh', 'max')
        if profile['effort'] not in efforts:
            raise ConfigError('思考强度与所选协议不匹配')
    from voice_router import validate_voice_profiles
    try:
        result['tts_voice_profiles'] = validate_voice_profiles(result['tts_voice_profiles'])
    except ValueError as exc:
        raise ConfigError(str(exc)) from None
    url = urlsplit(result['llm_api_base'])
    if url.scheme not in ('http', 'https') or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ConfigError('API 地址需要完整的 http(s) 地址，不要在地址中放密钥')
    if not result['llm_model'].strip() or not result['tts_voice'].strip():
        raise ConfigError('模型名称和音色名称不能为空')
    if result['tts_provider'] not in ('edge', 'openai', 'windows','bailian'):
        raise ConfigError('语音类型无效')
    if result['stt_provider'] not in ('openai','windows','azure','bailian') or result['stt_language'] not in ('zh-CN','en-US'):
        raise ConfigError('语音识别来源或语言无效')
    if result['stt_enabled'] and result['stt_provider']=='azure':
        target=urlsplit(result['stt_api_base'].strip())
        if target.scheme!='https' or not target.hostname or target.username or target.password or target.query or target.fragment:
            raise ConfigError('Azure 识别需要 HTTPS 资源地址，例如 https://资源名.cognitiveservices.azure.com；不要附加路径或密钥')
        if target.path not in ('','/'):
            raise ConfigError('Azure 地址只填资源域名，不附加识别路径')
        if not result['stt_api_key'].strip():raise ConfigError('请在本机设置填写 Azure Speech 资源密钥')
    for prefix in ('tts','stt'):
        if result[prefix+'_provider']!='bailian':continue
        target=urlsplit(result[prefix+'_api_base'].strip())
        if target.scheme!='https' and not (target.scheme=='http' and target.hostname in ('localhost','127.0.0.1')):
            raise ConfigError('百炼接口需要HTTPS地址')
        if not result[prefix+'_api_key'].strip():raise ConfigError('请在本机填写百炼'+prefix.upper()+'密钥')
        if prefix=='tts':
            if target.path not in ('','/'):raise ConfigError('百炼TTS只填地域域名，不附加路径')
            if 'realtime' not in result['tts_model']:raise ConfigError('百炼TTS本入口使用实时模型，例如qwen3-tts-flash-realtime')
            if result['tts_rate']!=0:raise ConfigError('百炼TTS本入口暂按模型原速发声，请将语速设为0')
    for prefix, enabled, label in (('tts', result['tts_provider'] in ('openai','bailian'), '语音'), ('vision', result['vision_enabled'] and bool(result['vision_api_base'] or result['vision_model'] or result['vision_api_key']), '视觉'), ('stt', result['stt_enabled'] and result['stt_provider'] in ('openai','bailian'), '识别')):
        address = result[prefix + '_api_base'].strip().rstrip('/')
        if address or enabled:
            target = urlsplit(address)
            if target.scheme not in ('http', 'https') or not target.hostname or target.username or target.password or target.query or target.fragment:
                raise ConfigError(label + ' API 基础地址无效，不能使用空地址或带凭据的 URL')
        if enabled and not result[prefix + '_model'].strip():
            raise ConfigError(label + '模型名称不能为空')
        result[prefix + '_api_base'] = address
    if result['first_segment_chars'] > result['segment_chars']:
        raise ConfigError('首段字数不能大于后续分段字数')
    return result


class Settings:
    def __init__(self, path):
        self.path = Path(path)
        raw = json.loads(self.path.read_text(encoding='utf-8-sig')) if self.path.exists() else {}
        self.values = validate({**DEFAULTS, **raw})

    def public(self):
        return {**{k: self.values[k] for k in DEFAULTS if k not in ('llm_api_key', 'tts_api_key', 'vision_api_key', 'stt_api_key','telegram_api_key','qq_api_key','qq_event_api_key')},
                'api_key_configured': bool(self.values['llm_api_key']),
                **{prefix + '_key_configured': bool(self.values[prefix + '_api_key']) for prefix in ('tts', 'vision', 'stt','telegram','qq','qq_event')}}

    def update(self, changes):
        allowed = set(DEFAULTS) - {'port', 'sample_rate'}
        clear_fields = {'clear_api_key': 'llm_api_key', **{'clear_' + prefix + '_api_key': prefix + '_api_key' for prefix in ('tts', 'vision', 'stt','telegram','qq','qq_event')}}
        if not isinstance(changes, dict) or set(changes) - (allowed | set(clear_fields)):
            raise ConfigError('含未知字段；端口与采样率由客户端协议固定，不在面板中修改')
        updated = dict(self.values)
        for name, value in changes.items():
            if name in clear_fields:
                if not isinstance(value, bool):
                    raise ConfigError('clear_api_key: 需要开关值')
            elif not name.endswith('_api_key') or value:
                updated[name] = value
        for flag, key in clear_fields.items():
            if changes.get(flag):
                updated[key] = ''
        updated = validate(updated)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Keep one local recoverable copy, never include it in delivery archives.
        if self.path.exists():
            backup = self.path.with_name('bridge_config.local-backup.json')
            backup.write_bytes(self.path.read_bytes())
        temp_name = None
        try:
            with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=self.path.parent, delete=False) as temp:
                temp_name = temp.name
                json.dump(updated, temp, ensure_ascii=False, indent=2)
                temp.flush()
                os.fsync(temp.fileno())
            os.replace(temp_name, self.path)
        finally:
            if temp_name and os.path.exists(temp_name):
                os.unlink(temp_name)
        self.values = updated
        return self.public()
