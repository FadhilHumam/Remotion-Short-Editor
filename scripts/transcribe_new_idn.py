import os, subprocess, json, wave, numpy as np
from faster_whisper import WhisperModel

os.makedirs(r'F:\.AI\IDE\scratch', exist_ok=True)
idn_wav = r'F:\.AI\IDE\scratch\IDN_new.wav'

print("Extracting audio to WAV...")
subprocess.run(['ffmpeg', '-y', '-i', r'F:\.AI\IDE\public\IDN.mp4', '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', idn_wav], check=True)

def read_wav_buffer(p):
    with wave.open(p, 'rb') as w:
        frames = w.readframes(w.getnframes())
        return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0

print("Loading Whisper model...")
model = WhisperModel('medium', device='cpu', compute_type='int8')

print("Transcribing IDN audio...")
audio = read_wav_buffer(idn_wav)
segs, info = model.transcribe(audio, language='id', word_timestamps=True)

result = []
for s in segs:
    result.append({
        'start': s.start,
        'end': s.end,
        'text': s.text,
        'words': [{'word': w.word, 'start': w.start, 'end': w.end, 'prob': w.probability} for w in s.words]
    })

out_json = r'F:\.AI\IDE\scratch\IDN_new_whisper.json'
with open(out_json, 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=2, ensure_ascii=False)

print(f"Saved {len(result)} segments to {out_json}")
for s in result:
    print(f"[{s['start']:5.2f} - {s['end']:5.2f}] {s['text']}")

