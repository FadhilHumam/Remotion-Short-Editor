import json
import re

fps = 60
total_frames = 4608  # 76.800000s @ 60 FPS

with open(r"F:\.AI\IDE\public\dialogueIDN.txt", "r", encoding="utf-8") as f:
    dialogue_text = f.read().strip()

with open(r"F:\.AI\IDE\scratch\IDN_new_whisper.json", "r", encoding="utf-8") as f:
    segments = json.load(f)

first_voice_sec = 0.08  # f0..4 silent in source wav; speech ramps ~80-140ms

aligned_whisper = []
for s in segments:
    for w in s.get("words", []):
        txt = w["word"].strip()
        if not txt:
            continue
        if txt.startswith("-") and aligned_whisper:
            aligned_whisper[-1]["end"] = max(aligned_whisper[-1]["end"], float(w["end"]))
            aligned_whisper[-1]["word"] += txt
            continue
        if txt.lower() == "dilewati.":
            ws, we = float(w["start"]), float(w["end"])
            mid = ws + (we - ws) * 0.4
            aligned_whisper.append({"word": "dia", "start": ws, "end": mid})
            aligned_whisper.append({"word": "lewati.", "start": mid, "end": we})
            continue
        if txt.lower() == "kesini":
            ws, we = float(w["start"]), float(w["end"])
            mid = ws + (we - ws) * 0.4
            aligned_whisper.append({"word": "ke", "start": ws, "end": mid})
            aligned_whisper.append({"word": "sini", "start": mid, "end": we})
            continue
        aligned_whisper.append({
            "word": txt,
            "start": float(w["start"]),
            "end": float(w["end"]),
        })

dialogue_tokens = re.findall(r"\S+", dialogue_text)
assert len(aligned_whisper) == len(dialogue_tokens), (
    f"Token count mismatch: whisper={len(aligned_whisper)} vs dialogueIDN={len(dialogue_tokens)}"
)

all_words = []
for idx, (dt, w) in enumerate(zip(dialogue_tokens, aligned_whisper)):
    s_sec = max(first_voice_sec, w["start"]) if idx == 0 else w["start"]
    e_sec = w["end"]
    sf = int(round(s_sec * fps))
    ef = int(round(e_sec * fps))
    if idx > 0 and sf <= all_words[-1]["startFrame"]:
        sf = all_words[-1]["startFrame"] + 1
    if ef <= sf:
        ef = sf + 2
    if ef >= total_frames:
        ef = total_frames - 2
    all_words.append({
        "text": dt,
        "startFrame": sf,
        "endFrame": ef,
        "startSec": s_sec,
        "endSec": e_sec,
    })

red_keywords = {
    "menggoda", "mencium", "menjauh", "remah", "menggandeng",
}
punch_yellow_keywords = {
    "adik", "pacar", "game", "sebelah", "tombol", "melirik", "camilan",
    "pipi", "tawa", "hilang", "pulang", "kerah", "besok", "jawabannya",
}

raw_groups = []
cur = []
for i, w in enumerate(all_words):
    cur.append(w)
    stripped_text = w["text"].rstrip("”\"'")
    is_terminal = bool(re.search(r"[\.\!\?]$", stripped_text))
    is_clause = bool(re.search(r"[,:;…]$", stripped_text))
    gap_next = (all_words[i + 1]["startSec"] - w["endSec"]) if i + 1 < len(all_words) else 999.0
    has_pause = gap_next >= 0.22
    is_last = (i == len(all_words) - 1)

    next_stripped = all_words[i + 1]["text"].rstrip("”\"'") if i + 1 < len(all_words) else ""
    next_is_terminal_orphan = (
        i + 1 < len(all_words)
        and bool(re.search(r"[\.\!\?]$", next_stripped))
        and len(cur) >= 2
    )
    cur_chars = sum(len(x["text"]) for x in cur) + max(0, len(cur) - 1)
    next_chars = len(all_words[i + 1]["text"]) + 1 if i + 1 < len(all_words) else 0

    should_break = (
        is_last
        or is_terminal
        or (len(cur) >= 2 and (is_clause or has_pause))
        or (len(cur) >= 3 and next_is_terminal_orphan and cur_chars + next_chars > 24)
        or (len(cur) >= 2 and cur_chars + next_chars > 26)
        or len(cur) >= 4
    )
    if should_break:
        raw_groups.append(cur)
        cur = []

standalone_words = set()
for gi in range(1, len(raw_groups)):
    if len(raw_groups[gi]) == 1 and raw_groups[gi][0]["text"].lower() not in standalone_words and not raw_groups[gi][0]["text"].startswith("“"):
        prev_chars = sum(len(x["text"]) for x in raw_groups[gi - 1]) + len(raw_groups[gi - 1])
        cur_txt = raw_groups[gi][0]["text"]
        if len(raw_groups[gi - 1]) <= 2 and prev_chars + len(cur_txt) <= 24:
            raw_groups[gi - 1].append(raw_groups[gi].pop())
        elif len(raw_groups[gi - 1]) >= 3 and raw_groups[gi - 1][-1]["text"].lower() not in standalone_words:
            moved = raw_groups[gi - 1].pop()
            raw_groups[gi].insert(0, moved)
raw_groups = [g for g in raw_groups if g]

chunks = []
for idx, grp in enumerate(raw_groups):
    is_last_grp = (idx == len(raw_groups) - 1)
    c_start = grp[0]["startFrame"]
    c_end = grp[-1]["endFrame"]

    if not is_last_grp:
        next_start = raw_groups[idx + 1][0]["startFrame"]
        gap_f = next_start - c_end
        if gap_f <= 14:
            c_end = next_start - 1
        else:
            c_end = min(c_end + 4, next_start - 2)
    else:
        c_end = min(c_end + 8, total_frames - 4)

    words_out = []
    for j, cw in enumerate(grp):
        clean = re.sub(r"[^\w\-]", "", cw["text"].lower())
        if clean in red_keywords:
            wtype = "punch_red"
        elif clean in punch_yellow_keywords:
            wtype = "punch_yellow"
        else:
            wtype = "normal"

        w_start = cw["startFrame"]
        if j + 1 < len(grp):
            w_end = grp[j + 1]["startFrame"] - 1
        else:
            w_end = c_end
        if w_end < w_start:
            w_end = w_start

        words_out.append({
            "text": cw["text"],
            "startFrame": w_start,
            "endFrame": w_end,
            "type": wtype,
        })

    chunks.append({
        "id": f"chunk-{idx + 1:03d}",
        "startFrame": c_start,
        "endFrame": c_end,
        "text": " ".join(x["text"] for x in grp),
        "words": words_out,
    })

out_manifest = {
    "totalChunks": len(chunks),
    "fps": fps,
    "totalFrames": total_frames,
    "chunks": chunks,
}

with open(r"F:\.AI\IDE\public\idn_subtitles_manifest.json", "w", encoding="utf-8") as f:
    json.dump(out_manifest, f, indent=2, ensure_ascii=False)

print(f"Generated {len(chunks)} chunks (max_chars={max(len(c['text']) for c in chunks)}):")
for c in chunks:
    reds = [w["text"] for w in c["words"] if w["type"] == "punch_red"]
    rtag = f" [RED: {','.join(reds)}]" if reds else ""
    print(f"  [{c['startFrame']:4d}-{c['endFrame']:4d}] ({len(c['words'])}w, {len(c['text']):2d}c) {c['text']}{rtag}")
