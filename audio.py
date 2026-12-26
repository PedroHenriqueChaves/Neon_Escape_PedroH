"""Procedural Web-free audio synthesizer built strictly on Python stdlib + Pygame."""

from __future__ import annotations

import array
import math
import pygame

SAMPLE_RATE = 22050


def _generate_tone(
    freq_start: float,
    freq_end: float,
    duration: float,
    volume: float = 0.28,
    waveform: str = "sine",
    decay: float = 2.4,
) -> pygame.mixer.Sound:
    total = max(1, int(SAMPLE_RATE * duration))
    samples = array.array("h")
    phase = 0.0
    for i in range(total):
        t = i / total
        freq = freq_start + (freq_end - freq_start) * t
        phase += math.tau * freq / SAMPLE_RATE
        env = math.pow(max(0.0, 1.0 - t), decay)
        if waveform == "square":
            val = 0.65 if math.sin(phase) >= 0 else -0.65
        elif waveform == "triangle":
            val = 2.0 / math.pi * math.asin(math.sin(phase))
        elif waveform == "saw":
            val = 2.0 * ((phase / math.tau) % 1.0) - 1.0
        else:
            val = math.sin(phase)
        sample = max(-32767, min(32767, int(val * env * volume * 32767)))
        samples.append(sample)
    return pygame.mixer.Sound(buffer=samples.tobytes())


def _generate_chord(freqs: list[float], duration: float, volume: float = 0.18) -> pygame.mixer.Sound:
    total = max(1, int(SAMPLE_RATE * duration))
    samples = array.array("h")
    scale = volume / max(1, len(freqs))
    for i in range(total):
        t = i / total
        env = math.sin(math.pi * min(1.0, t * 4.0)) if t < 0.25 else math.pow(max(0.0, 1.0 - t), 1.6)
        acc = 0.0
        for f in freqs:
            acc += math.sin(math.tau * f * (i / SAMPLE_RATE))
        sample = max(-32767, min(32767, int(acc * env * scale * 32767)))
        samples.append(sample)
    return pygame.mixer.Sound(buffer=samples.tobytes())


class AudioManager:
    """Synthesizes and plays neon arcade SFX without external audio files."""

    def __init__(self, volume: float = 0.6, muted: bool = False):
        self.volume = max(0.0, min(1.0, volume))
        self.muted = muted
        self.enabled = False
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self._init_mixer()

    def _init_mixer(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1, buffer=512)
            self.enabled = True
            self._build_sounds()
            self.apply_volume()
        except pygame.error:
            self.enabled = False

    def _build_sounds(self) -> None:
        self.sounds = {
            "ui_move": _generate_tone(520, 620, 0.055, 0.18, "triangle", 2.0),
            "ui_confirm": _generate_tone(460, 880, 0.11, 0.24, "triangle", 2.2),
            "collect_energy": _generate_tone(560, 1080, 0.14, 0.25, "sine", 1.8),
            "collect_bonus": _generate_chord([660, 880, 1320], 0.22, 0.28),
            "collect_shield": _generate_chord([440, 660, 990], 0.28, 0.26),
            "collect_overcharge": _generate_tone(320, 1280, 0.22, 0.24, "triangle", 1.5),
            "dash": _generate_tone(780, 180, 0.14, 0.24, "saw", 2.1),
            "emp": _generate_tone(240, 58, 0.36, 0.34, "saw", 1.4),
            "hit": _generate_tone(210, 68, 0.24, 0.36, "square", 1.9),
            "shield_block": _generate_tone(920, 340, 0.20, 0.28, "triangle", 1.7),
            "level_up": _generate_chord([523.25, 659.25, 783.99, 1046.5], 0.36, 0.26),
            "boss_warning": _generate_tone(180, 130, 0.42, 0.30, "square", 1.1),
            "boss_hit": _generate_tone(300, 120, 0.16, 0.26, "square", 1.8),
            "boss_defeat": _generate_chord([261.63, 392.0, 523.25, 783.99], 0.55, 0.32),
            "achievement": _generate_chord([587.33, 880.0, 1174.66], 0.34, 0.26),
            "victory": _generate_chord([523.25, 659.25, 783.99, 1046.5], 0.65, 0.30),
            "game_over": _generate_tone(310, 82, 0.55, 0.32, "saw", 1.2),
        }

    def apply_volume(self) -> None:
        if not self.enabled:
            return
        effective = 0.0 if self.muted else self.volume
        for sound in self.sounds.values():
            sound.set_volume(effective)

    def set_volume(self, value: float) -> None:
        self.volume = max(0.0, min(1.0, value))
        self.apply_volume()

    def set_muted(self, muted: bool) -> None:
        self.muted = bool(muted)
        self.apply_volume()

    def play(self, name: str) -> None:
        if not self.enabled or self.muted or self.volume <= 0.0:
            return
        sound = self.sounds.get(name)
        if sound is not None:
            try:
                sound.play()
            except pygame.error:
                pass
