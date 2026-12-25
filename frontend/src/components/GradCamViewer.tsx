import { useRef, useState } from 'react';
import { Columns2, Download, Eye, Info, SlidersHorizontal, SplitSquareHorizontal } from 'lucide-react';
import { buildAuthMediaUrl } from '../lib/api';

type ViewMode = 'side-by-side' | 'overlay' | 'wipe';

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
  const [viewMode, setViewMode] = useState<ViewMode>('side-by-side');
  const [opacity, setOpacity] = useState(0.55);
  const [wipePct, setWipePct] = useState(50);
  const [useRawHeatmap, setUseRawHeatmap] = useState(false);
  const [exporting, setExporting] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  const authOriginal = buildAuthMediaUrl(originalUrl);
  const authHeat = buildAuthMediaUrl(heatmapUrl);
  const authOverlay = buildAuthMediaUrl(overlayUrl);
  const activeRightUrl = useRawHeatmap ? authHeat : authOverlay;

  const titleLabel =
    method === 'vit_attention'
      ? 'Original vs. ViT Attention Rollout'
      : 'Original vs. Grad-CAM Heatmap';

  const loadImg = (src: string): Promise<HTMLImageElement> =>
    new Promise((resolve, reject) => {
      const img = new Image();
      img.crossOrigin = 'anonymous';
      img.onload = () => resolve(img);
      img.onerror = reject;
      img.src = src;
    });

  const downloadComposite = async () => {
    if (!authOriginal) return;
    setExporting(true);
    try {
      const [origImg, rightImg] = await Promise.all([
        loadImg(authOriginal),
        loadImg(activeRightUrl),
      ]);
      const h = 480;
      const w = Math.max(Math.round((origImg.naturalWidth / Math.max(origImg.naturalHeight, 1)) * h), 320);
      const pad = 20;
      const headerH = 44;
      const footerH = 32;

      const canvas = document.createElement('canvas');
      canvas.width = w * 2 + pad * 3;
      canvas.height = h + headerH + footerH;
      const ctx = canvas.getContext('2d');
      if (!ctx) return;

      ctx.fillStyle = '#070b1a';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      ctx.fillStyle = '#e2e8f0';
      ctx.font = 'bold 16px sans-serif';
      ctx.fillText('Original Image', pad, 28);
      ctx.fillText(
        useRawHeatmap ? 'Heatmap Only' : method === 'vit_attention' ? 'ViT Attention Overlay' : 'Grad-CAM Overlay',
        w + pad * 2,
        28
      );

      ctx.drawImage(origImg, pad, headerH, w, h);
      ctx.drawImage(rightImg, w + pad * 2, headerH, w, h);

      ctx.fillStyle = '#94a3b8';
      ctx.font = '12px sans-serif';
      ctx.fillText(
        'Note: Visualized regions indicate model attention/contribution, not independently verified proof of manipulation.',
        pad,
        h + headerH + 20
      );

      const link = document.createElement('a');
      link.download = `comparison_${method}.png`;
      link.href = canvas.toDataURL('image/png');
      link.click();
    } catch {
      // Fallback: open single overlay in new tab if CORS blocks canvas export
      window.open(authOverlay, '_blank', 'noopener,noreferrer');
    } finally {
      setExporting(false);
    }
  };

  return (
    <div className="cyber-card space-y-5 p-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="flex items-center gap-2 text-lg font-semibold text-white">
            <Eye className="h-5 w-5 text-violet-400" />
            {titleLabel}
          </h3>
          <p className="font-mono text-xs text-slate-400">Target layer: {targetLayer}</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setUseRawHeatmap((v) => !v)}
            className={`rounded-lg border px-2.5 py-1.5 text-[11px] font-medium transition ${
              useRawHeatmap
                ? 'border-cyan-500/50 bg-cyan-500/15 text-cyan-200'
                : 'border-navy-700 bg-navy-950 text-slate-300 hover:border-navy-600'
            }`}
          >
            {useRawHeatmap ? 'Showing: Raw Heatmap' : 'Showing: Blended Overlay'}
          </button>
          <a
            href={authOverlay}
            download
            className="inline-flex items-center gap-1.5 rounded-lg border border-indigo-500/40 bg-indigo-500/15 px-3 py-1.5 text-xs font-medium text-indigo-200 transition hover:bg-indigo-500/25"
          >
            <Download className="h-3.5 w-3.5" /> Overlay PNG
          </a>
          {authOriginal && (
            <button
              type="button"
              disabled={exporting}
              onClick={downloadComposite}
              className="inline-flex items-center gap-1.5 rounded-lg border border-violet-500/40 bg-violet-500/15 px-3 py-1.5 text-xs font-medium text-violet-200 transition hover:bg-violet-500/25 disabled:opacity-50"
            >
              <Download className="h-3.5 w-3.5" /> {exporting ? 'Exporting...' : 'Comparison PNG'}
            </button>
          )}
        </div>
      </div>

      {/* Mode Switcher */}
      <div className="flex flex-wrap gap-2">
        {[
          { id: 'side-by-side' as const, label: 'Side-by-Side', icon: Columns2 },
          { id: 'overlay' as const, label: 'Overlay Slider', icon: SlidersHorizontal },
          { id: 'wipe' as const, label: 'Before / After Wipe', icon: SplitSquareHorizontal },
        ].map((tab) => (
          <button
            key={tab.id}
            type="button"
            onClick={() => setViewMode(tab.id)}
            className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-medium transition ${
              viewMode === tab.id
                ? 'border-indigo-500/50 bg-indigo-500/20 text-indigo-200'
                : 'border-navy-700 bg-navy-950/70 text-slate-400 hover:text-white'
            }`}
          >
            <tab.icon className="h-3.5 w-3.5" /> {tab.label}
          </button>
        ))}
      </div>

      {/* Side-by-Side View */}
      {viewMode === 'side-by-side' && (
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
            <p className="mb-2 text-xs font-medium text-slate-400">
              {useRawHeatmap ? 'Raw Heatmap' : 'Explained Overlay'}
            </p>
            <img
              src={activeRightUrl}
              alt="Grad-CAM visualization"
              className="h-72 w-full rounded-lg object-contain"
            />
          </div>
        </div>
      )}

      {/* Overlay Opacity View */}
      {viewMode === 'overlay' && (
        <div className="space-y-3">
          <div className="relative mx-auto h-80 w-full max-w-2xl overflow-hidden rounded-xl border border-navy-700 bg-black/60">
            {authOriginal && (
              <img
                src={authOriginal}
                alt="Original underlay"
                className="absolute inset-0 h-full w-full object-contain"
              />
            )}
            <img
              src={authHeat}
              alt="Grad-CAM heatmap overlay"
              style={{ opacity }}
              className="absolute inset-0 h-full w-full object-contain mix-blend-screen transition-opacity"
            />
          </div>
          <div className="flex flex-wrap items-center justify-center gap-4">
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
            <span className="font-mono text-xs text-indigo-300">{Math.round(opacity * 100)}%</span>
          </div>
        </div>
      )}

      {/* Before / After Wipe Slider */}
      {viewMode === 'wipe' && (
        <div className="space-y-3">
          <div
            ref={containerRef}
            className="relative mx-auto h-80 w-full max-w-2xl select-none overflow-hidden rounded-xl border border-navy-700 bg-black/60"
          >
            {/* Bottom layer: Explained image */}
            <img
              src={activeRightUrl}
              alt="Explained image"
              className="absolute inset-0 h-full w-full object-contain"
            />
            {/* Top layer: Original clipped from left */}
            {authOriginal && (
              <div
                className="absolute inset-0 overflow-hidden"
                style={{ clipPath: `inset(0 ${100 - wipePct}% 0 0)` }}
              >
                <img
                  src={authOriginal}
                  alt="Original image"
                  className="absolute inset-0 h-full w-full object-contain"
                />
              </div>
            )}
            {/* Divider line */}
            <div
              className="pointer-events-none absolute inset-y-0 w-0.5 bg-cyan-400 shadow-[0_0_8px_rgba(34,211,238,0.8)]"
              style={{ left: `${wipePct}%` }}
            />
            <span className="pointer-events-none absolute left-3 top-3 rounded bg-black/70 px-2 py-0.5 text-[10px] font-semibold text-white">
              Original
            </span>
            <span className="pointer-events-none absolute right-3 top-3 rounded bg-black/70 px-2 py-0.5 text-[10px] font-semibold text-cyan-300">
              {useRawHeatmap ? 'Heatmap' : 'Overlay'}
            </span>
          </div>
          <div className="flex flex-wrap items-center justify-center gap-4">
            <label className="text-xs font-medium text-slate-300">Swipe Position</label>
            <input
              type="range"
              min={0}
              max={100}
              step={1}
              value={wipePct}
              onChange={(e) => setWipePct(Number(e.target.value))}
              className="h-2 w-64 cursor-pointer accent-cyan-400"
            />
            <span className="font-mono text-xs text-cyan-300">{wipePct}%</span>
          </div>
        </div>
      )}

      <div className="flex items-start gap-2 rounded-xl border border-indigo-500/20 bg-navy-950/80 p-3 text-xs text-slate-300">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-cyan-400" />
        <p>{caveatNote}</p>
      </div>
    </div>
  );
}
