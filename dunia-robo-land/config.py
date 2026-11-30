"""Pengaturan episode. Pilih episode dengan variabel lingkungan EP (default: ep01)."""
import os, importlib.util

ROOT = os.path.dirname(os.path.abspath(__file__))
EP = os.environ.get("EP", "ep01")
EPDIR = os.path.join(ROOT, "episodes", EP)
WORK = os.path.join(ROOT, "work", EP)
OUT = os.path.join(ROOT, "output", EP)
os.makedirs(WORK, exist_ok=True)

_spec = importlib.util.spec_from_file_location("episode_script", os.path.join(EPDIR, "script.py"))
script = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(script)
SCENES, VOICES = script.SCENES, script.VOICES
