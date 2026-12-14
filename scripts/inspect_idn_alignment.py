import json
import re
import wave
import difflib
import numpy as np

d = open(r"F:\.AI\IDE\public\dialogueIDN.txt", "r", encoding="utf-8").read().strip()
dtoks = re.findall(r"\S+", d)
segs = json.load(open(r"F:\.AI\IDE\scratch\IDN_new_whisper.json", "r", encoding="utf-8"))
wtoks = [w for s in segs for w in s.get("words", []) if w["word"].strip()]

print(f"dialogue tokens={len(dtoks)} whisper words={len(wtoks)}")
for s in segs:
    print(f"[{s['start']:6.2f}-{s['end']:6.2f}] {s['text'].strip()}")

d_clean = [re.sub(r"[^\w]", "", t.lower()) for t in dtoks]
w_clean = [re.sub(r"[^\w]", "", w["word"].strip().lower()) for w in wtoks]
sm = difflib.SequenceMatcher(None, d_clean, w_clean)
print("\n=== DIFFS (dialogue vs whisper) ===")
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag != "equal":
        w_slice = [
            (wtoks[k]["word"].strip(), round(wtoks[k]["start"], 2), round(wtoks[k]["end"], 2))
            for k in range(j1, j2)
        ]
        print(f"  {tag:8s} dial[{i1}:{i2}]={dtoks[i1:i2]}  whisp[{j1}:{j2}]={w_slice}")

with wave.open(r"F:\.AI\IDE\scratch\IDN_new.wav", "rb") as wf:
    sr = wf.getframerate()
    arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

print("\n=== OPENING RMS (20ms bins) ===")
for ms in range(0, 300, 20):
    sl = arr[int(ms * sr / 1000):int((ms + 20) * sr / 1000)]
    print(f"  {ms:3d}-{ms+20:3d}ms rms={np.sqrt(np.mean(sl**2)):.4f}")

print("\n=== QUIET GAPS BETWEEN WHISPER WORDS (>0.20s) ===")
fps = 60
cuts = json.load(open(r"F:\.AI\IDE\scratch\IDN_cuts.json", "r"))
for i in range(len(wtoks) - 1):
    g = float(wtoks[i + 1]["start"]) - float(wtoks[i]["end"])
    if g >= 0.20:
        s_f = int(round(wtoks[i]["end"] * fps))
        e_f = int(round(wtoks[i + 1]["start"] * fps))
        sl = arr[int(wtoks[i]["end"] * sr):int(wtoks[i + 1]["start"] * sr)]
        rms = float(np.sqrt(np.mean(sl ** 2))) if len(sl) else 0.0
        pk = float(np.max(np.abs(sl))) if len(sl) else 0.0
        near_cuts = [c["frame"] for c in cuts if s_f - 12 <= c["frame"] <= e_f + 12]
        print(
            f"  gap {g:.2f}s  f{s_f}..{e_f}  rms={rms:.4f} pk={pk:.3f} cuts={near_cuts}  "
            f"'{wtoks[i]['word'].strip()}' -> '{wtoks[i+1]['word'].strip()}'"
        )
