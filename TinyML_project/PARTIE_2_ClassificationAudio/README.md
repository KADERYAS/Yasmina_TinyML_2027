# Partie 2 : reconnaissance de mots-clés

Mots : `resistance`, `relais`, `capacite`, `microcontroleur`, plus les classes `noise` et `unknown`.

Chaîne : micro PDM → MFCC → réseau (Edge Impulse, int8) → JSON sur port série → Node-RED.

| Dossier | Contenu |
|---|---|
| `1-EdgeImpulse/` | lien du projet et instructions |
| `2-ArduinoMicrophone/` | `audio_classification.ino` (inférence), outils d'enregistrement |
| `3-NodeRED/` | `flows.json` et capture du tableau de bord |
| `doc/` | documentation |

## Micro PDM
La Nano 33 BLE Sense intègre un micro numérique PDM. La bibliothèque `PDM` livre des échantillons
de 16 bits à 16 kHz dans une fonction appelée à chaque nouveau bloc. Le gain par défaut est utilisé,
à l'enregistrement comme à l'inférence.

## Signaux enregistrés
![Signal, spectrogramme et spectre](doc/analyse_audio.png)

## Entraînement et test
Validation : 81,3 % (perte 0,48).

![Entraînement](doc/entrainement.png)

Test sur s05 (60 clips non utilisés à l'entraînement) : environ 88 %.

| Classe | Rappel |
|---|---|
| resistance | 100 % |
| capacite, microcontroleur, relais | 90 % |
| noise, unknown | 80 % |

![Test](doc/test_modele.png)

## Installer la bibliothèque Edge Impulse
Exporter la bibliothèque Arduino (voir `1-EdgeImpulse/instructions.md`), décompresser le zip, puis,
depuis le dépôt du cours :

    ./scripts/compile.sh <dossier audio_classification> --library <chemin>/kaderyas-project-1_inferencing
    ./scripts/upload.sh <dossier audio_classification>

Placer `audio_classification.ino` dans un dossier `audio_classification/` avant de compiler.

## Fonctionnement du sketch
Toutes les 500 ms, les dernières 1,5 s sont analysées. Un mot-clé est envoyé si son score atteint 0,70 ;
un même mot n'est pas répété pendant 1,5 s. `noise` et `unknown` ne sont pas envoyés.

![Sortie JSON](doc/sortie_json.png)

## Ressources
| Élément | Valeur |
|---|---|
| Flash (programme complet) | 162 104 octets (16 %) |
| RAM statique | 144 832 octets (55 %) |
| MFCC (estimation Edge Impulse) | 228 ms |
| Classification int8 (estimation) | 4 ms |

## Node-RED
    npm install node-red node-red-node-serialport @flowfuse/node-red-dashboard
    npx node-red

Node.js 22.9 ou plus. Ouvrir http://127.0.0.1:1880, menu Import, choisir `3-NodeRED/flows.json`, Deploy.
Port série : /dev/ttyACM0 à 115200 (à adapter dans le nœud série). Fermer tout moniteur série.
Tableau de bord : http://127.0.0.1:1880/dashboard/kws

![Tableau de bord](3-NodeRED/dashboard/dashboard.png)

## Limites
Un seul locuteur, 10 clips de test par classe. Le score de test a été mesuré dans Edge Impulse ;
la précision du modèle int8 sur la carte n'a pas été mesurée séparément.
