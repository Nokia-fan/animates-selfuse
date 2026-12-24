"""Character + mood dynamic TTS voice/model routing with safe fallback."""

import re

VALID_MOODS = {
    'default', 'neutral', 'angry', 'cheerful', 'confused', 'embarrassed',
    'excitement', 'frustration', 'gentle', 'happy', 'love', 'playful',
    'sad', 'serious', 'shocked', 'stunned', 'surprised',
}


def normalize_character(character):
    key = (character or '').strip().lower()
    if key.startswith('local_'):
        key = key[6:]
    key = re.sub(r'_\d+$', '', key)
    return key


def normalize_mood(mood):
    key = (mood or 'neutral').strip().lower()
    return key or 'neutral'


def validate_voice_profiles(profiles):
    if not isinstance(profiles, dict) or len(profiles) > 32:
        raise ValueError('tts_voice_profiles 必须为角色音色映射对象（最多32个角色）')
    cleaned = {}
    for raw_char, moods in profiles.items():
        if not isinstance(raw_char, str) or not raw_char.strip() or len(raw_char) > 64:
            raise ValueError('角色音色配置的角色名无效')
        char_key = normalize_character(raw_char)
        if not isinstance(moods, dict) or len(moods) > 32:
            raise ValueError(f'角色 {char_key} 的情绪音色映射无效')
        char_map = {}
        for raw_mood, spec in moods.items():
            if not isinstance(raw_mood, str) or not raw_mood.strip() or len(raw_mood) > 40:
                raise ValueError(f'角色 {char_key} 的情绪名无效')
            mood_key = normalize_mood(raw_mood)
            if isinstance(spec, str):
                voice = spec.strip()
                if not voice or len(voice) > 200:
                    raise ValueError(f'角色 {char_key}/{mood_key} 的音色名称无效')
                char_map[mood_key] = {'voice': voice}
            elif isinstance(spec, dict):
                extra = set(spec) - {'voice', 'model', 'instruction', 'pitch', 'rate', 'volume'}
                if extra:
                    raise ValueError(f'角色 {char_key}/{mood_key} 包含不支持字段: {", ".join(sorted(extra))}')
                voice = spec.get('voice', '')
                if not isinstance(voice, str) or not voice.strip() or len(voice) > 200:
                    raise ValueError(f'角色 {char_key}/{mood_key} 的 voice 无效')
                entry = {'voice': voice.strip()}
                if 'model' in spec and spec['model'] is not None:
                    model = spec['model']
                    if not isinstance(model, str) or len(model.strip()) > 200:
                        raise ValueError(f'角色 {char_key}/{mood_key} 的 model 无效')
                    if model.strip():
                        entry['model'] = model.strip()
                if 'instruction' in spec and spec['instruction'] is not None:
                    inst = spec['instruction']
                    if not isinstance(inst, str) or len(inst.strip()) > 400:
                        raise ValueError(f'角色 {char_key}/{mood_key} 的 instruction 无效')
                    if inst.strip():
                        entry['instruction'] = inst.strip()
                for num_key, low, high in (('pitch', 0.5, 2.0), ('rate', 0.5, 2.0), ('volume', 0, 100)):
                    if num_key in spec and spec[num_key] is not None:
                        val = spec[num_key]
                        if isinstance(val, bool) or not isinstance(val, (int, float)) or not (low <= val <= high):
                            raise ValueError(f'角色 {char_key}/{mood_key} 的 {num_key} 须在 {low}–{high}')
                        entry[num_key] = int(val) if num_key == 'volume' else round(float(val), 3)
                char_map[mood_key] = entry
            else:
                raise ValueError(f'角色 {char_key}/{mood_key} 的音色配置格式无效')
        cleaned[char_key] = char_map
    return cleaned


def _extract_spec(entry):
    if isinstance(entry, str):
        return {'voice': entry.strip()}
    if isinstance(entry, dict):
        out = {'voice': str(entry.get('voice', '')).strip()}
        if entry.get('model'):
            out['model'] = str(entry['model']).strip()
        if entry.get('instruction'):
            out['instruction'] = str(entry['instruction']).strip()
        for k in ('pitch', 'rate', 'volume'):
            if entry.get(k) is not None:
                out[k] = entry[k]
        return out
    return {}


def tts_warm_key(cfg):
    return (
        cfg.get('tts_voice', ''),
        cfg.get('tts_model', ''),
        cfg.get('_tts_instruction', ''),
        cfg.get('_tts_pitch'),
        cfg.get('_tts_rate'),
        cfg.get('_tts_volume'),
    )


def resolve_tts_profile(cfg, character, mood='neutral'):
    """Resolve effective TTS voice/model/style parameters for (character, mood).

    Fallback order:
      1. profiles[char][mood]
      2. profiles[char]['neutral'] (when mood != 'neutral')
      3. profiles[char]['default']
      4. global cfg['tts_voice'] / cfg['tts_model']
    """
    profiles = cfg.get('tts_voice_profiles') or {}
    char_key = normalize_character(character)
    mood_key = normalize_mood(mood)
    base_voice = cfg['tts_voice']
    base_model = cfg['tts_model']

    char_map = profiles.get(char_key) if isinstance(profiles, dict) else None
    matched = 'global'
    voice = base_voice
    model = base_model
    instruction = ''
    pitch = None
    rate = None
    volume = None

    if isinstance(char_map, dict) and char_map:
        default_spec = _extract_spec(char_map.get('default'))
        candidates = [mood_key]
        if mood_key != 'neutral':
            candidates.append('neutral')
        candidates.append('default')
        for key in candidates:
            if key in char_map:
                sp = _extract_spec(char_map[key])
                if sp.get('voice'):
                    voice = sp['voice']
                    model = sp.get('model') or default_spec.get('model') or base_model
                    instruction = sp.get('instruction') or default_spec.get('instruction') or ''
                    pitch = sp['pitch'] if 'pitch' in sp else default_spec.get('pitch')
                    rate = sp['rate'] if 'rate' in sp else default_spec.get('rate')
                    volume = sp['volume'] if 'volume' in sp else default_spec.get('volume')
                    matched = f'{char_key}:{key}'
                    break

    effective = dict(cfg)
    effective['tts_voice'] = voice
    effective['tts_model'] = model
    if instruction:
        effective['_tts_instruction'] = instruction
    else:
        effective.pop('_tts_instruction', None)
    for k, val in (('_tts_pitch', pitch), ('_tts_rate', rate), ('_tts_volume', volume)):
        if val is not None:
            effective[k] = val
        else:
            effective.pop(k, None)
    meta = {
        'character': char_key or 'default',
        'mood': mood_key,
        'voice': voice,
        'model': model,
        'matched': matched,
    }
    if instruction:
        meta['instruction'] = instruction
    if pitch is not None:
        meta['pitch'] = pitch
    if rate is not None:
        meta['rate'] = rate
    if volume is not None:
        meta['volume'] = volume
    return effective, meta
