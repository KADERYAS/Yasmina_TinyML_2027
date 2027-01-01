# TP01 : réponses aux questions

## 1. Pourquoi faire glisser la carte dans le sens du câble ?

Les quatre caractéristiques sont calculées uniquement sur l'axe x (`ax_g`), orienté
dans la longueur de la carte, donc dans le sens du câble. En glissant dans ce sens, le
mouvement est bien mesuré par cet axe. En glissant en travers, c'est surtout l'axe y
qui bougerait, et le geste serait mal vu.

## 2. Quelles caractéristiques distinguent le mieux les gestes ?

Médianes de mes mesures (85 fenêtres par geste) :

| Geste | rms_g | crest_factor | dominant_hz | band_power_g2 |
|---|---|---|---|---|
| stationary | 0,00060 | 3,06 | 8,81 | 8,3e-08 |
| periodic | 0,080 | 3,21 | 0,93 | 2,5e-03 |
| impact | 0,0115 | 5,91 | 9,27 | 8,4e-06 |

**Glissement contre les autres gestes** : la RMS et la puissance de bande sont les plus
utiles. La puissance de bande médiane est environ 300 fois plus grande que pour les
tapotements, et dans mes mesures les valeurs ne se recouvrent pas. La fréquence
dominante (environ 0,93 Hz, un aller-retour par seconde) aide aussi, mais quelques
fenêtres s'en écartent.

**Tapotements contre immobilité** : la RMS est la plus nette (médiane environ 19 fois
plus grande, sans recouvrement). Le facteur de crête aide aussi (5,91 contre 3,06),
car les chocs créent des pics brefs. La fréquence dominante ne les distingue pas
(9,27 contre 8,81 Hz).

## 3. Quels défauts le contrôle qualité repère-t-il dans un CSV ?

Une courbe peut cacher des défauts que le contrôle voit ligne par ligne :

- une mesure manquante ou dupliquée (rupture dans le numéro `seq`) ;
- un horodatage qui n'augmente pas ;
- un intervalle anormalement long entre deux mesures (lacune) ;
- une valeur non numérique ;
- une saturation à la limite de ±4 g.
