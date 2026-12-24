"""Unit and stream-routing tests for character + mood dynamic TTS voice selection."""
import asyncio
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge_settings import DEFAULTS, ConfigError, validate
from speech_stream import stream_audio
from voice_router import normalize_character, resolve_tts_profile, tts_warm_key, validate_voice_profiles


class FakeStreamEngine:
    def __init__(self):
        self.calls = []
        self.tts_retry_after = 0

    async def synthesize(self, text, cfg):
        self.calls.append({
            'text': text,
            'voice': cfg['tts_voice'],
            'model': cfg['tts_model'],
            'used_warm': '_tts_warm_task' in cfg,
        })
        sink = cfg.get('_pcm_sink')
        pcm = b'\x01\x00' * 4800  # 200ms @ 24kHz 16-bit mono
        if sink:
            await sink(pcm)
        cfg.get('_speech_timing', {})['actual_provider'] = 'bailian'
        return pcm


class VoiceRouterTests(unittest.TestCase):
    def test_character_normalization(self):
        self.assertEqual(normalize_character('local_ani'), 'ani')
        self.assertEqual(normalize_character('ani_01'), 'ani')
        self.assertEqual(normalize_character('LOCAL_YUKI_01'), 'yuki')
        self.assertEqual(normalize_character('Mika'), 'mika')

    def test_exact_mood_and_fallback_chain(self):
        cfg = dict(DEFAULTS)
        cfg['tts_voice'] = 'Cherry'
        cfg['tts_model'] = 'qwen3-tts-flash-realtime'
        cfg['tts_voice_profiles'] = {
            'ani': {
                'default': {'voice': 'vc_ani_default', 'model': 'qwen3-tts-vc-realtime'},
                'excitement': {'voice': 'vc_ani_excited', 'model': 'qwen3-tts-vc-realtime'},
                'love': 'vc_ani_love',
            }
        }
        # Exact mood match
        eff, meta = resolve_tts_profile(cfg, 'local_ani', 'excitement')
        self.assertEqual(eff['tts_voice'], 'vc_ani_excited')
        self.assertEqual(eff['tts_model'], 'qwen3-tts-vc-realtime')
        self.assertEqual(meta['matched'], 'ani:excitement')

        # Shorthand inherits character default model
        eff, meta = resolve_tts_profile(cfg, 'local_ani', 'love')
        self.assertEqual(eff['tts_voice'], 'vc_ani_love')
        self.assertEqual(eff['tts_model'], 'qwen3-tts-vc-realtime')
        self.assertEqual(meta['matched'], 'ani:love')

        # Unmapped mood falls back to character default
        eff, meta = resolve_tts_profile(cfg, 'local_ani', 'sad')
        self.assertEqual(eff['tts_voice'], 'vc_ani_default')
        self.assertEqual(eff['tts_model'], 'qwen3-tts-vc-realtime')
        self.assertEqual(meta['matched'], 'ani:default')

        # Unmapped character falls back to global tts_voice/tts_model
        eff, meta = resolve_tts_profile(cfg, 'local_bot', 'excitement')
        self.assertEqual(eff['tts_voice'], 'Cherry')
        self.assertEqual(eff['tts_model'], 'qwen3-tts-flash-realtime')
        self.assertEqual(meta['matched'], 'global')

    def test_neutral_preferred_over_default_for_unmapped_mood(self):
        cfg = dict(DEFAULTS)
        cfg['tts_voice_profiles'] = {
            'ani': {
                'default': {'voice': 'vc_ani_default', 'model': 'qwen3-tts-vc-realtime'},
                'neutral': {'voice': 'vc_ani_neutral', 'model': 'qwen3-tts-vc-realtime'},
            }
        }
        eff, meta = resolve_tts_profile(cfg, 'ani', 'confused')
        self.assertEqual(eff['tts_voice'], 'vc_ani_neutral')
        self.assertEqual(meta['matched'], 'ani:neutral')

    def test_settings_validation(self):
        ok = dict(DEFAULTS)
        ok['tts_voice_profiles'] = {
            'local_ani': {
                'default': {'voice': 'vc_ani_base', 'model': 'qwen3-tts-vc-realtime'},
                'love': 'vc_ani_love',
            }
        }
        validated = validate(ok)
        self.assertIn('ani', validated['tts_voice_profiles'])
        self.assertEqual(validated['tts_voice_profiles']['ani']['love'], {'voice': 'vc_ani_love'})

        bad = dict(DEFAULTS)
        bad['tts_voice_profiles'] = {'ani': {'love': {'voice': 'v1', 'unknown': 1}}}
        with self.assertRaises(ConfigError):
            validate(bad)

        bad2 = dict(DEFAULTS)
        bad2['tts_voice_profiles'] = {'ani': {'love': {'voice': ''}}}
        with self.assertRaises(ConfigError):
            validate(bad2)

    def test_stream_audio_dynamic_mood_switching_and_warm_match(self):
        async def run_case():
            engine = FakeStreamEngine()
            q = asyncio.Queue()
            await q.put(('你好呀，今天过得怎么样？', 'neutral'))
            await q.put(('太棒了！真的超级开心！', 'excitement'))
            await q.put(('辛苦啦，慢慢休息吧。', 'love'))
            await q.put(None)
            cfg = dict(DEFAULTS)
            cfg.update({
                'tts_provider': 'bailian',
                'tts_model': 'qwen3-tts-flash-realtime',
                'tts_voice': 'Cherry',
                'tts_prefetch': 2,
                'tts_coalesce_wait_ms': 0,
                '_character': 'local_ani',
                '_tts_warm_task': object(),
                '_tts_warm_key': ('vc_ani_default', 'qwen3-tts-vc-realtime', '', None, None, None),
                'tts_voice_profiles': {
                    'ani': {
                        'default': {'voice': 'vc_ani_default', 'model': 'qwen3-tts-vc-realtime'},
                        'excitement': {'voice': 'vc_ani_excited', 'model': 'qwen3-tts-vc-realtime'},
                        'love': {'voice': 'vc_ani_love', 'model': 'qwen3-tts-vc-realtime'},
                    }
                },
            })
            record = {'audio_duration_ms': 0}
            chunks = []
            async for item in stream_audio(engine, q, cfg, record, lambda: 100, lambda: None):
                chunks.append(item)
            return engine.calls, record, chunks

        calls, record, chunks = asyncio.run(run_case())
        self.assertEqual(len(calls), 3)
        self.assertEqual(calls[0]['voice'], 'vc_ani_default')
        self.assertTrue(calls[0]['used_warm'])
        self.assertEqual(calls[1]['voice'], 'vc_ani_excited')
        self.assertFalse(calls[1]['used_warm'])
        self.assertEqual(calls[2]['voice'], 'vc_ani_love')
        self.assertFalse(calls[2]['used_warm'])
        self.assertEqual([m['mood'] for m in record['tts_mood_voices']], ['neutral', 'excitement', 'love'])
        self.assertTrue(len(chunks) >= 3)

    def test_stream_audio_skips_warm_when_first_mood_voice_differs(self):
        async def run_case():
            engine = FakeStreamEngine()
            q = asyncio.Queue()
            await q.put(('哇！居然成功了！', 'excitement'))
            await q.put(None)
            cfg = dict(DEFAULTS)
            cfg.update({
                'tts_provider': 'bailian',
                'tts_model': 'qwen3-tts-flash-realtime',
                'tts_voice': 'Cherry',
                'tts_prefetch': 2,
                'tts_coalesce_wait_ms': 0,
                '_character': 'local_ani',
                '_tts_warm_task': object(),
                '_tts_warm_key': ('vc_ani_default', 'qwen3-tts-vc-realtime', '', None, None, None),
                'tts_voice_profiles': {
                    'ani': {
                        'default': {'voice': 'vc_ani_default', 'model': 'qwen3-tts-vc-realtime'},
                        'excitement': {'voice': 'vc_ani_excited', 'model': 'qwen3-tts-vc-realtime'},
                    }
                },
            })
            record = {'audio_duration_ms': 0}
            async for _ in stream_audio(engine, q, cfg, record, lambda: 100, lambda: None):
                pass
            return engine.calls

        calls = asyncio.run(run_case())
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]['voice'], 'vc_ani_excited')
        self.assertFalse(calls[0]['used_warm'])


if __name__ == '__main__':
    unittest.main()
