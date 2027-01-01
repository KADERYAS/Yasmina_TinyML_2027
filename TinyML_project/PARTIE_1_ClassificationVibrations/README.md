# Partie 1 : classification de vibrations

Classes : `stationary` (immobile), `periodic` (va-et-vient), `impact` (tapotements sur la table).

| Dossier | Contenu |
|---|---|
| `1-DataGeneration_Arduino/` | sketch d'acquisition, scripts d'analyse, figures |
| `2-Training/` | données, notebooks, modèles `.tflite` |
| `3-Inference_Arduino/` | sketch d'inférence et modèle embarqué |
| `doc/` | documentation |

Pour compiler, copier le contenu de `3-Inference_Arduino/` dans un dossier `inference_vibrations/`
(et `data_generation.ino` dans un dossier `data_generation/`) : Arduino impose ce nom de dossier.

## Chaîne de traitement
IMU (axe x, environ 119 Hz) → fenêtres de 256 mesures (pas de 128) → 4 caractéristiques
(RMS, facteur de crête, fréquence dominante, puissance de 0,5 à 10 Hz) → logarithme et
normalisation → réseau 4-8-3 (67 paramètres) → int8.

## Données
5 sessions, 1 enregistrement d'environ 20 s par classe et par session (`2-Training/dataset/`).
s01 à s04 : entraînement (204 fenêtres). s05 : test (51 fenêtres).
La normalisation est apprise sur l'entraînement seul, pour éviter toute fuite de données.

## Reproduire
1. Installer le dépôt du cours TinyML2027 (bibliothèques, scripts, paquet Python `tinyml2027`).
2. Acquisition : téléverser `data_generation.ino`, puis `uv run python -m tinyml2027.capture guided --session s01`.
3. Entraînement : exécuter `2-Training/notebooks/training_vibrations.ipynb` depuis le dépôt du cours, données dans `data/`.
4. Conversion int8 : `tp03-quantification-deploiement.ipynb`.
5. Inférence : `./scripts/compile.sh <dossier inference_vibrations>` puis `./scripts/upload.sh <dossier>`.
6. Moniteur série à 115200 bauds : `R` rejoue des exemples de référence, `L` lance le temps réel.

Configuration : carte Arduino Mbed OS Nano 33 BLE, bibliothèques `Arduino_LSM9DS1` et `Arduino_TensorFlowLite`.

## Résultats sur la session de test
| Modèle | Exactitude |
|---|---|
| Toujours la même classe | 33 % |
| Régression logistique | 82 % |
| Réseau float32 | 86 % |
| Réseau int8 (embarqué) | 98 % |

En validation croisée sur s01 à s04, le macro-F1 moyen du réseau est de 0,995.
L'écart sur s05 vient surtout de fenêtres `periodic` prises pour des `impact` par le modèle float32.
En int8, les entrées hors de la plage de calibration sont écrêtées, ce qui corrige ici ces cas :
cela ne signifie pas que la quantification améliore le modèle en général.

## Mémoire et temps
| Élément | Valeur |
|---|---|
| Modèle int8 | 2 176 octets |
| Flash (programme complet) | 183 872 octets (18 %) |
| RAM statique | 61 792 octets (23 %) |
| Tensor arena | 788 octets utilisés sur 4 096 |
| Caractéristiques | 0,61 à 0,66 ms |
| Inférence | 0,09 à 0,15 ms |

## Essais en direct (20 s par geste)
stationary 17/17, periodic 17/17, impact 14/17, soit 48/51 (journaux dans `doc/tp03/`).

![Inférence en direct](doc/inference_live.png)

## Limites
Une seule carte, peu d'enregistrements, un seul axe, gyroscope non utilisé. Version Rev2 non testée.
