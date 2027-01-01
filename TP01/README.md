# TP01 : acquisition des données
TP01 : réponses aux questions
1. Pourquoi faire glisser la carte dans le sens du câble ?
L'axe x est orienté dans dans la longueur de la carte(dans le sens du câble) et les quatre caractéristiques sont calculées uniquement sur l'axe x (ax_g).

3. Quelles caractéristiques distinguent le mieux les gestes ?
Médianes de mes mesures  :

              Geste	rms_g	 crest_factor	  dominant_hz	   band_power_g2
stationary	  	rms_g: 0,00060	      crest_factor: 3,06	        dominant_hz: 8,81	          band_power_g2:8,3e-08
periodic	    	rms_g: 0,080	        crest_factor: 3,21          dominant_hz: 0,93            band_power_g2:2,5e-03
impact	     	rms_g: 0,0115	        crest_factor: 5,91	        dominant_hz: 9,27	          band_power_g2: 8,4e-06
Glissement contre les autres gestes : la RMS et la puissance de bande sont les plus utiles. La puissance de bande médiane est environ 300 fois plus grande que pour les tapotements, et dans mes mesures les valeurs ne se recouvrent pas. La fréquence dominante (environ 0,93 Hz, un aller-retour par seconde) aide aussi, mais quelques fenêtres s'en écartent.

Tapotements contre immobilité : la RMS est la plus nette et le facteur de crête aide aussi (5,91 contre 3,06).Eneffet, les chocs créent des pics brefs. La fréquence dominante ne les distingue pas (9,27 contre 8,81 Hz).

3. Quels défauts le contrôle qualité repère-t-il dans un CSV ?
Une courbe peut cacher des défauts que le contrôle voit ligne par ligne :

une mesure manquante ou dupliquée (rupture dans le numéro seq) ;
un horodatage qui n'augmente pas ;
un intervalle anormalement long entre deux mesures (lacune) ;
une valeur non numérique ;
une saturation à la limite de ±4 g.


