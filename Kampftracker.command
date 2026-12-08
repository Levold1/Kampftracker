#!/bin/bash
# Doppelklick startet die Kampftracker-App.
# Voraussetzung: python3 mit Tkinter (python.org oder 'brew install python-tk').
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR/monster_app" || exit 1
python3 app.py
