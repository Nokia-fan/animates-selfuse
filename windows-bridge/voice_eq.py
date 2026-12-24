"""Zero-dependency stateful 24kHz PCM16 Biquad EQ + gentle loudness presence matcher.

Used to match cloned TTS spectral brightness/presence to the original character reference
without adding latency or chunk-boundary clicks.
"""
from array import array
import math


class BiquadFilter:
    """Direct Form II Transposed biquad filter with persistent state across PCM chunks."""

    def __init__(self, b0, b1, b2, a1, a2):
        self.b0, self.b1, self.b2 = b0, b1, b2
        self.a1, self.a2 = a1, a2
        self.z1 = 0.0
        self.z2 = 0.0

    @classmethod
    def peaking(cls, sr, freq, gain_db, q=1.0):
        if abs(gain_db) < 0.05:
            return cls(1.0, 0.0, 0.0, 0.0, 0.0)
        A = 10.0 ** (gain_db / 40.0)
        w0 = 2.0 * math.pi * freq / sr
        alpha = math.sin(w0) / (2.0 * q)
        cos_w0 = math.cos(w0)
        b0 = 1.0 + alpha * A
        b1 = -2.0 * cos_w0
        b2 = 1.0 - alpha * A
        a0 = 1.0 + alpha / A
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha / A
        return cls(b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0)

    @classmethod
    def high_shelf(cls, sr, freq, gain_db, slope=0.8):
        if abs(gain_db) < 0.05:
            return cls(1.0, 0.0, 0.0, 0.0, 0.0)
        A = 10.0 ** (gain_db / 40.0)
        w0 = 2.0 * math.pi * freq / sr
        cos_w0 = math.cos(w0)
        sin_w0 = math.sin(w0)
        alpha = sin_w0 / 2.0 * math.sqrt((A + 1.0 / A) * (1.0 / slope - 1.0) + 2.0)
        sq = 2.0 * math.sqrt(A) * alpha
        b0 = A * ((A + 1.0) + (A - 1.0) * cos_w0 + sq)
        b1 = -2.0 * A * ((A - 1.0) + (A + 1.0) * cos_w0)
        b2 = A * ((A + 1.0) + (A - 1.0) * cos_w0 - sq)
        a0 = (A + 1.0) - (A - 1.0) * cos_w0 + sq
        a1 = 2.0 * ((A - 1.0) - (A + 1.0) * cos_w0)
        a2 = (A + 1.0) - (A - 1.0) * cos_w0 - sq
        return cls(b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0)

    def process_sample(self, x):
        y = self.b0 * x + self.z1
        self.z1 = self.b1 * x - self.a1 * y + self.z2
        self.z2 = self.b2 * x - self.a2 * y
        return y


class VoiceColorMatcher:
    """Stateful multi-band EQ + soft-knee limiter for matching cloned voice brightness/clarity."""

    def __init__(self, sr=24000, low_cut_db=0.0, presence_db=0.0, air_db=0.0, gain_db=0.0):
        self.filters = []
        if abs(low_cut_db) >= 0.05:
            self.filters.append(BiquadFilter.peaking(sr, 280.0, low_cut_db, q=0.9))
        if abs(presence_db) >= 0.05:
            self.filters.append(BiquadFilter.peaking(sr, 3200.0, presence_db, q=1.0))
        if abs(air_db) >= 0.05:
            self.filters.append(BiquadFilter.high_shelf(sr, 5500.0, air_db, slope=0.75))
        self.gain = 10.0 ** (gain_db / 20.0)
        self.enabled = bool(self.filters) or abs(gain_db) >= 0.05

    def process_pcm16(self, pcm: bytes) -> bytes:
        if not self.enabled or not pcm:
            return pcm
        samples = array('h')
        samples.frombytes(pcm)
        gain = self.gain
        filters = self.filters
        out = array('h', [0] * len(samples))
        for i, s in enumerate(samples):
            x = s / 32768.0
            for flt in filters:
                x = flt.process_sample(x)
            x *= gain
            # Soft limiter above 0.88 to prevent any digital clipping
            ax = abs(x)
            if ax > 0.88:
                x = math.copysign(0.88 + 0.10 * math.tanh((ax - 0.88) / 0.10), x)
            iv = int(round(x * 32767.0))
            if iv > 32767:
                iv = 32767
            elif iv < -32768:
                iv = -32768
            out[i] = iv
        return out.tobytes()
