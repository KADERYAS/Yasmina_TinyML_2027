import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

session = "s01"                      # changez ici pour s02, s03...
fenetre_num = 5                      # numéro de la fenêtre tracée (0 à 16)
gestes = {"stationary": "immobile (stationary)",
          "periodic": "glisser (periodic)",
          "impact": "tapoter (impact)"}
N, HOP = 256, 128
F_MIN, F_MAX = 0.5, 10.0


def psd_fenetre(x, fs):
    c = x - x.mean()                                   # signal centré
    n = np.arange(len(c))
    w = 0.5 - 0.5 * np.cos(2 * np.pi * n / len(c))     # fenêtre de Hann
    X = np.fft.rfft(c * w)
    psd = np.abs(X) ** 2 / (fs * np.sum(w ** 2))       # g²/Hz
    psd[1:-1] *= 2                                     # spectre unilatéral
    f = np.fft.rfftfreq(len(c), d=1 / fs)
    return f, psd


# ---------- Figure 1 : PSD d'une fenêtre par geste ----------
fig, ax = plt.subplots(figsize=(8, 4.5))
for geste, nom in gestes.items():
    df = pd.read_csv(f"data/raw/{session}/{session}_{geste}_t01.csv")
    d = fenetre_num * HOP
    t_us = df["t_us"].to_numpy(dtype=float)[d:d + N]
    x = df["ax_g"].to_numpy()[d:d + N]
    fs = (N - 1) / ((t_us[-1] - t_us[0]) * 1e-6)

    f, psd = psd_fenetre(x, fs)
    bande = (f >= F_MIN) & (f <= F_MAX)
    k = np.argmax(psd[bande])
    f_dom, p_dom = f[bande][k], psd[bande][k]

    ligne, = ax.semilogy(f[1:], psd[1:], label=nom)
    ax.plot(f_dom, p_dom, "o", color=ligne.get_color(), markersize=7)
    print(f"{geste:11s} fs={fs:6.2f} Hz  dominant_hz={f_dom:5.2f} Hz")

ax.axvspan(F_MIN, F_MAX, color="grey", alpha=0.15, label="bande 0,5–10 Hz")
ax.set_xlabel("fréquence (Hz)")
ax.set_ylabel("PSD (g²/Hz)")
ax.set_title(f"MESURE — densité spectrale de ax, une fenêtre de 256 par "
             f"condition ({session}) ; ● = dominant_hz")
ax.legend(loc="upper right", fontsize=8)
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(f"psd_3_gestes_{session}.png", dpi=150)
plt.close()
print(f"écrit : psd_3_gestes_{session}.png")

# ---------- Figure 2 : spectrogramme des tapotements ----------
df = pd.read_csv(f"data/raw/{session}/{session}_impact_t01.csv")
t_us = df["t_us"].to_numpy(dtype=float)
fs_moy = (len(df) - 1) / ((t_us[-1] - t_us[0]) * 1e-6)
c = df["ax_g"].to_numpy() - df["ax_g"].mean()

fig, ax = plt.subplots(figsize=(10, 4.5))
_, _, _, im = ax.specgram(c, NFFT=64, Fs=fs_moy, noverlap=56,
                          cmap="viridis", scale="dB")
ax.set_xlabel("temps (s)")
ax.set_ylabel("fréquence (Hz)")
ax.set_title(f"Spectrogramme des tapotements (ax) — {session}")
fig.colorbar(im, label="dB")
plt.tight_layout()
plt.savefig(f"spectrogramme_impact_{session}.png", dpi=150)
plt.close()
print(f"écrit : spectrogramme_impact_{session}.png")
