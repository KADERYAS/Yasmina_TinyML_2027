// Reconnaissance de mots-clés sur Arduino Nano 33 BLE Sense (Edge Impulse).
// Micro PDM -> fenêtre glissante de 1,5 s -> MFCC + réseau int8 -> JSON sur le port série.
// Exemple de sortie : {"label":"relais","score":0.91}
#include <PDM.h>
#include <kaderyas-project-1_inferencing.h>

const int NB = EI_CLASSIFIER_RAW_SAMPLE_COUNT;  // 24000 échantillons = 1,5 s à 16 kHz
const float SEUIL = 0.70f;                      // score minimal pour signaler un mot
const unsigned long PERIODE_MS = 500;           // une inférence toutes les 500 ms
const unsigned long SILENCE_MS = 1500;          // évite de compter deux fois le même mot

static int16_t anneau[NB];    // rempli en continu par le micro
static int16_t fenetre[NB];   // copie figée analysée par le modèle
static volatile int position = 0;
static volatile unsigned long total = 0;
static int16_t tampon[512];

// Appelée par la bibliothèque PDM dès que des échantillons sont disponibles
void recevoir() {
  int octets = PDM.available();
  if (octets > (int)sizeof(tampon)) octets = sizeof(tampon);
  PDM.read(tampon, octets);
  for (int i = 0; i < octets / 2; i++) {
    anneau[position] = tampon[i];
    position = (position + 1) % NB;
    total++;
  }
}

// Fournit les échantillons à Edge Impulse, mêmes valeurs qu'à l'entraînement
int lireSignal(size_t debut, size_t longueur, float *sortie) {
  return numpy::int16_to_float(&fenetre[debut], sortie, longueur);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
  PDM.onReceive(recevoir);
  // Gain par défaut, comme pendant l'enregistrement du dataset
  if (!PDM.begin(1, EI_CLASSIFIER_FREQUENCY)) {
    while (true) {  // clignotement rapide : erreur micro
      digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
      delay(100);
    }
  }
}

void loop() {
  static unsigned long derniereInference = 0, derniereDetection = 0;
  static const char *dernierMot = "";

  if (total < (unsigned long)NB || millis() - derniereInference < PERIODE_MS) return;
  derniereInference = millis();

  // Copie de l'anneau dans l'ordre chronologique
  noInterrupts();
  int p = position;
  memcpy(fenetre, anneau + p, (NB - p) * sizeof(int16_t));
  memcpy(fenetre + (NB - p), anneau, p * sizeof(int16_t));
  interrupts();

  signal_t signal;
  signal.total_length = NB;
  signal.get_data = &lireSignal;
  ei_impulse_result_t resultat = {0};
  EI_IMPULSE_ERROR erreur = run_classifier(&signal, &resultat, false);
  if (erreur != EI_IMPULSE_OK) {
    Serial.print("{\"erreur\":"); Serial.print((int)erreur); Serial.println("}");
    return;
  }

  int meilleur = 0;
  for (int i = 1; i < EI_CLASSIFIER_LABEL_COUNT; i++)
    if (resultat.classification[i].value > resultat.classification[meilleur].value) meilleur = i;

  const char *mot = resultat.classification[meilleur].label;
  float score = resultat.classification[meilleur].value;

  if (millis() - derniereDetection > 200) digitalWrite(LED_BUILTIN, LOW);

  // noise et unknown ne sont pas des détections
  if (strcmp(mot, "noise") == 0 || strcmp(mot, "unknown") == 0 || score < SEUIL) return;
  if (strcmp(mot, dernierMot) == 0 && millis() - derniereDetection < SILENCE_MS) return;
  dernierMot = mot;
  derniereDetection = millis();
  digitalWrite(LED_BUILTIN, HIGH);

  Serial.print("{\"label\":\""); Serial.print(mot);
  Serial.print("\",\"score\":"); Serial.print(score, 2);
  Serial.println("}");
}
