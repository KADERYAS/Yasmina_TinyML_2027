# Partie 1 : classification de vibrations

Classes : `stationary` (immobile), `periodic` (va-et-vient), `impact` (tapotements sur la table).

| Dossier | Contenu |
|---|---|
| `1-DataGeneration_Arduino/` | sketch d'acquisition, scripts d'analyse, figures |
| `2-Training/` | données, notebooks, modèles `.tflite` |
| `3-Inference_Arduino/inference_vibrations/` | sketch d'inférence et modèle embarqué |
| `doc/` | [documentation détaillée](doc/documentation.md) |

Arduino exige un sketch dans un dossier du même nom : d'où le sous-dossier `inference_vibrations/`,
et la copie de `data_generation.ino` dans un dossier `data_generation/` avant compilation.
