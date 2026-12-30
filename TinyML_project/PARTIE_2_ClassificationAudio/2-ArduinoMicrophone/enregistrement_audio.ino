#include <PDM.h>

const int NB = 24000;              // 1,5 s à 16 kHz
int16_t audio[NB];
volatile int nbLus = NB;
int16_t tampon[512];

void recevoir() {
  int octets = PDM.available();
  if (octets > (int)sizeof(tampon)) octets = sizeof(tampon);
  PDM.read(tampon, octets);
  for (int i = 0; i < octets / 2 && nbLus < NB; i++) audio[nbLus++] = tampon[i];
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
  PDM.onReceive(recevoir);
  if (!PDM.begin(1, 16000)) {
    while (true) {
      digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
      delay(100);
    }
  }
}

void loop() {
  if (Serial.read() != 'r') return;
  digitalWrite(LED_BUILTIN, HIGH); // parlez
  nbLus = 0;
  while (nbLus < NB) delay(1);
  digitalWrite(LED_BUILTIN, LOW);
  Serial.println("AUDIO 16000 24000");
  const uint8_t *p = (const uint8_t *)audio;
  for (int i = 0; i < NB * 2; i += 256) Serial.write(p + i, min(256, NB * 2 - i));
}
