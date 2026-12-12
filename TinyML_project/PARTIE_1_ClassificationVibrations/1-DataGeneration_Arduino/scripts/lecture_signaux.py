import matplotlib
matplotlib.use("Agg")
import pandas as pd
import matplotlib.pyplot as plt

session = "s01"
for geste in ["stationary", "periodic", "impact"]:
    # Chemin du fichier CSV
    path = f"data/raw/{session}/{session}_{geste}_t01.csv"

    # Lecture des données
    df = pd.read_csv(path)

    # Conversion du temps en secondes
    t = df["t_us"] / 1e6

    # Création du graphique (une figure par geste)
    plt.figure(figsize=(12, 5))
    for axis in ["ax_g", "ay_g", "az_g"]:
        plt.plot(t, df[axis], label=axis)

    plt.xlabel("Temps (s)")
    plt.ylabel("Accélération (g)")
    plt.title(f"Signal du geste {geste} - Session {session}")
    plt.legend()
    plt.grid()

    sortie = f"signal_{geste}_{session}.png"
    plt.savefig(sortie, dpi=150)
    plt.close()
    print("écrit :", sortie)
