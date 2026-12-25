import { AlertTriangle, Camera, FileSearch, Info, ScanFace, ShieldCheck } from 'lucide-react';
import { buildAuthMediaUrl } from '../lib/api';
import type { ExifMetadata, ForensicMetrics } from '../types';

export function ForensicsPanel({
  exif,
  forensics,
  elaUrl,
  faceBoxesUrl,
}: {
  exif?: ExifMetadata | null;
  forensics?: ForensicMetrics | null;
  elaUrl?: string | null;
  faceBoxesUrl?: string | null;
}) {
  if (!exif && !forensics) return null;

  const formatBytes = (bytes?: number) => {
    if (!bytes && bytes !== 0) return 'N/A';
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  };

  return (
    <div className="space-y-6">
      {/* Advanced Image Forensics (ELA + Face Regions + Signal Metrics) */}
      {forensics && (
        <div className="cyber-card space-y-5 p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="flex items-center gap-2 text-lg font-semibold text-white">
                <ScanFace className="h-5 w-5 text-cyan-400" />
                Advanced Image Forensics Signals
              </h3>
              <p className="text-xs text-slate-400">
                Computed directly from pixel data using OpenCV &amp; Pillow Error Level Analysis (ELA)
              </p>
            </div>
            <span className="rounded-full border border-cyan-500/30 bg-cyan-500/10 px-3 py-1 font-mono text-[11px] text-cyan-300">
              {forensics.faces_detected} face{forensics.faces_detected === 1 ? '' : 's'} detected
            </span>
          </div>

          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4 text-xs">
            <div className="rounded-xl border border-navy-700 bg-navy-950 p-3.5">
              <p className="text-slate-500">Sharpness (Laplacian Var.)</p>
              <p className="mt-1 font-mono text-lg font-bold text-white">
                {forensics.sharpness_laplacian_var}
              </p>
            </div>
            <div className="rounded-xl border border-navy-700 bg-navy-950 p-3.5">
              <p className="text-slate-500">Noise Residual (MAD)</p>
              <p className="mt-1 font-mono text-lg font-bold text-white">
                {forensics.noise_residual_mad}
              </p>
            </div>
            <div className="rounded-xl border border-navy-700 bg-navy-950 p-3.5">
              <p className="text-slate-500">Edge Density (Canny)</p>
              <p className="mt-1 font-mono text-lg font-bold text-white">
                {(forensics.edge_density * 100).toFixed(2)}%
              </p>
            </div>
            <div className="rounded-xl border border-navy-700 bg-navy-950 p-3.5">
              <p className="text-slate-500">ELA Std / Max (Q{forensics.ela?.jpeg_quality_reference ?? 90})</p>
              <p className="mt-1 font-mono text-lg font-bold text-white">
                {forensics.ela?.ela_std ?? 0} / {forensics.ela?.ela_max ?? 0}
              </p>
            </div>
          </div>

          {forensics.face_bg_sharpness_ratio !== null && (
            <p className="text-xs text-slate-300">
              Face-to-background sharpness ratio:{' '}
              <span className="font-mono font-semibold text-cyan-300">
                {forensics.face_bg_sharpness_ratio}×
              </span>{' '}
              <span className="text-slate-500">(values far from 1.0 indicate depth-of-field blur or blending differences)</span>
            </p>
          )}

          {(elaUrl || faceBoxesUrl) && (
            <div className="grid gap-4 md:grid-cols-2">
              {elaUrl && (
                <div className="overflow-hidden rounded-xl border border-navy-700 bg-navy-950 p-3">
                  <p className="mb-2 text-xs font-medium text-slate-300">
                    Error Level Analysis (ELA) Map
                  </p>
                  <img
                    src={buildAuthMediaUrl(elaUrl)}
                    alt="Error Level Analysis heatmap"
                    className="h-64 w-full rounded-lg bg-black/60 object-contain"
                  />
                  <p className="mt-2 text-[11px] text-slate-500">
                    Brighter regions show higher pixel differences after JPEG Q{forensics.ela?.jpeg_quality_reference ?? 90} re-compression.
                  </p>
                </div>
              )}
              {faceBoxesUrl && (
                <div className="overflow-hidden rounded-xl border border-navy-700 bg-navy-950 p-3">
                  <p className="mb-2 text-xs font-medium text-slate-300">
                    Detected Facial Regions (OpenCV Haar Cascade)
                  </p>
                  <img
                    src={buildAuthMediaUrl(faceBoxesUrl)}
                    alt="Detected face bounding boxes"
                    className="h-64 w-full rounded-lg bg-black/60 object-contain"
                  />
                  <p className="mt-2 text-[11px] text-slate-500">
                    Bounding boxes indicate candidate frontal face regions located for inspection.
                  </p>
                </div>
              )}
            </div>
          )}

          <div className="rounded-xl border border-navy-700 bg-navy-950/70 p-4">
            <p className="mb-2 flex items-center gap-1.5 text-xs font-semibold text-slate-200">
              <FileSearch className="h-4 w-4 text-indigo-400" /> Heuristic Observations
            </p>
            <ul className="space-y-1.5 text-xs text-slate-300">
              {forensics.observations.map((obs, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-cyan-400" />
                  <span>{obs}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="flex items-start gap-2 rounded-xl border border-indigo-500/20 bg-navy-950/80 p-3 text-xs text-slate-300">
            <Info className="mt-0.5 h-4 w-4 shrink-0 text-cyan-400" />
            <p>{forensics.disclaimer}</p>
          </div>
        </div>
      )}

      {/* EXIF Metadata Analysis */}
      {exif && (
        <div className="cyber-card space-y-4 p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="flex items-center gap-2 text-lg font-semibold text-white">
                <Camera className="h-5 w-5 text-violet-400" />
                Image Metadata (EXIF) Inspection
              </h3>
              <p className="text-xs text-slate-400">
                Header and embedded EXIF tags extracted directly from the uploaded file
              </p>
            </div>
            {exif.editing_software_detected ? (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-amber-500/40 bg-amber-500/15 px-3 py-1 text-[11px] font-medium text-amber-200">
                <AlertTriangle className="h-3.5 w-3.5" /> Editing Software Tag Found
              </span>
            ) : (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-navy-700 bg-navy-950 px-3 py-1 text-[11px] font-medium text-slate-300">
                <ShieldCheck className="h-3.5 w-3.5 text-indigo-400" />
                {exif.exif_fields_found > 0
                  ? `${exif.exif_fields_found} EXIF Tag${exif.exif_fields_found === 1 ? '' : 's'} Found`
                  : 'Basic Header Only (No Camera EXIF)'}
              </span>
            )}
          </div>

          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 text-xs">
            {[
              { label: 'Format / Color Mode', val: `${exif.format} / ${exif.color_mode}` },
              { label: 'Dimensions', val: `${exif.width} × ${exif.height} px` },
              { label: 'File Size', val: formatBytes(exif.file_size_bytes) },
              { label: 'Camera Make', val: exif.camera_make || 'Unavailable' },
              { label: 'Camera Model', val: exif.camera_model || 'Unavailable' },
              { label: 'Software / Tool', val: exif.software || 'Unavailable' },
              { label: 'Date Captured (Original)', val: exif.datetime_original || 'Unavailable' },
              { label: 'Date Modified', val: exif.datetime_modified || 'Unavailable' },
              { label: 'DPI / GPS Tag Present', val: `${exif.dpi || 'Unavailable'} / ${exif.gps_tag_present ? 'Yes (hidden for privacy)' : 'No'}` },
            ].map((item) => (
              <div key={item.label} className="rounded-xl border border-navy-700 bg-navy-950 p-3">
                <p className="text-slate-500">{item.label}</p>
                <p
                  className={`mt-1 truncate font-mono ${
                    item.val === 'Unavailable' ? 'text-slate-500 italic' : 'text-slate-200'
                  }`}
                  title={item.val}
                >
                  {item.val}
                </p>
              </div>
            ))}
          </div>

          {exif.editing_software_detected && exif.software && (
            <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-3 text-xs text-amber-200">
              Software metadata contains editing/generation indicator{' '}
              <span className="font-mono font-semibold">{exif.editing_software_match}</span> (tag:{' '}
              <span className="font-mono">{exif.software}</span>). Note that benign cropping or
              resizing in an editor also writes this tag.
            </div>
          )}

          {exif.missing_fields.length > 0 && (
            <p className="text-[11px] text-slate-500">
              Missing/unavailable tags ({exif.missing_fields.length}):{' '}
              <span className="font-mono">{exif.missing_fields.join(', ')}</span>
            </p>
          )}

          <div className="flex items-start gap-2 rounded-xl border border-navy-700 bg-navy-950/70 p-3 text-xs text-slate-400">
            <Info className="mt-0.5 h-4 w-4 shrink-0 text-cyan-400" />
            <p>{exif.disclaimer}</p>
          </div>
        </div>
      )}
    </div>
  );
}
