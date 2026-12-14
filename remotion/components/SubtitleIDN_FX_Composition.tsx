import React from "react";
import { VampireVideoWithFX } from "./VampireVideoWithFX";
import idnFxManifest from "../../../public/idn_fx_manifest.json";
import idnSubManifest from "../../../public/idn_subtitles_manifest.json";

export const SubtitleIDN_FX_Composition: React.FC = () => {
  return (
    <VampireVideoWithFX
      videoSource="IDN.mp4"
      fxManifest={idnFxManifest as any}
      subtitleChunks={(idnSubManifest as any).chunks || []}
      subtitleTop={1300}
      flash={{ start: 0, peak: 0, end: 4, max: 0.96 }}
      renderSubscriberOverlay={false}
    />
  );
};

