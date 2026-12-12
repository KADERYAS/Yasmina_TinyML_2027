import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Lecture de la table de caractéristiques
df = pd.read_csv("results/tp01/features.csv")

# Fenêtres valides uniquement
df = df[df["valid"].astype(str).str.lower().isin(["1", "true"])].copy()

gestes = ["stationary", "periodic", "impact"]
couleurs = {"stationary": "tab:blue", "periodic": "tab:orange", "impact": "tab:green"}
sessions = sorted(df["session_id"].astype(str).unique())
marqueurs = dict(zip(sessions, ["o", "s", "^", "D", "x"]))

# ---------- Figure 1 : nuages de points ----------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.8))
for g in gestes:
    for s in sessions:
        d = df[(df["condition"] == g) & (df["session_id"].astype(str) == s)]
        a1.scatter(d["rms_g"], d["crest_factor"], color=couleurs[g],
                   marker=marqueurs[s], s=22, alpha=0.75)
        a2.scatter(d["dominant_hz"], d["band_power_g2"], color=couleurs[g],
                   marker=marqueurs[s], s=22, alpha=0.75)

# Légende : couleur = geste, forme = session
for g in gestes:
    a1.scatter([], [], color=couleurs[g], label=g)
for s in sessions:
    a1.scatter([], [], color="grey", marker=marqueurs[s], label=s)
a1.legend(fontsize=7, loc="upper right")

a1.set_xscale("log")
a1.set_xlabel("rms_g (g, échelle log)")
a1.set_ylabel("crest_factor")
a2.set_yscale("log")
a2.set_xlabel("dominant_hz (Hz)")
a2.set_ylabel("band_power_g2 (g², log)")
for ax in (a1, a2):
    ax.grid(alpha=0.3)
fig.suptitle(f"MESURE — les 4 features des {len(df)} fenêtres "
             f"({len(sessions)} sessions ; couleur = geste, forme = session)",
             fontsize=10)
plt.tight_layout()
plt.savefig("features_nuages.png", dpi=150)
plt.close()

# ---------- Figure 2 : distribution de chaque caractéristique par geste ----------
cols = ["rms_g", "crest_factor", "dominant_hz", "band_power_g2"]
fig, axes = plt.subplots(1, 4, figsize=(13, 4))
for ax, c in zip(axes, cols):
    ax.boxplot([df[df["condition"] == g][c].dropna() for g in gestes],
               tick_labels=gestes)
    ax.set_title(c)
    if c in ("rms_g", "band_power_g2"):
        ax.set_yscale("log")
    ax.tick_params(axis="x", labelsize=7)
    ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("features_boites.png", dpi=150)
plt.close()

print("fenêtres valides :", len(df))
print(df.groupby(["session_id", "condition"]).size().unstack())
print("écrit : features_nuages.png et features_boites.png")
