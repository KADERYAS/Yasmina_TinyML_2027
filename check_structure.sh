#!/usr/bin/env bash
cd "$(git rev-parse --show-toplevel)" || exit 1
P=TinyML_project
A=$P/PARTIE_1_ClassificationVibrations
B=$P/PARTIE_2_ClassificationAudio

echo "--- Dossiers ---"
for d in TP01 TP02 TP03 \
  $A/1-DataGeneration_Arduino $A/2-Training/dataset $A/2-Training/notebooks \
  $A/2-Training/models $A/3-Inference_Arduino $A/doc \
  $B/1-EdgeImpulse $B/2-ArduinoMicrophone $B/3-NodeRED $B/3-NodeRED/dashboard $B/doc; do
  [ -d "$d" ] && echo "OK      $d/" || echo "MANQUE  $d/"
done

echo "--- Fichiers ---"
for f in README.md $P/README.md $A/README.md $B/README.md \
  $A/1-DataGeneration_Arduino/data_generation.ino \
  $A/2-Training/notebooks/training_vibrations.ipynb \
  $A/3-Inference_Arduino/inference_vibrations.ino \
  $A/doc/documentation.md \
  $B/1-EdgeImpulse/link_to_edge_impulse.md $B/1-EdgeImpulse/instructions.md \
  $B/2-ArduinoMicrophone/audio_classification.ino \
  $B/3-NodeRED/flows.json $B/doc/documentation.md; do
  [ -f "$f" ] && echo "OK      $f" || echo "MANQUE  $f"
done

echo "--- Modèle .tflite ---"
ls $A/2-Training/models/*.tflite 2>/dev/null || echo "MANQUE  aucun .tflite dans models/"
