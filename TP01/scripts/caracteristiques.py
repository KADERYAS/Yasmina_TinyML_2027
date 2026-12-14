import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

session = "s01"                              # changez ici pour s02, s03...
gestes = ["stationary", "periodic", "impact"]
N, HOP = 256, 128
F_MIN, F_MAX = 0.5, 10.0                     # bande d'analyse (Hz)


def fenetre_valide(seq_w, t_w):
    if np.any(np.diff(seq_w) != 1):
        return False
    dt = np.diff(t_w)
    if np.any(dt <= 0) or np.any(dt > 1.5 * np.median(dt)):
        return False
    return True


def caracteristiques(x, fs):
    """Retourne rms, crest, f_dom, p_bande, et (f, psd) pour la figure."""
    c = x - x.mean()                                   # signal centré
    rms = np.sqrt(np.mean(c ** 2))
    f = np.fft.rfftfreq(len(c), d=1 / fs)
    if rms < 1e-6:                                     # signal nul : tout à zéro
        return rms, 0.0, 0.0, 0.0, f, np.zeros_like(f)
    crest = np.max(np.abs(c)) / rms

    n = np.arange(len(c))
    w = 0.5 - 0.5 * np.cos(2 * np.pi * n / len(c))     # fenêtre de Hann
    X = np.fft.rfft(c * w)
    psd = np.abs(X) ** 2 / (fs * np.sum(w ** 2))       # densité spectrale (g²/Hz)
    psd[1:-1] *= 2                                     # spectre unilatéral

    bande = (f >= F_MIN) & (f <= F_MAX)
    f_dom = f[bande][np.argmax(psd[bande])]
    p_bande = psd[bande].sum() * (f[1] - f[0])         # intégrale sur la bande
    return rms, crest, f_dom, p_bande, f, psd


lignes, psds = [], {}
for geste in gestes:
    df = pd.read_csv(f"data/raw/{session}/{session}_{geste}_t01.csv")
    seq = df["seq"].to_numpy()
    t_us = df["t_us"].to_numpy(dtype=float)
    x = df["ax_g"].to_numpy()

    liste_psd = []
    for i in range((len(df) - N) // HOP + 1):
        d, e = i * HOP, i * HOP + N
        if not fenetre_valide(seq[d:e], t_us[d:e]):
            lignes.append({"session": session, "geste": geste, "fenetre": i,
                           "valide": False})
            continue
        fs = (N - 1) / ((t_us[e - 1] - t_us[d]) * 1e-6)
        rms, crest, f_dom, p_bande, f, psd = caracteristiques(x[d:e], fs)
        liste_psd.append((f, psd))
        lignes.append({"session": session, "geste": geste, "fenetre": i,
                       "fs_hz": fs, "valide": True, "rms_g": rms,
                       "crest_factor": crest, "dominant_hz": f_dom,
                       "band_power_g2": p_bande})
    if liste_psd:
        psds[geste] = (liste_psd[0][0], np.mean([p for _, p in liste_psd], axis=0))

res = pd.DataFrame(lignes)
res.to_csv(f"mes_features_{session}.csv", index=False)

cols = ["rms_g", "crest_factor", "dominant_hz", "band_power_g2"]
print(res.groupby("geste")["valide"].agg(["sum", "count"]).rename(
    columns={"sum": "valides", "count": "fenêtres"}))
print("\nMédianes par geste :")
print(res[res["valide"]].groupby("geste")[cols].median().loc[gestes]
      .to_string(float_format=lambda v: f"{v:.4g}"))

# Figure : densité spectrale moyenne par geste
plt.figure(figsize=(10, 5))
for geste, (f, psd) in psds.items():
    plt.semilogy(f, psd + 1e-14, label=geste)
plt.axvspan(F_MIN, F_MAX, color="grey", alpha=0.2)
plt.xlim(0, 30)
plt.xlabel("Fréquence (Hz)")
plt.ylabel("Densité spectrale (g²/Hz)")
plt.title(f"Densités spectrales moyennes - {session} (bande grise : 0,5-10 Hz)")
plt.legend()
plt.grid()
plt.tight_layout()
plt.savefig(f"psd_{session}.png", dpi=150)
print(f"\nécrit : mes_features_{session}.csv et psd_{session}.png")
