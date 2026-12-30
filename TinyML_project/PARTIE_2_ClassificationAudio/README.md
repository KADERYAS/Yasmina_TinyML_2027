# Partie 2 : reconnaissance de mots-clés

Mots : `resistance`, `relais`, `capacite`, `microcontroleur`, plus les classes `noise` et `unknown`.

Chaîne : micro PDM → MFCC → réseau (Edge Impulse, int8) → JSON sur port série → Node-RED.

| Dossier | Contenu |
|---|---|
| `1-EdgeImpulse/` | lien du projet et instructions |
| `2-ArduinoMicrophone/` | `audio_classification.ino` (inférence), outils d'enregistrement |
| `3-NodeRED/` | `flows.json` et capture du tableau de bord |
| `doc/` | [documentation détaillée](doc/documentation.md) |
