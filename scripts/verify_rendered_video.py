import os, sys, json, subprocess, re

def verify_video(video_path, expected_duration, expected_frames, expected_fps=60.0, width=1080, height=1920):
    print(f"=== Verifying {os.path.basename(video_path)} ===")
    if not os.path.exists(video_path):
        return {"status": "FAIL", "error": "File does not exist"}
    
    size_mb = os.path.getsize(video_path) / (1024 * 1024)
    print(f"File size: {size_mb:.2f} MB")
    if size_mb < 5.0:
        return {"status": "FAIL", "error": f"File size too small: {size_mb:.2f} MB"}

    # ffprobe stream checks
    cmd = [
        "ffprobe", "-v", "error",
        "-show_streams", "-show_format",
        "-of", "json", video_path
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        return {"status": "FAIL", "error": res.stderr}
    
    probe = json.loads(res.stdout)
    v_stream = next((s for s in probe['streams'] if s['codec_type'] == 'video'), None)
    a_stream = next((s for s in probe['streams'] if s['codec_type'] == 'audio'), None)

    if not v_stream:
        return {"status": "FAIL", "error": "No video stream found"}
    if not a_stream:
        return {"status": "FAIL", "error": "No audio stream found"}

    v_w = int(v_stream.get('width', 0))
    v_h = int(v_stream.get('height', 0))
    v_codec = v_stream.get('codec_name', '')
    a_codec = a_stream.get('codec_name', '')
    dur = float(probe['format'].get('duration', 0.0))

    # Calculate fps
    r_frame_rate = v_stream.get('r_frame_rate', '0/1')
    num, den = map(int, r_frame_rate.split('/'))
    fps = num / den if den != 0 else 0.0

    print(f"Video: {v_codec} {v_w}x{v_h} @ {fps:.2f} fps, duration: {dur:.3f}s")
    print(f"Audio: {a_codec} {a_stream.get('sample_rate')} Hz, {a_stream.get('channels')} channels")

    # Assertions
    if v_w != width or v_h != height:
        return {"status": "FAIL", "error": f"Resolution mismatch: expected {width}x{height}, got {v_w}x{v_h}"}
    if abs(fps - expected_fps) > 0.1:
        return {"status": "FAIL", "error": f"FPS mismatch: expected {expected_fps}, got {fps}"}
    if abs(dur - expected_duration) > 0.5:
        return {"status": "FAIL", "error": f"Duration mismatch: expected ~{expected_duration}s, got {dur:.3f}s"}

    # blackdetect check
    black_cmd = [
        "ffmpeg", "-i", video_path,
        "-vf", "blackdetect=d=0.5:pix_th=0.10",
        "-f", "null", "-"
    ]
    black_res = subprocess.run(black_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    black_matches = re.findall(r'black_start:([0-9\.]+)\s+black_end:([0-9\.]+)', black_res.stderr)
    print(f"Black frames detected: {len(black_matches)}")
    if len(black_matches) > 0:
        print(f"Warning: black frames: {black_matches}")

    # freezedetect check
    freeze_cmd = [
        "ffmpeg", "-i", video_path,
        "-vf", "freezedetect=n=-60dB:d=1.5",
        "-f", "null", "-"
    ]
    freeze_res = subprocess.run(freeze_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    freeze_matches = re.findall(r'freeze_start:([0-9\.]+)', freeze_res.stderr)
    print(f"Freeze periods >1.5s detected: {len(freeze_matches)}")

    return {
        "status": "PASS",
        "file": video_path,
        "size_mb": round(size_mb, 2),
        "resolution": f"{v_w}x{v_h}",
        "fps": round(fps, 2),
        "duration": round(dur, 3),
        "video_codec": v_codec,
        "audio_codec": a_codec,
        "audio_channels": a_stream.get('channels'),
        "audio_sample_rate": a_stream.get('sample_rate')
    }

if __name__ == "__main__":
    if len(sys.argv) > 1:
        path = sys.argv[1]
        exp_dur = float(sys.argv[2]) if len(sys.argv) > 2 else 45.98
        exp_frames = int(sys.argv[3]) if len(sys.argv) > 3 else 2759
        res = verify_video(path, exp_dur, exp_frames)
        print(json.dumps(res, indent=2))

