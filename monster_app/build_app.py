"""Erzeugt 'Kampftracker.app' (macOS) mit py2app.

Auf dem Mac einmalig:
    pip3 install py2app
    python3 build_app.py
Danach liegt Kampftracker.app im Ordner 'dist/' und kann per Doppelklick
gestartet, ins Dock gezogen oder auf den Schreibtisch verschoben werden.
"""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from setuptools import setup

APP = ["app.py"]
DATA_FILES = [("", ["monsters.json", "treasure.json"])]
OPTIONS = {
    "py2app": {
        "iconfile": None,
        "plist": {
            "CFBundleName": "Kampftracker",
            "CFBundleDisplayName": "Kampftracker",
            "CFBundleIdentifier": "com.kampftracker.srd",
        },
    }
}

setup(name="Kampftracker", app=APP, data_files=DATA_FILES, options=OPTIONS,
      setup_requires=["py2app"])
