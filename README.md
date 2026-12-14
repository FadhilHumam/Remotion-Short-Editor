<p align="center">
  <img src="./assets/banner.svg" alt="Remotion Short Editor Banner" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Remotion-4.x-38bdf8?style=for-the-badge&logo=react&logoColor=white" alt="Remotion" />
  <img src="https://img.shields.io/badge/Output-1080x1920%20%40%2060FPS-facc15?style=for-the-badge" alt="1080x1920 60FPS" />
  <img src="https://img.shields.io/badge/Alignment-Whisper%20Word--Level-fb7185?style=for-the-badge" alt="Whisper" />
  <img src="https://img.shields.io/badge/Format-Agent%20Skill-a78bfa?style=for-the-badge" alt="Agent Skill" />
</p>

# Remotion Short Editor

**Remotion Short Editor** is an AI Agent Skill and production prompt workflow for automatically editing vertical short-form videos (`1080×1920 @ 60 FPS`, MP4 H.264 + AAC) using **Remotion**, **Whisper**, and **FFmpeg**.

Instead of manually keyframing captions, sound effects, and transitions for every short, this skill guides an AI coding agent end-to-end—from inspecting raw footage and aligning spoken voiceover to rendering, visually checking contact sheets, and exporting a verified final MP4 without altering your original cuts, pacing, audio, or manual overlays.

---

## Live Output Previews

Real clips rendered directly with this skill (converted from `1080×1920 @ 60 FPS` final outputs):

<table>
  <tr>
    <td align="center" width="50%">
      <img src="./assets/demo-opening.gif" alt="Opening Flash and Kinetic Subtitles Demo" width="300" />
      <br />
      <strong>Frame-0 White Flash + Kinetic Subtitles</strong>
      <br />
      <sub>Instant white camera flash synced with shutter SFX, word-by-word yellow/red emphasis, and safe clearance above manual subscriber overlays.</sub>
    </td>
    <td align="center" width="50%">
      <img src="./assets/demo-climax.gif" alt="Plot Twist Zoom Blur and Transitions Demo" width="300" />
      <br />
      <strong>Plot-Twist Zoom Blur + Cut Transitions</strong>
      <br />
      <sub>Non-destructive <code>zoom_blur</code> and <code>directional_slide</code> transitions on existing cuts, subtle punch-ins, and mood-aware color overlays.</sub>
    </td>
  </tr>
</table>

---

## How It Works

<p align="center">
  <img src="./assets/workflow.svg" alt="5-Stage Automated Editing Pipeline" width="100%" />
</p>

1. **Verify Source & Script** — Probes `IDN.mp4` (`resolution`, `fps`, `nb_frames`, `duration`) and reads `dialogueIDN.txt` fresh every run without assuming previous project state.
2. **Scene Cut Detection & Whisper Alignment** — Detects native scene cuts (`ffmpeg` scene filter), runs word-level `faster_whisper` transcription, and extracts visual contact sheets (`storyboard_all.jpg` + `open_sub_check.jpg`).
3. **Truth-First Alignment & Creative Direction** — Diffs transcript vs. actual voiceover (spoken audio is always the source of truth), checks manual `SUBSCRIBER` overlay safe zones, locates quiet audio gaps for SFX, and maps story mood (`desaturate` for sad/doubtful beats, `red_tint` for blush/shock/tension).
4. **Build Manifests & Render Test Clips** — Updates Remotion composition duration, generates deterministic subtitle + FX manifests, and renders 3 focused test clips (opening/overlay, mid/mood, climax/ending) with visual contact-sheet checks.
5. **Full Render & Automated QA** — Exports the full 60 FPS MP4 to `out/IDN_edited_subtitle_sfx_YYYYMMDD_HHMMSS.mp4`, runs automated black-frame & freeze detection (`verify_rendered_video.py`), and inspects the final beat grid.

---

## What This Skill Does

- **Word-Level Kinetic Subtitles**: Bold rounded typography (`64–72 px`), black outline + soft shadow, no background box, active yellow highlight, selective red dramatic keywords, max 2 lines (2–5 words), and stable per-chunk wrapping positioned safely above manual overlays.
- **Crisp Frame-0 Opening Flash & Shutter Snap**: Fast 4-frame white flash starting right on frame `0` (`opacity` decay), tightly synced with a boosted `camera_snap.mp3` transient.
- **Non-Destructive Cut Transitions**: Short 8-frame `directional_slide` and `zoom_blur` transforms applied directly on existing cuts—preserving exact footage timing, audio sync, and zero black frames.
- **Quiet-Gap Synced SFX**: Picks local SFX (`whoosh`, `dramatic_whoosh`, `quick_ting`, `vine_boom`, `pop`, `camera_snap`) placed on verified quiet audio gaps with short fade-in/fade-out envelopes so voiceover stays crystal clear.
- **Story-Aware Visual FX**: Deterministic frame-based subtle punch-ins (`1.03–1.04x`), light camera shakes (`4–5` frames), gentle `desaturate` for emotional/sad scenes, and low-opacity `red_tint` for dramatic or blush moments.
- **Strict Non-Destructive Guardrails**: Never overwrites source footage or older outputs, never touches `Old/` folders, never duplicates voiceover/BGM, and preserves embedded manual overlays untouched.

---

## Install as an Agent Skill

Clone this repository into your workspace `.agents/skills/` or global Antigravity skills folder:

```bash
# Workspace-level installation
git clone https://github.com/FadhilHumam/Remotion-Short-Editor.git .agents/skills/remotion-short-editor

# Or global installation (Windows)
git clone https://github.com/FadhilHumam/Remotion-Short-Editor.git "%USERPROFILE%\.gemini\config\skills\remotion-short-editor"
```

## Repository Structure

```text
Remotion-Short-Editor/
├── SKILL.md                       # Complete agent skill instructions & 5-stage runbook
├── references/
│   └── prompt-template.md         # Reusable production prompt template
├── assets/
│   ├── banner.svg                 # Animated hero banner
│   ├── workflow.svg               # Animated 5-stage pipeline diagram
│   ├── demo-opening.gif           # Real rendered preview: frame-0 flash & captions
│   └── demo-climax.gif            # Real rendered preview: transitions & dramatic FX
└── README.md
```
