# TP03 : du modèle entraîné à l'inférence embarquée

## Objectif
Convertir le réseau du TP02 en INT8, l'installer sur une Nano 33 BLE Sense V1 (capteur LSM9DS1) et vérifier que ses calculs concordent avec ceux de l'ordinateur.

## Entrées et sorties du réseau
Chaque fenêtre de 256 mesures de l'accélération sur l'axe x est résumée par 4 caractéristiques.

| Caractéristique | Ce qu'elle mesure | Préparation avant le réseau |
|---|---|---|
| RMS | intensité du mouvement | logarithme, standardisation, INT8 |
| Facteur de crête | présence de pics | standardisation, INT8 |
| Fréquence dominante | rythme principal | standardisation, INT8 |
| Puissance de bande | énergie entre 0,5 et 10 Hz | logarithme, standardisation, INT8 |

Réseau : 4 entrées, 8 neurones (ReLU), 3 sorties (softmax), soit 67 paramètres.
Classes : `stationary` (immobile), `periodic` (glissement), `impact` (tapotements).

## Modèle et mémoire
| Élément | Valeur |
|---|---|
| Fichier INT8 | 2 176 octets (FP32 : 2 040 octets) |
| Flash utilisée par le programme | 183 872 octets (18 %) |
| SRAM statique | 61 792 octets (23 %) |
| Tensor arena | 788 octets utilisés sur 4 096 |
| SHA-256 du modèle | `97cd17a70af85b1e…` |

Sur ce petit réseau, le fichier INT8 est plus gros que le fichier FP32.

## Rejeu sur la carte
8 fenêtres témoins sur 8 conformes, 0 LSB d'écart, même modèle que sur l'ordinateur.
Journal : `doc/tp03/replay-20261227T220351Z.txt`

La fenêtre `s05_periodic_t01@1024` est classée `impact` par la carte comme par l'ordinateur : le rejeu vérifie la conformité des calculs, pas l'exactitude du modèle.

## Essais en direct (20 s par geste)
| Geste | Fenêtres correctes | Journal (`doc/tp03/`) |
|---|---|---|
| stationary | 17/17 | `live-stationary-20261227T221324Z.txt` |
| periodic | 17/17 | `live-periodic-20261227T223002Z.txt` |
| impact | 14/17 | `live-impact-20261227T222116Z.txt` |
| **Total** | **48/51** | |

Les 3 erreurs sur `impact` sont classées `periodic` avec un score supérieur à 0,9. Le seuil d'incertitude de 0,6 ne les a donc pas signalées.

| Temps | Valeur observée |
|---|---|
| Préparation des entrées | 0,61 à 0,66 ms |
| Inférence | 0,09 à 0,15 ms |
| Cadence du capteur | environ 119 Hz |
| Intervalle entre décisions | environ 1,07 s |

## Limites
- Essais faits sur une seule carte (V1), en une seule séance.
- Un seul essai de 20 s retenu par geste.
- La version Rev2 n'a pas été testée.
- Le manifeste indique « non testé sur carte » car il est produit avant le rejeu. La preuve de l'essai matériel est le journal de rejeu.
