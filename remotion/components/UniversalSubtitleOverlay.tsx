import React, { useEffect, useState } from "react";
import {
  continueRender,
  delayRender,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export type WordItem = {
  text: string;
  startFrame: number;
  endFrame: number;
  type: string;
};

export type ChunkItem = {
  id: string;
  startFrame: number;
  endFrame: number;
  text: string;
  words: WordItem[];
};

export const UniversalSubtitleOverlay: React.FC<{
  chunks: ChunkItem[];
  top?: number;
}> = ({ chunks, top = 1380 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Ensure fonts are completely loaded before capturing any frame
  const [fontHandle] = useState(() =>
    delayRender("Waiting for Fredoka font to load")
  );
  useEffect(() => {
    if (typeof document !== "undefined" && document.fonts) {
      document.fonts.ready
        .then(() => {
          continueRender(fontHandle);
        })
        .catch(() => {
          continueRender(fontHandle);
        });
    } else {
      continueRender(fontHandle);
    }
  }, [fontHandle]);

  // Find active subtitle chunk
  const activeChunk = chunks.find(
    (c) => frame >= c.startFrame && frame <= c.endFrame
  );

  if (!activeChunk) {
    return null;
  }

  const framesSinceChunkStart = Math.max(0, frame - activeChunk.startFrame);

  // Entrance spring animation for chunk: smooth 0.94 -> 1.0
  const chunkSpring = spring({
    frame: framesSinceChunkStart,
    fps,
    config: {
      damping: 20,
      mass: 0.3,
      stiffness: 300,
    },
  });

  const chunkScale = interpolate(chunkSpring, [0, 1], [0.94, 1.0]);
  const chunkOpacity = interpolate(framesSinceChunkStart, [0, 2], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const words = activeChunk.words;
  const activeWordIndex = words.findIndex(
    (w) => frame >= w.startFrame && frame <= w.endFrame
  );

  // Controlled micro-shake only on intense story twist moments (e.g. blood report, broccoli)
  const isDramaticBeat =
    activeChunk.words.some((w) => w.type === "punch_red") &&
    framesSinceChunkStart < 12;

  let chunkShakeX = 0;
  let chunkShakeY = 0;
  if (isDramaticBeat) {
    const decay = 1 - framesSinceChunkStart / 12;
    chunkShakeX = Math.sin(frame * 4.5) * 3 * decay;
    chunkShakeY = Math.cos(frame * 4.0) * 1.5 * decay;
  }

  // Responsive 64-68px font within 64-72px spec so max 2 lines holds cleanly
  const fontSize = activeChunk.text.length > 24 ? 64 : 68;

  return (
    <div
      style={{
        position: "absolute",
        left: "50%",
        top, // Safe bottom-center zone (above mobile platform UI, below action)
        transform: `translateX(-50%) translate(${chunkShakeX}px, ${chunkShakeY}px) scale(${chunkScale})`,
        width: 900, // Exactly 90px margin on each side of 1080px canvas
        padding: "0 10px",
        opacity: chunkOpacity,
        zIndex: 50,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        pointerEvents: "none",
        userSelect: "none",
      }}
    >
      {/* NO background box */}
      <div
        style={{
          width: "100%",
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          alignItems: "center",
          gap: "8px 16px",
          textAlign: "center",
        }}
      >
        {words.map((w, idx) => {
          const isCurrentlySpoken = idx === activeWordIndex;
          const isPast = activeWordIndex !== -1 && idx < activeWordIndex;
          const isRed = w.type === "punch_red";
          const isImportant = isRed || w.type === "punch_yellow";

          // Subtle scale punch ONLY on important words (normal words stay steady without bouncing)
          const framesSinceWordStart = Math.max(0, frame - w.startFrame);
          const wordSpring =
            isCurrentlySpoken && isImportant
              ? spring({
                  frame: framesSinceWordStart,
                  fps,
                  config: { damping: 16, mass: 0.2, stiffness: 360 },
                })
              : 1;

          // Stable subtle punch: 1.00 -> 1.06 without DOM reflow
          const wordScale =
            isCurrentlySpoken && isImportant
              ? interpolate(wordSpring, [0, 1], [1.0, 1.06])
              : 1.0;

          // Palette (do not pre-reveal dramatic red words before spoken):
          // Active normal: Vivid Electric Yellow (#FFE81F)
          // Active dramatic: Vivid Red (#FF2E4D)
          // Past dramatic words: Soft Coral Red (#FF5E73)
          // Past spoken words: Clean off-white (#EDEDED)
          // Upcoming words: Pure White (#FFFFFF)
          let wordColor = "#FFFFFF";
          let wordGlow = "0 4px 12px rgba(0,0,0,0.85)";

          if (isCurrentlySpoken) {
            if (isRed) {
              wordColor = "#FF2E4D";
              wordGlow = "0 0 20px #FF2E4D, 0 4px 12px rgba(0,0,0,0.95)";
            } else {
              wordColor = "#FFE81F";
              wordGlow = "0 0 18px #FFE81F, 0 4px 12px rgba(0,0,0,0.95)";
            }
          } else if (isPast) {
            if (isRed) {
              wordColor = "#FF5E73";
              wordGlow = "0 0 10px rgba(255, 46, 77, 0.45), 0 4px 10px rgba(0,0,0,0.85)";
            } else {
              wordColor = "#EDEDED";
            }
          }

          return (
            <span
              key={`${w.text}_${idx}`}
              style={{
                display: "inline-block",
                transform: `scale(${wordScale})`,
                transformOrigin: "center center",
                fontFamily:
                  "'Fredoka', 'Lilita One', 'Montserrat', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
                fontSize,
                fontWeight: 900,
                lineHeight: 1.25,
                textTransform: "uppercase",
                letterSpacing: "0.02em",
                color: wordColor,
                WebkitTextStroke: "6px #000000",
                paintOrder: "stroke fill",
                textShadow: wordGlow,
                filter: isCurrentlySpoken
                  ? "drop-shadow(0 6px 14px rgba(0,0,0,0.92))"
                  : "drop-shadow(0 3px 8px rgba(0,0,0,0.80))",
              }}
            >
              {w.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};

