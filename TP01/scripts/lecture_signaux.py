import matplotlib
matplotlib.use("Agg")
import pandas as pd
import matplotlib.pyplot as plt

# Chemin du fichier CSV
path = "data/raw/s01/s01_periodic_t01.csv"

# Lecture des données
df = pd.read_csv(path)

# Conversion du temps en secondes
t = df["t_us"] / 1e6

# Création du graphique
plt.figure(figsize=(12, 5))

for axis in ["ax_g", "ay_g", "az_g"]:
    plt.plot(t, df[axis], label=axis)

plt.xlabel("Temps (s)")
plt.ylabel("Accélération (g)")
plt.title("Signal du geste Periodic - Session s01")
plt.legend()
plt.grid()

plt.savefig("signal_periodic_s01.png", dpi=150)
print("écrit : signal_periodic_s01.png")
