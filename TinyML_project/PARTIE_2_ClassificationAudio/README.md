# Partie 2 : reconnaissance de mots-clés

## Objectif
Reconnaître quatre mots directement sur l'Arduino Nano 33 BLE Sense : `resistance`, `relais`,
`capacite`, `microcontroleur`. Deux classes complètent le modèle : `noise` (bruit de fond) et
`unknown` (autres mots).

Chaîne : micro PDM → MFCC → réseau int8 (Edge Impulse) → JSON sur port série → Node-RED.

## Matériel et logiciels
- Arduino Nano 33 BLE Sense (première version) et câble USB, sous Ubuntu.
- Dépôt du cours [TinyML2027](https://github.com/wld-code/TinyML2027), installé avec son guide `docs/INSTALLATION.md`.
- Compte Edge Impulse, Node.js 22.9 ou plus, Node-RED.

## 1. Enregistrer les données
Le micro de la carte sert à l'enregistrement, comme à l'inférence. J'ai adapté la méthode du TP1 :
des sessions séparées, et une session réservée au test.

1. Téléverser `2-ArduinoMicrophone/enregistrement_audio.ino` (dans un dossier du même nom).
2. Depuis le dépôt du cours, avec `capture_audio.py` copié à sa racine :

       uv run python capture_audio.py guided --session s01     # puis s02 à s05
       uv run python capture_audio.py export                   # sépare train et test

3. Le script guide chaque prise (compte à rebours), signale la saturation, le signal trop faible
   ou le mot peut-être coupé, et permet de refuser l'essai.

| Jeu | Sessions | Clips de 1,5 s |
|---|---|---|
| Entraînement | s01 à s04 | 240 |
| Test | s05 | 60 |

6 classes × 5 sessions × 10 prises = 300 clips (16 kHz, 16 bits, mono), un seul locuteur.
La fenêtre de 1,5 s laisse le temps de dire le mot le plus long, « microcontrôleur ».
J'ai réécouté des prises : certaines étaient mal prononcées, et les prises `unknown` ont été refaites.

![Signal, spectrogramme et spectre](doc/analyse_audio.png)

## 2. Importer dans Edge Impulse
Projet public : https://studio.edgeimpulse.com/public/1202348/live

Importer `data_audio/import_ei/train` en *Training* et `test` en *Testing*
(le nom du fichier donne le label).

![Données importées](doc/donnees.png)

## 3. Créer l'impulsion
Fenêtre 1500 ms, pas 500 ms, 16000 Hz, bloc **MFCC** puis bloc **Classification**.

![Impulsion](doc/impulse.png)

MFCC avec les paramètres par défaut : 13 coefficients par trame, soit 975 valeurs par fenêtre.

![Caractéristiques MFCC](doc/mfcc.png)

## 4. Entraîner et choisir les réglages
100 cycles, taux d'apprentissage 0,005, validation 20 %.
Réseau : Conv1D 8 filtres, dropout 0,25, Conv1D 16 filtres, dropout 0,25, Flatten, 6 sorties.

J'ai essayé plusieurs réglages d'augmentation des données :

| Augmentation (bruit ajouté) | Exactitude en validation | Perte |
|---|---|---|
| Aucune | 81,3 % | 0,44 |
| High (avec masquage temporel Low) | 79,2 % | 0,57 |
| **Low (avec masquage temporel Low), retenu** | **81,3 %** | **0,48** |

Les écarts sont trop faibles, avec environ 48 clips de validation, pour conclure qu'un réglage est meilleur.

Sans augmentation :

![Essai sans augmentation](doc/essai_sans_augmentation.png)

Bruit High :

![Essai avec bruit High](doc/essai_bruit_high.png)

Réglage retenu :

![Entraînement retenu](doc/entrainement.png)

## 5. Tester
Test sur s05, jamais utilisée à l'entraînement : environ 88 %.

| Classe | Rappel |
|---|---|
| resistance | 100 % |
| capacite, microcontroleur, relais | 90 % |
| noise, unknown | 80 % |

![Test](doc/test_modele.png)

![Matrice de confusion du test](doc/matrice_test.png)

## 6. Déployer sur la carte
1. Edge Impulse : *Deployment → Arduino library → Quantized (int8), EON Compiler → Build*.

![Déploiement](doc/deploiement.png)

2. Décompresser le zip.
3. Copier `audio_classification.ino` dans un dossier `audio_classification/`, puis depuis le dépôt du cours :

       ./scripts/compile.sh <chemin>/audio_classification --library <chemin>/kaderyas-project-1_inferencing
       ./scripts/upload.sh <chemin>/audio_classification

![Compilation](doc/compilation.png)

Fonctionnement : toutes les 500 ms, les dernières 1,5 s sont analysées. Un mot est envoyé si son
score atteint 0,70, et n'est pas répété pendant 1,5 s. `noise` et `unknown` ne sont pas envoyés.

![Sortie JSON](doc/sortie_json.png)

| Ressource | Valeur |
|---|---|
| Flash | 162 104 octets (16 %) |
| RAM statique | 144 832 octets (55 %) |
| MFCC (estimation Edge Impulse) | 228 ms |
| Classification int8 (estimation) | 4 ms |

## 7. Afficher les résultats avec Node-RED

    npm install node-red node-red-node-serialport @flowfuse/node-red-dashboard
    npx node-red

1. Ouvrir http://127.0.0.1:1880, menu *Import*, choisir `3-NodeRED/flows.json`, puis *Deploy*.
2. Port série `/dev/ttyACM0` à 115200 bauds (à adapter). Fermer tout moniteur série.
3. Tableau de bord : http://127.0.0.1:1880/dashboard/kws

![Tableau de bord pendant un essai](doc/dashboard_live.png)

## Limites
- Un seul locuteur et 10 clips de test par classe.
- Le score de test vient d'Edge Impulse ; le modèle int8 n'a pas été mesuré séparément sur la carte.
