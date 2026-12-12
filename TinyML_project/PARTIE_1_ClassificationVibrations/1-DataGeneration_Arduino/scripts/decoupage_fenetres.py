import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

session = "s01"          # changez ici pour s02, s03...
geste = "periodic"       # stationary, periodic ou impact
N = 256                  # taille d'une fenêtre (mesures)
HOP = 128                # décalage entre deux fenêtres (mesures)

path = f"data/raw/{session}/{session}_{geste}_t01.csv"
df = pd.read_csv(path)

seq = df["seq"].to_numpy()
t_us = df["t_us"].to_numpy(dtype=float)
x = df["ax_g"].to_numpy()
t = t_us * 1e-6


def fenetre_valide(seq_w, t_w):
    """Valide si : pas de rupture de séquence, temps strictement croissant,
    aucun intervalle > 1,5 x la médiane des intervalles de la fenêtre."""
    if np.any(np.diff(seq_w) != 1):
        return False
    dt = np.diff(t_w)
    if np.any(dt <= 0):
        return False
    if np.any(dt > 1.5 * np.median(dt)):
        return False
    return True


n_fen = (len(df) - N) // HOP + 1
fenetres = []
for i in range(n_fen):
    d = i * HOP
    f = d + N
    ok = fenetre_valide(seq[d:f], t_us[d:f])
    duree_us = t_us[f - 1] - t_us[d]
    fs_win = (N - 1) / (duree_us * 1e-6) if duree_us > 0 else np.nan
    fenetres.append({"i": i, "debut": d, "fin": f, "t_debut_s": t[d],
                     "t_fin_s": t[f - 1], "fs_win_hz": fs_win, "valide": ok})

res = pd.DataFrame(fenetres)
print(f"{len(df)} mesures -> {n_fen} fenêtres de {N} (décalage {HOP})")
print(res.to_string(index=False, float_format=lambda v: f"{v:.2f}"))
print(f"valides : {res['valide'].sum()} / {n_fen}")
fs_moy = res.loc[res["valide"], "fs_win_hz"].mean()
print(f"cadence moyenne : {fs_moy:.2f} Hz -> Nyquist ≈ {fs_moy / 2:.1f} Hz")
print(f"durée d'une fenêtre ≈ {N / fs_moy:.2f} s")

# Figure : signal en haut, fenêtres en bas (vert = valide, rouge = invalide)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 6), sharex=True,
                               gridspec_kw={"height_ratios": [3, 1]})
ax1.plot(t, x, lw=0.8)
ax1.set_ylabel("ax_g (g)")
ax1.set_title(f"Découpage en fenêtres - {geste} - {session}")
ax1.grid()

for r in fenetres:
    couleur = "tab:green" if r["valide"] else "tab:red"
    niveau = r["i"] % 2     # deux niveaux pour voir le chevauchement
    ax2.barh(niveau, r["t_fin_s"] - r["t_debut_s"], left=r["t_debut_s"],
             height=0.8, color=couleur, edgecolor="black", alpha=0.7)
ax2.set_yticks([])
ax2.set_xlabel("Temps (s)")
ax2.set_ylabel("fenêtres")

plt.tight_layout()
sortie = f"fenetres_{geste}_{session}.png"
plt.savefig(sortie, dpi=150)
print("écrit :", sortie)
