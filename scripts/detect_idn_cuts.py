import subprocess, re, json

cmd = [
    'ffmpeg', '-i', r'F:\.AI\IDE\public\IDN.mp4',
    '-filter_complex', 'select=\'gt(scene,0.3)\',metadata=print:file=-',
    '-f', 'null', '-'
]
res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
cuts = [round(float(t), 3) for t in re.findall(r'pts_time:([0-9\.]+)', res.stdout)]
print(f"Detected {len(cuts)} cuts:")
for c in cuts:
    f = int(round(c * 60))
    print(f"  {c:6.3f}s (Frame {f})")

with open(r'F:\.AI\IDE\scratch\IDN_cuts.json', 'w') as fp:
    json.dump([{'time': c, 'frame': int(round(c * 60))} for c in cuts], fp, indent=2)

