import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { UniversalSubtitleOverlay } from "./UniversalSubtitleOverlay";

export interface SfxCue {
  id: string;
  file: string;
  startFrame: number;
  durationFrames: number;
  volume: number;
  trimBeforeFrames?: number;
  fadeInFrames?: number;
  fadeOutFrames?: number;
  desc?: string;
}

export interface PunchCue {
  startFrame: number;
  endFrame: number;
  scale: number;
}

export interface ShakeCue {
  startFrame: number;
  durationFrames: number;
  intensity: number;
}

export interface TransitionCue {
  cutFrame: number;
  type?: "directional_slide" | "diagonal_slide" | "zoom_blur";
  durationFrames: number;
  blurPx: number;
  shiftX?: number;
  shiftY?: number;
  scalePulse?: number;
  rotateDeg?: number;
}

export interface ColorOverlayCue {
  type: "red_tint" | "desaturate";
  startFrame: number;
  endFrame: number;
  maxOpacity?: number;
  saturation?: number;
}

export interface FxManifest {
  totalFrames: number;
  fps: number;
  videoSource: string;
  sfxCues: SfxCue[];
  punches: PunchCue[];
  shakes: ShakeCue[];
  transitions?: TransitionCue[];
  cutTransitions?: TransitionCue[];
  colorOverlays: ColorOverlayCue[];
}

interface VampireVideoWithFXProps {
  videoSource: string;
  fxManifest: FxManifest;
  subtitleChunks: any[];
  subscriberText?: string;
  subtitleTop?: number;
  subscriberTop?: number;
  // Opening flash keyframes [start, peak, end] in frames + peak opacity
  flash?: { start: number; peak: number; end: number; max: number };
  renderSubscriberOverlay?: boolean;
}

export const VampireVideoWithFX: React.FC<VampireVideoWithFXProps> = ({
  videoSource,
  fxManifest,
  subtitleChunks,
  subscriberText = "2.657/5000",
  subtitleTop,
  subscriberTop = 1570,
  flash = { start: 0, peak: 0, end: 11, max: 0.95 },
  renderSubscriberOverlay = false,
}) => {
  const frame = useCurrentFrame();

  // 1. Digital Punch-in (smooth 1.0 -> targetScale -> 1.0)
  let currentScale = 1.0;
  for (const punch of fxManifest.punches) {
    if (frame >= punch.startFrame && frame <= punch.endFrame) {
      const punchDuration = punch.endFrame - punch.startFrame;
      const inDuration = Math.min(6, Math.floor(punchDuration / 3));
      const outDuration = Math.min(8, Math.floor(punchDuration / 3));

      if (frame < punch.startFrame + inDuration) {
        currentScale = interpolate(
          frame,
          [punch.startFrame, punch.startFrame + inDuration],
          [1.0, punch.scale],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        );
      } else if (frame > punch.endFrame - outDuration) {
        currentScale = interpolate(
          frame,
          [punch.endFrame - outDuration, punch.endFrame],
          [punch.scale, 1.0],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        );
      } else {
        currentScale = punch.scale;
      }
      break;
    }
  }

  // 2. Micro-shake (4-8 frames decaying sine wave)
  let shakeX = 0;
  let shakeY = 0;
  for (const shake of fxManifest.shakes) {
    if (
      frame >= shake.startFrame &&
      frame < shake.startFrame + shake.durationFrames
    ) {
      const elapsed = frame - shake.startFrame;
      const decay = 1 - elapsed / shake.durationFrames;
      shakeX = Math.sin(frame * 4.8) * shake.intensity * decay;
      shakeY = Math.cos(frame * 4.2) * (shake.intensity * 0.5) * decay;
      break;
    }
  }

  // 3. Cut transitions (directional slide, diagonal slide, zoom blur)
  let transitionBlur = 0;
  let transitionShiftX = 0;
  let transitionShiftY = 0;
  let transitionScale = 1.0;
  let transitionRotate = 0;

  const transitionList = fxManifest.transitions || fxManifest.cutTransitions || [];
  for (const trans of transitionList) {
    const half = trans.durationFrames / 2;
    if (Math.abs(frame - trans.cutFrame) <= half) {
      const progress = 1 - Math.abs(frame - trans.cutFrame) / half;
      transitionBlur = trans.blurPx * progress;
      transitionShiftX = (trans.shiftX || 0) * progress;
      transitionShiftY = (trans.shiftY || 0) * progress;
      transitionRotate = (trans.rotateDeg || 0) * progress;
      if (trans.scalePulse && trans.scalePulse > 1.0) {
        transitionScale = 1.0 + (trans.scalePulse - 1.0) * progress;
      }
      break;
    }
  }

  // 4. Color adjustments (desaturation & red tint)
  let saturation = 1.0;
  let redTintOpacity = 0.0;

  for (const overlay of fxManifest.colorOverlays) {
    if (frame >= overlay.startFrame && frame <= overlay.endFrame) {
      const dur = overlay.endFrame - overlay.startFrame;
      const fadeInFrames = Math.min(6, Math.floor(dur / 4));
      const fadeOutFrames = Math.min(8, Math.floor(dur / 3));

      let factor = 1.0;
      if (frame < overlay.startFrame + fadeInFrames) {
        factor = interpolate(
          frame,
          [overlay.startFrame, overlay.startFrame + fadeInFrames],
          [0, 1],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        );
      } else if (frame > overlay.endFrame - fadeOutFrames) {
        factor = interpolate(
          frame,
          [overlay.endFrame - fadeOutFrames, overlay.endFrame],
          [1, 0],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        );
      }

      if (overlay.type === "desaturate" && overlay.saturation !== undefined) {
        saturation = interpolate(factor, [0, 1], [1.0, overlay.saturation]);
      } else if (
        overlay.type === "red_tint" &&
        overlay.maxOpacity !== undefined
      ) {
        redTintOpacity = overlay.maxOpacity * factor;
      }
    }
  }

  // 5. Camera Shutter Flash (from frame 0 decaying smoothly across initial frames)
  let flashOpacity = 0.0;
  if (frame >= flash.start && frame <= flash.end) {
    if (flash.peak <= flash.start) {
      flashOpacity = interpolate(
        frame,
        [flash.start, flash.end],
        [flash.max, 0],
        { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
      );
    } else if (frame <= flash.peak) {
      flashOpacity = interpolate(
        frame,
        [flash.start, flash.peak],
        [0.92, flash.max],
        { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
      );
    } else {
      flashOpacity = interpolate(
        frame,
        [flash.peak, flash.end],
        [flash.max, 0],
        { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
      );
    }
  }

  // 6. Target Subscriber Overlay (strictly frame range [300, 600) / seconds 5 to 10)
  let subOverlayOpacity = 0.0;
  let subOverlayScale = 1.0;
  if (frame >= 300 && frame < 600) {
    if (frame < 312) {
      subOverlayOpacity = interpolate(frame, [300, 312], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
      subOverlayScale = interpolate(frame, [300, 312], [0.88, 1.0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
    } else if (frame >= 588) {
      subOverlayOpacity = interpolate(frame, [588, 599], [1, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
      subOverlayScale = 1.0;
    } else {
      subOverlayOpacity = 1.0;
      subOverlayScale = 1.0;
    }
  }

  const combinedX = shakeX + transitionShiftX;
  const combinedY = shakeY + transitionShiftY;
  // Overscan so shifts, tilt and blur never expose empty canvas edges
  const rad = (Math.abs(transitionRotate) * Math.PI) / 180;
  // translate() sits after scale() so it is scaled too; origin is center 45%
  const needX = 1 / Math.max(0.5, 1 - (2 * Math.abs(combinedX)) / 1080);
  const needY = 1 / Math.max(0.5, 1 - Math.abs(combinedY) / (0.45 * 1920));
  const coverScale =
    Math.max(needX, needY) +
    (transitionBlur * 3) / 540 +
    (rad > 0 ? Math.sin(rad) * (1920 / 1080) + (1 - Math.cos(rad)) : 0);
  const combinedScale = Math.max(currentScale * transitionScale, coverScale);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#000000",
        overflow: "hidden",
      }}
    >
      {/* 
        LAYER 1: Continuous Video Container
        Single instance of OffthreadVideo, 100% original embedded audio at volume 1.0.
        All visual FX & cut transitions applied via container transforms and filters.
      */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          transform: `scale(${combinedScale}) translate(${combinedX}px, ${combinedY}px) rotate(${transitionRotate}deg)`,
          filter: `blur(${transitionBlur.toFixed(2)}px) saturate(${saturation.toFixed(2)})`,
          transformOrigin: "center 45%", // Keeps upper body and head perfectly framed
          transition: "none",
        }}
      >
        <OffthreadVideo
          src={staticFile(videoSource)}
          volume={1.0}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
          }}
        />
      </div>

      {/* 
        LAYER 2: Subtle Red Vignette / Tint Overlay
        Smoothly fades in during high-tension narrative moments.
      */}
      {redTintOpacity > 0.005 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundColor: `rgba(220, 20, 40, ${redTintOpacity.toFixed(3)})`,
            mixBlendMode: "color",
            pointerEvents: "none",
          }}
        />
      )}

      {/* 
        LAYER 2.5: Opening Camera Flash Overlay
      */}
      {flashOpacity > 0.01 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundColor: "#ffffff",
            opacity: flashOpacity,
            pointerEvents: "none",
            zIndex: 25,
          }}
        />
      )}

      {/* 
        LAYER 3: Local SFX Audio Tracks
        Sequenced local audio clips with fade-in and fade-out to prevent audio pops.
      */}
      {fxManifest.sfxCues.map((cue) => {
        const fadeInF = cue.fadeInFrames ?? 3;
        const fadeOutF = cue.fadeOutFrames ?? 4;
        return (
          <Sequence
            key={cue.id}
            from={cue.startFrame}
            durationInFrames={cue.durationFrames}
          >
            <Audio
              src={staticFile(cue.file)}
              trimBefore={cue.trimBeforeFrames}
              volume={(f) => {
                const fadeIn =
                  fadeInF > 0
                    ? interpolate(f, [0, fadeInF], [0, cue.volume], {
                        extrapolateLeft: "clamp",
                        extrapolateRight: "clamp",
                      })
                    : cue.volume;
                const fadeOut =
                  fadeOutF > 0
                    ? interpolate(
                        f,
                        [cue.durationFrames - fadeOutF, cue.durationFrames],
                        [cue.volume, 0],
                        {
                          extrapolateLeft: "clamp",
                          extrapolateRight: "clamp",
                        }
                      )
                    : cue.volume;
                return Math.min(fadeIn, fadeOut);
              }}
            />
          </Sequence>
        );
      })}

      {/* 
        LAYER 4: Animated Subtitle Overlay
        Bold rounded Fredoka, yellow active word, red punch words, bottom-center safe zone.
      */}
      <UniversalSubtitleOverlay chunks={subtitleChunks} top={subtitleTop} />

      {/* 
        LAYER 5: Target Subscriber Overlay (strictly seconds 5 to 10 / frames [300, 600))
        Only rendered when enabled via props (omitted when already baked in footage)
      */}
      {renderSubscriberOverlay && subOverlayOpacity > 0.01 && (
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: subscriberTop,
            transform: `translateX(-50%) scale(${subOverlayScale})`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            opacity: subOverlayOpacity,
            zIndex: 60,
            pointerEvents: "none",
            userSelect: "none",
          }}
        >
          <span
            style={{
              fontFamily:
                "'Fredoka', 'Lilita One', 'Montserrat', -apple-system, BlinkMacSystemFont, sans-serif",
              fontWeight: 900,
              fontSize: 34,
              color: "#FFFFFF",
              letterSpacing: 2,
              WebkitTextStroke: "4px #000000",
              paintOrder: "stroke fill",
              textShadow: "0 3px 8px rgba(0, 0, 0, 0.9)",
              lineHeight: 1.15,
            }}
          >
            SUBSCRIBER
          </span>
          <span
            style={{
              fontFamily:
                "'Fredoka', 'Lilita One', 'Montserrat', -apple-system, BlinkMacSystemFont, sans-serif",
              fontWeight: 900,
              fontSize: 42,
              color: "#FF2E4D",
              letterSpacing: 1.5,
              WebkitTextStroke: "5px #000000",
              paintOrder: "stroke fill",
              textShadow: "0 4px 10px rgba(0, 0, 0, 0.95)",
              lineHeight: 1.2,
            }}
          >
            {subscriberText}
          </span>
        </div>
      )}
    </AbsoluteFill>
  );
};
