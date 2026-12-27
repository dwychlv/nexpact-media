# Stāsts: "Jānis zina" (ugunsdrošība) - Ervīna apstiprinātais paraugs, 2026-12-27
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dzinejs import render

SHOTS = [
    ("A", "A", "Kad ugunsdrošības pārbaude?", 2.4, "neutral", {"turn": (0.9, 0.35, 0.35)}),
    ("B", "B", "Jānis zina.", 1.4, "neutral"),
    ("A", "A", "Kur ir Jānis?", 1.3, "neutral"),
    ("B", "B", "Atvaļinājumā.", 1.4, "neutral"),
    ("chair", None, "", 1.0, ""),
    ("A", "A", "Zvani viņam.", 1.4, "angry"),
    ("phone", None, "Abonents nav sasniedzams.", 2.2, ""),
    ("postcard", None, "", 1.6, ""),
    ("A", "A", "Labi. Atver viņa Excel.", 1.9, "angry"),
    ("excel", None, "", 1.3, ""),
    ("Btype", "B", "Prasa paroli.", 1.6, "worried"),
    ("A", "A", "Kāda parole?", 1.3, "angry"),
    ("B", "B", "…Jānis zina.", 1.6, "worried", {"turn": (-0.35, -0.85, 0.6)}),
    ("stare", None, "", 1.2, "angry"),
    ("door", None, "Tuk, tuk.", 1.4, ""),
    ("C", "C", "Labdien! Ugunsdrošības pārbaude!", 2.4, "neutral"),
    ("wide", None, "", 1.3, "shock"),
    ("B", "B", "Jānis zināja.", 1.8, "smug", {"look_cam": True}),
    ("end", None, "", 3.6, ""),
]

if __name__ == "__main__":
    vf = {}
    vdir = os.environ.get("BALSIS")   # mape ar ElevenLabs failiem vo_<kadra nr>.mp3
    if vdir:
        for k in range(len(SHOTS)):
            for ext in ("mp3", "wav"):
                p = os.path.join(vdir, f"vo_{k}.{ext}")
                if os.path.exists(p): vf[k] = p
    render(SHOTS, pov=["POV: termiņus", "zina tikai Jānis"], out=sys.argv[1], voice_files=vf, voices=(not vf))
