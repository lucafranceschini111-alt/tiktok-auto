"""Sottofondo originale, molto leggero: battito morbido, accordo sospeso e un fruscio a ogni cambio d'immagine."""
import wave

import numpy as np

HZ = 44100


def _basso(x, hz):
    f = np.fft.rfft(x)
    k = np.fft.rfftfreq(len(x), 1 / HZ)
    return np.fft.irfft(f / (1 + (k / hz) ** 4), len(x))


def crea_musica(dest, durata, cambi, seme=0):
    rng = np.random.default_rng(seme)
    n = int(durata * HZ)
    out = np.zeros(n + HZ)
    battito = 60 / 104

    def metti(x, t, g):
        i = int(t * HZ)
        if 0 <= i < n:
            x = x[:len(out) - i]
            out[i:i + len(x)] += g * x

    t = np.arange(int(0.35 * HZ)) / HZ
    cassa = np.sin(2 * np.pi * (46 * t + 5 * (1 - np.exp(-t * 30)))) * np.exp(-t * 12)
    tic = np.diff(rng.standard_normal(int(0.05 * HZ)), prepend=0) * np.exp(-np.arange(int(0.05 * HZ)) / HZ * 90)
    base = 110 * 2 ** (rng.integers(-2, 3) / 12)
    giri = [(0, 3, 7), (-4, 0, 3), (-2, 2, 5), (-5, 0, 3)]  # minore, sospeso
    for b in range(int(durata / battito) + 1):
        metti(cassa, b * battito, 0.55 if b % 2 == 0 else 0.3)
        metti(tic, (b + 0.5) * battito, 0.10)
        if b % 4 == 0:
            tt = np.arange(int(4.4 * battito * HZ)) / HZ
            onda = np.minimum(1, tt / 0.25) * np.minimum(1, (tt[-1] - tt) / 0.35)
            acc = sum(np.sin(2 * np.pi * base * 2 ** (s / 12) * o * tt + o) / o ** 1.5 for s in giri[b // 4 % 4] for o in (1, 2, 3))
            metti(acc * onda, b * battito, 0.07)
    t = np.arange(int(0.34 * HZ)) / HZ
    soffio = _basso(rng.standard_normal(len(t)), 2600) * np.sin(np.pi * t / t[-1]) ** 2
    soffio /= np.abs(soffio).max()
    for c in cambi:
        metti(soffio, max(0, c - 0.17), 0.42)
    out = out[:n]
    out *= 0.9 / np.abs(out).max()
    with wave.open(str(dest), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(HZ)
        w.writeframes((out * 32767).astype("<i2").tobytes())
