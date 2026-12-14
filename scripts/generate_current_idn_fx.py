import json

fps = 60
total_frames = 4608  # 76.800000s @ 60 FPS

# 1. SFX Cues (verified quiet gaps outside [300, 900) + louder opening shutter snap)
sfx_cues = [
    {
        "id": "sfx-open-snap",
        "file": "Sfx,Bgm/camera_snap.mp3",
        "startFrame": 0,
        "durationFrames": 22,
        "trimBeforeFrames": 7,
        "fadeInFrames": 0,
        "fadeOutFrames": 6,
        "volume": 1.55,
        "desc": "Louder opening shutter snap synced with fast 4f white flash at frame 0",
    },
    {
        "id": "sfx-duduk-whoosh",
        "file": "Sfx,Bgm/whoosh.mp3",
        "startFrame": 1021,
        "durationFrames": 20,
        "trimBeforeFrames": 1,
        "fadeInFrames": 2,
        "fadeOutFrames": 7,
        "volume": 0.54,
        "desc": "Cut at f1021: Dia menyapa ramah, tapi malah duduk di sebelah gw",
    },
    {
        "id": "sfx-lirik-ting",
        "file": "Sfx,Bgm/quick_ting.mp3",
        "startFrame": 1447,
        "durationFrames": 22,
        "trimBeforeFrames": 1,
        "fadeInFrames": 1,
        "fadeOutFrames": 9,
        "volume": 0.34,
        "desc": "Cut at f1447: Pacar gw melirik",
    },
    {
        "id": "sfx-ngomong-whoosh",
        "file": "Sfx,Bgm/whoosh.mp3",
        "startFrame": 2019,
        "durationFrames": 20,
        "trimBeforeFrames": 1,
        "fadeInFrames": 2,
        "fadeOutFrames": 7,
        "volume": 0.54,
        "desc": "Cut at f2019: Tapi tadi aku ngomong sama dia",
    },
    {
        "id": "sfx-pipi-whoosh",
        "file": "Sfx,Bgm/whoosh.mp3",
        "startFrame": 2431,
        "durationFrames": 20,
        "trimBeforeFrames": 1,
        "fadeInFrames": 2,
        "fadeOutFrames": 7,
        "volume": 0.54,
        "desc": "Cut at f2431: Tiba-tiba si adik menunjuk pipi gw",
    },
    {
        "id": "sfx-cium-whoosh",
        "file": "Sfx,Bgm/dramatic_whoosh.mp3",
        "startFrame": 2716,
        "durationFrames": 24,
        "trimBeforeFrames": 1,
        "fadeInFrames": 1,
        "fadeOutFrames": 8,
        "volume": 0.42,
        "desc": "Cut at f2716: dia sudah mendekat dan mencium pipi gw",
    },
    {
        "id": "sfx-remah-ting",
        "file": "Sfx,Bgm/quick_ting.mp3",
        "startFrame": 2855,
        "durationFrames": 22,
        "trimBeforeFrames": 1,
        "fadeInFrames": 1,
        "fadeOutFrames": 9,
        "volume": 0.36,
        "desc": "Quiet gap before Loh, katanya ada remah?!",
    },
    {
        "id": "sfx-tatap-boom",
        "file": "Sfx,Bgm/vine_boom.mp3",
        "startFrame": 3197,
        "durationFrames": 24,
        "trimBeforeFrames": 1,
        "fadeInFrames": 1,
        "fadeOutFrames": 12,
        "volume": 0.26,
        "desc": "Quiet gap before Pacar gw menatap gw",
    },
    {
        "id": "sfx-dekat-whoosh",
        "file": "Sfx,Bgm/whoosh.mp3",
        "startFrame": 3952,
        "durationFrames": 20,
        "trimBeforeFrames": 1,
        "fadeInFrames": 2,
        "fadeOutFrames": 7,
        "volume": 0.52,
        "desc": "Cut at f3952: Gw belum menjawab, dia sudah mendekat sedikit",
    },
    {
        "id": "sfx-tunggu-ting",
        "file": "Sfx,Bgm/quick_ting.mp3",
        "startFrame": 4376,
        "durationFrames": 24,
        "trimBeforeFrames": 1,
        "fadeInFrames": 1,
        "fadeOutFrames": 10,
        "volume": 0.36,
        "desc": "Quiet gap before Si adik malah melambaikan tangan",
    },
]

# 2. Cut Transitions (5 existing cuts, all outside [300, 900))
cut_transitions = [
    {"cutFrame": 1021, "type": "directional_slide", "durationFrames": 8, "blurPx": 1.4, "shiftX": 14, "shiftY": 0,
     "desc": "Sits right next to him"},
    {"cutFrame": 2019, "type": "directional_slide", "durationFrames": 8, "blurPx": 1.4, "shiftX": -14, "shiftY": 0,
     "desc": "I was talking to him"},
    {"cutFrame": 2431, "type": "directional_slide", "durationFrames": 8, "blurPx": 1.4, "shiftX": 14, "shiftY": 0,
     "desc": "Points at his cheek"},
    {"cutFrame": 2716, "type": "zoom_blur", "durationFrames": 8, "blurPx": 1.4, "scalePulse": 1.04,
     "desc": "Sudden cheek kiss"},
    {"cutFrame": 3952, "type": "directional_slide", "durationFrames": 8, "blurPx": 1.4, "shiftX": -14, "shiftY": 0,
     "desc": "Leans in at the door"},
]

# 3. Subtle punch-ins
punches = [
    {"startFrame": 2716, "endFrame": 2870, "scale": 1.04},
    {"startFrame": 4390, "endFrame": 4590, "scale": 1.035},
]

# 4. Deterministic light shakes
shakes = [
    {"startFrame": 0, "durationFrames": 4, "intensity": 2.4},
    {"startFrame": 2852, "durationFrames": 5, "intensity": 2.2},
]

# 5. Color overlay: low red blush/shock tint during sudden cheek kiss
color_overlays = [
    {"type": "red_tint", "startFrame": 2716, "endFrame": 2920, "maxOpacity": 0.06},
]

manifest = {
    "totalFrames": total_frames,
    "fps": fps,
    "videoSource": "IDN.mp4",
    "sfxCues": sfx_cues,
    "punches": punches,
    "shakes": shakes,
    "cutTransitions": cut_transitions,
    "transitions": cut_transitions,
    "colorOverlays": color_overlays,
}

with open(r"F:\.AI\IDE\public\idn_fx_manifest.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

print(
    f"Generated public/idn_fx_manifest.json: {len(sfx_cues)} SFX cues, "
    f"{len(cut_transitions)} transitions, {len(punches)} punches, "
    f"{len(shakes)} shakes, {len(color_overlays)} color overlays."
)
