#!/usr/bin/env python3
"""Genera la cama de jazz suave de SEA Hub, sin samples ni licencias.

Todo es síntesis aditiva propia (numpy): piano eléctrico con armónicos y
decaimiento tipo piano, bajo caminando en negras y brushing de ruido filtrado
a ritmo de swing. Progresión ii-V-I-vi en Do (Dm7 - G7 - Cmaj7 - Am7).

Salida: public/music.wav, 44.1 kHz, estéreo, 16 bit, pico ≈ -20 dBFS.

Uso: python3 scripts/make-music.py
"""

from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

SR = 44100
BPM = 76.0
BEAT = 60.0 / BPM
BAR = 4.0 * BEAT
DURATION = 66.0  # cubre de sobra los 49 s del vídeo; luego se recorta
N = int(DURATION * SR)

RNG = np.random.default_rng(20261204)

# ---------------------------------------------------------------- utilidades


def hz(midi: float) -> float:
    return 440.0 * 2.0 ** ((midi - 69.0) / 12.0)


def pan_gains(pan: float) -> tuple[float, float]:
    """pan -1..1 → ganancias constantes en potencia."""
    angle = (pan + 1.0) * math.pi / 4.0
    return math.cos(angle), math.sin(angle)


def add(buf: np.ndarray, start: int, sig: np.ndarray, pan: float) -> None:
    lo = max(0, start)
    hi = min(N, start + sig.shape[0])
    if hi <= lo:
        return
    offset = lo - start
    seg = sig[offset : offset + (hi - lo)]
    g_l, g_r = pan_gains(pan)
    buf[0, lo:hi] += seg * g_l
    buf[1, lo:hi] += seg * g_r


# ------------------------------------------------------------ instrumentos

# Amplitudes y constantes de decaimiento por armónico (piano eléctrico).
EP_HARMONICS = (
    (1, 1.00, 2.6),
    (2, 0.42, 1.7),
    (3, 0.20, 1.15),
    (4, 0.11, 0.85),
    (5, 0.06, 0.62),
    (6, 0.035, 0.5),
    (7, 0.02, 0.42),
    (8, 0.012, 0.36),
)


def ep_note(midi: float, dur: float, vel: float = 1.0) -> np.ndarray:
    """Nota de piano eléctrico: armónicos suaves + tine + envolvente de piano."""
    freq = hz(midi)
    n = int(dur * SR)
    t = np.arange(n) / SR
    sig = np.zeros(n)

    for k, amp, tau in EP_HARMONICS:
        # ligera inharmonicidad, como las cuerdas de un Rhodes
        f = freq * k * (1.0 + 0.00035 * (k * k - 1))
        phase = RNG.random() * 2.0 * math.pi
        sig += amp * np.exp(-t / tau) * np.sin(2.0 * math.pi * f * t + phase)

    # golpe metálico del ataque (tine), muy breve
    sig += 0.06 * vel * np.exp(-t / 0.09) * np.sin(2 * math.pi * freq * 7.03 * t)

    # envolvente de amplitud: ataque rápido, caída natural, release corto
    attack = 1.0 - np.exp(-t / 0.004)
    release = np.ones(n)
    rel = min(n, int(0.16 * SR))
    if rel > 0:
        release[-rel:] = np.linspace(1.0, 0.0, rel) ** 2
    sig *= attack * release

    # saturación muy suave: redondea los picos sin ensuciar
    sig = np.tanh(sig * 0.9) / np.tanh(0.9)

    # trémolo lento y leve, típico del Rhodes
    sig *= 1.0 + 0.035 * np.sin(2 * math.pi * 4.6 * t + RNG.random() * 6.28)

    peak = np.max(np.abs(sig)) or 1.0
    return (sig / peak) * vel


def bass_note(midi: float, dur: float, vel: float = 1.0) -> np.ndarray:
    freq = hz(midi)
    n = int(dur * SR)
    t = np.arange(n) / SR
    sig = (
        np.sin(2 * math.pi * freq * t)
        + 0.30 * np.sin(2 * math.pi * freq * 2 * t + 0.4)
        + 0.10 * np.sin(2 * math.pi * freq * 3 * t + 1.1)
    )
    body = 1.0 - np.exp(-t / 0.009)
    decay = np.exp(-t / 0.55)
    release = np.ones(n)
    rel = min(n, int(0.07 * SR))
    if rel > 0:
        release[-rel:] = np.linspace(1.0, 0.0, rel) ** 2
    sig *= body * decay * release
    peak = np.max(np.abs(sig)) or 1.0
    return (sig / peak) * vel


def band_noise(n: int, lo: float, hi: float) -> np.ndarray:
    """Ruido blanco filtrado en banda con una máscara en frecuencia."""
    x = RNG.standard_normal(n)
    spec = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    mask = np.clip((freqs - lo) / max(1.0, (lo * 0.35)), 0.0, 1.0)
    mask *= np.clip((hi - freqs) / max(1.0, (hi * 0.25)), 0.0, 1.0)
    return np.fft.irfft(spec * mask, n)


def brush(dur: float = 0.42, vel: float = 1.0) -> np.ndarray:
    """Escobilla: siseo de banda alta con ataque corto y cola suave."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = band_noise(n, 1800.0, 9500.0)
    env = (1.0 - np.exp(-t / 0.006)) * np.exp(-t / 0.16)
    env += 0.16 * np.exp(-t / 0.30)
    sig = noise * env
    peak = np.max(np.abs(sig)) or 1.0
    return (sig / peak) * vel


# ------------------------------------------------------------------ arreglo

CHORDS = {
    # voicing de piano (MIDI), notas del acorde
    "Dm7": [62, 65, 69, 72],  # D4 F4 A4 C5
    "G7": [59, 62, 65, 71],  # B3 D4 F4 B4(7ª en A? se ajusta abajo)
    "Cmaj7": [60, 64, 67, 71],  # C4 E4 G4 B4
    "Am7": [57, 60, 64, 67],  # A3 C4 E4 G4
}
CHORDS["G7"] = [59, 62, 65, 69]  # B3 D4 F4 A4 (9ª): más aire

BASS = {
    "Dm7": [38, 41, 45, 48],  # D2 F2 A2 C3
    "G7": [43, 47, 50, 41],  # G2 B2 D3 F2
    "Cmaj7": [36, 40, 43, 47],  # C2 E2 G2 B2
    "Am7": [33, 36, 40, 43],  # A1 C2 E2 G2
}

PROGRESSION = ["Dm7", "G7", "Cmaj7", "Am7"]
BARS_PER_CHORD = 2

buffer = np.zeros((2, N), dtype=np.float64)

n_bars = int(math.ceil(DURATION / BAR))

for bar in range(n_bars):
    chord = PROGRESSION[(bar // BARS_PER_CHORD) % len(PROGRESSION)]
    bar_start = bar * BAR

    # --- piano: comping sincopado (1, 2 y medio, 3 y medio)
    for beat, vel, dur_beats in ((0.0, 0.95, 2.3), (1.5, 0.62, 1.5), (2.5, 0.55, 1.4)):
        start = bar_start + beat * BEAT
        if start >= DURATION:
            continue
        jitter = RNG.normal(0, 0.006)
        for i, midi in enumerate(CHORDS[chord]):
            note = ep_note(
                midi + RNG.normal(0, 0.02),
                dur_beats * BEAT,
                vel * (0.9 + RNG.normal(0, 0.05)),
            )
            pan = (-0.22, 0.16, -0.10, 0.24)[i]
            add(buffer, int((start + jitter) * SR), note, pan)

    # --- bajo caminando: cuatro negras por compás
    for beat, midi in enumerate(BASS[chord]):
        start = bar_start + beat * BEAT + RNG.normal(0, 0.005)
        note = bass_note(midi, BEAT * 0.98, 0.95 + RNG.normal(0, 0.03))
        add(buffer, int(start * SR), note, 0.0)

    # --- brushing en corcheas con swing (2/3 + 1/3)
    for beat in range(4):
        for offset, vel in ((0.0, 0.5), (2.0 / 3.0, 0.3)):
            start = bar_start + (beat + offset) * BEAT
            if start >= DURATION:
                continue
            add(
                buffer,
                int((start + RNG.normal(0, 0.004)) * SR),
                brush(0.38, vel * (0.9 + RNG.normal(0, 0.06))),
                0.12 if offset == 0.0 else -0.12,
            )

# ------------------------------------------------------------------- reverb

def make_ir(seconds: float = 1.45, tau: float = 0.42, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t / tau)
    # suaviza el IR (ruido filtrado, sin agudos duros)
    ir = np.convolve(ir, np.ones(24) / 24.0, mode="same")
    ir[: int(0.02 * SR)] *= np.linspace(0.0, 1.0, int(0.02 * SR))
    # normaliza por energía: el convolver no debe amplificar la señal
    return ir / np.sqrt(np.sum(ir * ir))


def convolve(sig: np.ndarray, ir: np.ndarray) -> np.ndarray:
    size = 1 << int(math.ceil(math.log2(sig.shape[0] + ir.shape[0])))
    wet = np.fft.irfft(np.fft.rfft(sig, size) * np.fft.rfft(ir, size), size)
    return wet[: sig.shape[0]]


SEND = 0.17  # cantidad de reverb
wet = np.zeros_like(buffer)
wet[0] = convolve(buffer[0], make_ir(seed=11))
wet[1] = convolve(buffer[1], make_ir(seed=12))
mix = buffer + wet * SEND

# --------------------------------------------------------------- ecualización


def gentle_eq(x: np.ndarray) -> np.ndarray:
    """Curva fija muy suave: quita retumbe, despeja medios y abre el aire.

    Sin librerías de audio: máscara de magnitud sobre el espectro.
    """
    spec = np.fft.rfft(x, axis=1)
    freqs = np.maximum(np.fft.rfftfreq(x.shape[1], 1.0 / SR), 1e-6)

    highpass = 1.0 / (1.0 + (32.0 / freqs) ** 2) ** 2          # -24 dB/oct < 32 Hz
    log_ratio = np.log2(freqs / 320.0)
    mid_cut = 1.0 - 0.22 * np.exp(-0.5 * (log_ratio / 0.55) ** 2)  # -2 dB en 320 Hz
    air = 1.0 + 0.22 / (1.0 + (2400.0 / freqs) ** 2)            # +1,7 dB > 2,4 kHz

    return np.fft.irfft(spec * (highpass * mid_cut * air), x.shape[1], axis=1)


mix = gentle_eq(mix)

# --------------------------------------------------------- dinámica suave


def forward_max(values: np.ndarray, window: int) -> np.ndarray:
    """Máximo deslizante hacia delante (look-ahead) sin bucles por muestra."""
    out = values.copy()
    for shift in range(1, window):
        out = np.maximum(out, np.roll(values, -shift))
    return out


def bus_compress(
    x: np.ndarray,
    thresh_db: float = -12.0,
    ratio: float = 4.0,
    block_sec: float = 0.005,
    look_sec: float = 0.015,
    release_sec: float = 0.03,
) -> np.ndarray:
    """Compresor de bus con ataque instantáneo (look-ahead) y release corto.

    Se aplica sobre la mezcla normalizada a pico 1,0: doma los ataques del
    piano (lo que dispara el pico) sin comerse el cuerpo, para que la música
    se oiga a pico -20 dBFS sin resultar casi inaudible.
    """
    block = int(block_sec * SR)
    nblocks = int(math.ceil(x.shape[1] / block))
    padded = np.zeros((2, nblocks * block))
    padded[:, : x.shape[1]] = x
    env = np.max(np.abs(padded.reshape(2, nblocks, block)), axis=(0, 2))
    env = forward_max(env, max(1, int(look_sec / block_sec)))
    env_db = 20.0 * np.log10(np.maximum(env, 1e-9))
    gain_db = np.minimum(0.0, (thresh_db - env_db) * (1.0 - 1.0 / ratio))
    win = max(1, int(release_sec / block_sec))
    gain_db = np.convolve(gain_db, np.ones(win) / win, mode="same")
    centers = np.arange(nblocks) * block + block / 2.0
    gain = np.interp(np.arange(x.shape[1]), centers, 10.0 ** (gain_db / 20.0))
    return x * gain


mix /= np.max(np.abs(mix))
mix = bus_compress(mix)

# ------------------------------------------------------------ normalización

# Pico ≈ -20 dBFS (0,1 de fondo de escala): música de adorno, no protagonista.
TARGET_PEAK = 10.0 ** (-20.0 / 20.0)
peak = np.max(np.abs(mix))
mix *= TARGET_PEAK / peak

# 16 bit entero
pcm = np.clip(mix, -1.0, 1.0).T  # (N, 2)
pcm_i16 = np.round(pcm * 32767.0).astype(np.int16)

out = Path(__file__).resolve().parent.parent / "public" / "music.wav"
out.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(out), "wb") as fh:
    fh.setnchannels(2)
    fh.setsampwidth(2)
    fh.setframerate(SR)
    fh.writeframes(pcm_i16.tobytes())

peak_db = 20.0 * math.log10(np.max(np.abs(mix)))
rms_db = 20.0 * math.log10(np.sqrt(np.mean(mix**2)) + 1e-12)
print(f"escrito {out}  {DURATION:.1f}s  {SR} Hz estéreo")
print(f"pico {peak_db:+.1f} dBFS · RMS {rms_db:+.1f} dBFS · {BPM:.0f} BPM")
