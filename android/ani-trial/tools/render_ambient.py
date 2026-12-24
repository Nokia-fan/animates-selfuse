"""Render the trial's original, royalty-free ambient pad as a loopable WAV."""
import math
import struct
import wave
from pathlib import Path

rate = 22050
progression = ((48, 55, 59, 64), (45, 52, 55, 60), (41, 48, 52, 55), (43, 50, 55, 59))
frames_per_chord = 4 * rate
target = Path(__file__).resolve().parents[1] / 'resources' / 'ambient.wav'
with wave.open(str(target), 'wb') as track:
    track.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
    for chord in progression:
        frames = bytearray()
        for index in range(frames_per_chord):
            elapsed = index / rate
            envelope = min(1, elapsed / .6, (4 - elapsed) / .8)
            wave_sum = 0.
            for position, pitch in enumerate(chord):
                angle = math.tau * 440 * 2 ** ((pitch - 69) / 12) * elapsed
                wave_sum += (math.sin(angle) + .15 * math.sin(angle * 2)) / (1 + position * .2)
            frames += struct.pack('<h', int(wave_sum * envelope * 1900))
        track.writeframes(frames)
