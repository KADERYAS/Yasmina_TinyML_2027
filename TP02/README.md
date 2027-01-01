# TP02 - Entraînement et évaluation du modèle

## Résultats
- Entraînement : s01 à s04 ; test : s05 , avec mes mes propres captures réalisé au TP1.
- Test, réseau dense 4(ENTRÉS)-8-3(SORTIES) : accuracy 0,863, macro-F1 0,857.
- Test, régression logistique : accuracy 0,824, macro-F1 0,810.
- Test, classe majoritaire : accuracy 0,333, macro-F1 0,167.
- Validation croisée (macro-F1 moyen) : majoritaire 0,167 ; logistique 0,985 ; réseau 0,995.
- Matrice de confusion du réseau (lignes = vrai, colonnes = prédit, ordre stationary, periodic, impact) :
  - stationary : 17, 0, 0
  - periodic : 0, 10, 7
  - impact : 0, 0, 17
- Réseau, par classe sur s05 : stationary précision 1,00 / rappel 1,00 ; periodic 1,00 / 0,59 ; impact 0,71 / 1,00.

## Question 1
Les fenêtres font 256 échantillons avec un pas de 128 : deux fenêtres voisines partagent 50 % de leurs mesures. Avec une répartition aléatoire, la plupart des fenêtres de test auraient une voisine dans l'entraînement contenant la moitié des mêmes mesures. 

## Question 2
Dans mon cas le réseau fait mieux que la logistique : 0,863 contre 0,824 d'accuracy sur s05, et 0,995 contre 0,985 en validation croisée. L'écart reste faible , donc sa ne prouve pas une supériorité.
Arguments pour le réseau au TP03 : il permet d'étudier la conversion FP32 vers INT8 (calibration_train.npy), le prétraitement embarqué et le rejeu avec TensorFlow Lite Micro ; il modélise des frontières non linéaires ; il est meilleur ici.
Pour choisir un modèle à déployer, je compare : les erreurs par classe (dans mon cas periodic pris pour impact), la stabilité sur plusieurs sessions indépendantes, le coût mémoire sur la cible (67 paramètres contre 15, Flash, RAM, latence) et la précision après quantification INT8. 

## Question 3
Les 51 fenêtres décrivent les performances sur s05, dans les conditions de cette collecte : la meme personne, meme table, et carte. Elles ne permettent pas de conclure pour une autre personne (amplitude et/ou rythme différents), une autre table (impacts et bruit de fond différents) ou une Rev2 (capteur, cadence ou bruit pouvant différer). 

## Question 4
Dans preprocessing.json, la moyenne de crest_factor est 4,1744 et l'écart-type 1,5375. Pour la première ligne de test_predictions.csv (s05_stationary_t02, start 0), crest_factor = 2,87576 :
- avec la bonne moyenne : (2,87576 - 4,1744) / 1,5375 = -0,845 ;
- avec une moyenne supposée nulle : 2,87576 / 1,5375 = +1,870.
L'erreur décale cette entrée de 2,715 écarts-types, pour toutes les lignes. Une fenêtre légèrement sous la moyenne paraît nettement au-dessus, comme un impact (crest_factor médian 5,9 contre 3,1 pour stationary). Le réseau a appris sur des entrées centrées : ce décalage systématique change les activations des neurones cachés et peut modifier la classe prédite pour un signal identique.

## Analyse des erreurs
Les 7 erreurs du réseau sont des fenêtres periodic de s05 prédites impact. Leur crest_factor (9,6 à 15,5) dépasse la médiane d'impact (5,9) et celle de periodic (3,2). Dans s05, la médiane du crest_factor de periodic est 6,26, contre 2,65 à 4,72 pour s01 à s04. Les autres entrées (rms_g de 0,06 à 0,16, band_power_g2) restent typiques de periodic : le réseau a été trompé surtout par le crest_factor, hors de la plage vue à l'entraînement. La cause exacte (à-coups pendant le geste, par exemple) n'a pas été vérifiée sur le signal brut. La validation croisée (0,995) ne laissait pas prévoir cette dérive : seule une session de test indépendante la révèle. Le modèle n'a pas été modifié à cause de ce score.
