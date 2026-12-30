import argparse, array, csv, shutil, sys, time, wave
from pathlib import Path
import serial

MOTS = {"resistance": "RÉSISTANCE", "relais": "RELAIS", "capacite": "CAPACITÉ",
        "microcontroleur": "MICROCONTRÔLEUR", "noise": "RIEN (bruit de fond)",
        "unknown": "UN AUTRE MOT (bonjour, diode...)"}
RACINE = Path("data_audio")


def enregistrer(port):
    port.reset_input_buffer()
    port.write(b"r")
    print("  ENREGISTREMENT EN COURS (1,5 s) : PARLEZ", flush=True)
    entete = port.readline().decode(errors="replace").strip()
    brut = port.read(48000)
    if entete != "AUDIO 16000 24000" or len(brut) != 48000:
        sys.exit(f"ERREUR : réponse {entete!r}, {len(brut)} octets")
    return brut


def qualite(brut, mot):
    x = array.array("h", brut)
    moy = sum(x) / len(x)
    y = [abs(v - moy) for v in x]
    crete = max(y)
    defauts = []
    if max(map(abs, x)) >= 32000:
        defauts.append("saturation")
    if mot != "noise":
        if crete < 500:
            defauts.append("signal trop faible")
        elif max(y[:800] + y[-800:]) > 0.3 * crete:
            defauts.append("mot peut-être coupé")
    print(f"  crête {crete:.0f} | {'VALIDE' if not defauts else 'INVALIDE : ' + ', '.join(defauts)}")
    return int(crete), defauts


def essai(port, a, mot, i):
    k = 1
    while any(RACINE.glob(f"*/{a.session}/{mot}.{a.session}_{a.nom}_t{k:02d}.wav")):
        k += 1
    nom = f"{mot}.{a.session}_{a.nom}_t{k:02d}"
    print(f"\n=== {nom}  ({i}/{a.n}) ===\n  MOT À DIRE : >>> {MOTS[mot]} <<<")
    input("  Appuyez sur Entrée pour lancer le compte à rebours ")
    for s in (3, 2, 1):
        print(f"  départ dans {s}...", flush=True)
        time.sleep(1)
    brut = enregistrer(port)
    crete, defauts = qualite(brut, mot)
    rep = input(f"  Accepter cet essai ? [{'o/N' if defauts else 'O/n'}] ").strip().lower()
    ok = rep == "o" if defauts else rep != "n"
    chemin = RACINE / ("raw" if ok else "rejected") / a.session / f"{nom}.wav"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(chemin), "wb") as w:
        w.setparams((1, 2, 16000, 0, "NONE", ""))
        w.writeframes(brut)
    manifeste = RACINE / "manifest.csv"
    nouveau = not manifeste.exists()
    with manifeste.open("a", newline="") as f:
        out = csv.writer(f)
        if nouveau:
            out.writerow(["fichier", "session", "mot", "locuteur", "crete", "valid"])
        out.writerow([chemin.name, a.session, mot, a.nom, crete, int(ok)])
    print(f"  -> {'ACCEPTÉ' if ok else 'REFUSÉ'} : {chemin}")
    return ok


def export(test):
    for dossier in ("train", "test"):
        shutil.rmtree(RACINE / "import_ei" / dossier, ignore_errors=True)
        (RACINE / "import_ei" / dossier).mkdir(parents=True)
    for f in sorted(RACINE.glob("raw/*/*.wav")):
        dest = "test" if f.parent.name == test else "train"
        shutil.copy(f, RACINE / "import_ei" / dest)
    for dossier in ("train", "test"):
        print(dossier, ":", len(list((RACINE / "import_ei" / dossier).glob("*.wav"))), "fichiers")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["guided", "export"])
    p.add_argument("--session", help="s01 à s05")
    p.add_argument("--port", default="/dev/ttyACM0")
    p.add_argument("--nom", default="ing")
    p.add_argument("--n", type=int, default=10, help="essais acceptés par mot")
    p.add_argument("--test-session", default="s05")
    a = p.parse_args()
    if a.cmd == "export":
        return export(a.test_session)
    if not a.session:
        p.error("--session est obligatoire")
    with serial.Serial(a.port, 115200, timeout=5) as port:
        time.sleep(2)
        for mot in MOTS:
            faits = len(list(RACINE.glob(f"raw/{a.session}/{mot}.{a.session}_{a.nom}_*.wav")))
            while faits < a.n:
                faits += essai(port, a, mot, faits + 1)
    print(f"\nBilan session {a.session} : terminée")


if __name__ == "__main__":
    main()
