# Partie 1 : classification de vibrations

Classes : `stationary` (immobile), `periodic` (va-et-vient), `impact` (tapotements sur la table).

| Dossier | Contenu |
|---|---|
| `1-DataGeneration_Arduino/` | sketch d'acquisition, scripts d'analyse, figures |
| `2-Training/` | données, notebooks, modèles `.tflite` |
| `3-Inference_Arduino/` | sketch d'inférence et modèle embarqué |
| `doc/` | [documentation détaillée](doc/documentation.md) |

Pour compiler, copier le contenu de `3-Inference_Arduino/` dans un dossier `inference_vibrations/`
(et `data_generation.ino` dans un dossier `data_generation/`) : Arduino impose ce nom de dossier.
