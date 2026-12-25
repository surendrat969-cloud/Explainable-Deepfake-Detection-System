import { useState } from 'react';
import { Download, Eye, Info } from 'lucide-react';
import { buildAuthMediaUrl } from '../lib/api';

export function GradCamViewer({
  originalUrl,
  heatmapUrl,
  overlayUrl,
  method,
  targetLayer,
  caveatNote,
}: {
  originalUrl: string | null;
  heatmapUrl: string;
  overlayUrl: string;
  method: string;
  targetLayer: string;
  caveatNote: string;
}) {
  const [opacity, setOpacity] = useState(0.55);

  const authOriginal = buildAuthMediaUrl(originalUrl);
  const authHeat = buildAuthMediaUrl(heatmapUrl);
  const authOverlay = buildAuthMediaUrl(overlayUrl);

  return (
    <div className="cyber-card space-y-5 p-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="flex items-center gap-2 text-lg font-semibold text-white">
            <Eye className="h-5 w-5 text-violet-400" />
            {method === 'vit_attention' ? 'ViT Attention Rollout' : 'Grad-CAM Heatmap Overlay'}
          </h3>
          <p className="font-mono text-xs text-slate-400">Layer: {targetLayer}</p>
        </div>
        <a
          href={authOverlay}
          download
          className="inline-flex items-center gap-2 rounded-lg border border-indigo-500/40 bg-indigo-500/15 px-3 py-1.5 text-xs font-medium text-indigo-200 transition hover:bg-indigo-500/25"
        >
          <Download className="h-3.5 w-3.5" /> Download Heatmap Overlay
        </a>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="overflow-hidden rounded-xl border border-navy-700 bg-navy-950 p-2">
          <p className="mb-2 text-xs font-medium text-slate-400">Original Image</p>
          {authOriginal ? (
            <img src={authOriginal} alt="Original input" className="h-72 w-full rounded-lg object-contain" />
          ) : (
            <div className="flex h-72 items-center justify-center text-xs text-slate-500">Original unavailable</div>
          )}
        </div>

        <div className="overflow-hidden rounded-xl border border-navy-700 bg-navy-950 p-2">
          <div className="mb-2 flex items-center justify-between text-xs font-medium text-slate-400">
            <span>Explained Overlay</span>
            <span className="font-mono text-indigo-300">{Math.round(opacity * 100)}% opacity</span>
          </div>
          <div className="relative h-72 w-full overflow-hidden rounded-lg bg-black/50">
            {authOriginal && (
              <img
                src={authOriginal}
                alt="Original underlay"
                className="absolute inset-0 h-full w-full object-contain"
              />
            )}
            <img
              src={authHeat}
              alt="Grad-CAM heatmap"
              style={{ opacity }}
              className="absolute inset-0 h-full w-full object-contain mix-blend-screen transition-opacity"
            />
          </div>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-4">
        <label className="text-xs font-medium text-slate-300">Heatmap Opacity</label>
        <input
          type="range"
          min={0}
          max={1}
          step={0.05}
          value={opacity}
          onChange={(e) => setOpacity(Number(e.target.value))}
          className="h-2 w-64 cursor-pointer accent-indigo-500"
        />
        <span className="font-mono text-xs text-slate-400">{Math.round(opacity * 100)}%</span>
      </div>

      <div className="flex items-start gap-2 rounded-xl border border-amber-500/25 bg-amber-500/10 p-3 text-xs text-amber-200">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
        <p>{caveatNote}</p>
      </div>
    </div>
  );
}
