# Reproduire le projet Edge Impulse

## Données
Audio mono 16 kHz, 16 bits, clips de 1,5 s enregistrés avec le micro de la carte
(`capture_audio.py` avec le sketch `enregistrement_audio.ino`).
6 classes x 5 sessions x 10 prises = 300 clips, un seul locuteur.
s01 à s04 en Training (240), s05 en Testing (60). `unknown` : mots variés.

## Impulse
- Fenêtre 1500 ms, pas 500 ms, 16000 Hz.
- Bloc Audio (MFCC), paramètres par défaut (975 valeurs, 13 coefficients par trame).
- Bloc Classification.

## Entraînement
100 cycles, taux 0,005, validation 20 %. Augmentation : bruit Low, masquage temporel Low.
Réseau : Conv1D 8 filtres, dropout 0,25, Conv1D 16 filtres, dropout 0,25, Flatten, 6 sorties.

## Déploiement
Deployment → Arduino library → Quantized (int8), EON Compiler → Build.
