import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { AlertTriangle, ArrowLeft, Download, FileText, Info, Video } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { DashboardLayout } from '../components/DashboardLayout';
import { GradCamViewer } from '../components/GradCamViewer';
import { StatusBadge } from '../components/StatusBadge';
import { apiClient, buildAuthMediaUrl } from '../lib/api';
import type { DetectionResult, ReportItem } from '../types';

export function DetectionResultPage() {
  const { id } = useParams<{ id: string }>();
  const [det, setDet] = useState<DetectionResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [reportBusy, setReportBusy] = useState(false);

  const fetchDet = async () => {
    try {
      const res = await apiClient.get<DetectionResult>(`/detections/${id}`);
      setDet(res.data);
    } catch {
      setError('Detection record not found or access denied.');
    }
  };

  useEffect(() => {
    fetchDet();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const exportPdf = async () => {
    if (!det) return;
    setReportBusy(true);
    try {
      const res = await apiClient.post<ReportItem>(`/detections/${det.id}/report`);
      window.open(buildAuthMediaUrl(res.data.download_url), '_blank', 'noopener,noreferrer');
      await fetchDet();
    } finally {
      setReportBusy(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Link to="/history" className="inline-flex items-center gap-1.5 text-xs text-slate-400 hover:text-white">
            <ArrowLeft className="h-4 w-4" /> Back to History
          </Link>
          {det && (
            <button
              onClick={exportPdf}
              disabled={reportBusy}
              className="inline-flex items-center gap-2 rounded-xl bg-cyber-gradient px-4 py-2 text-xs font-semibold text-white"
            >
              <FileText className="h-4 w-4" />
              {reportBusy ? 'Generating PDF...' : 'Generate PDF Report'}
            </button>
          )}
        </div>

        {error && (
          <div className="cyber-card p-6 text-sm text-rose-300">{error}</div>
        )}

        {!det && !error && (
          <div className="cyber-card p-10 text-center text-sm text-slate-400">
            Loading detection record...
          </div>
        )}

        {det && (
          <>
            {/* Verdict Header */}
            <div className="cyber-card space-y-4 p-6">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <div className="mb-2 flex items-center gap-2">
                    <span className="font-mono text-xs text-slate-400">Detection #{det.id}</span>
                    <StatusBadge status={det.status} predictionLabel={det.prediction_label} />
                  </div>
                  <h1 className="text-2xl font-bold text-white">
                    {det.verdict_text ||
                      (det.status === 'model_not_trained'
                        ? 'Model Checkpoint Required'
                        : det.status.toUpperCase())}
                  </h1>
                  <p className="mt-1 text-xs text-slate-400">
                    {det.original_filename} &bull; {det.media_type.toUpperCase()} &bull; Model:{' '}
                    <span className="font-mono text-indigo-300">
                      {det.model_name} v{det.model_version}
                    </span>
                  </p>
                </div>

                {det.confidence_score !== null && (
                  <div className="rounded-2xl border border-navy-700 bg-navy-950 px-5 py-3 text-right">
                    <p className="text-[11px] uppercase tracking-wider text-slate-400">Confidence</p>
                    <p className="font-mono text-3xl font-bold text-white">
                      {(det.confidence_score * 100).toFixed(1)}%
                    </p>
                  </div>
                )}
              </div>

              {det.status === 'model_not_trained' && (
                <div className="flex items-start gap-2.5 rounded-xl border border-amber-500/30 bg-amber-500/10 p-4 text-xs text-amber-200">
                  <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
                  <div>
                    <p className="font-semibold">Honest Inference Notice — No Predictions Fabricated</p>
                    <p className="mt-1">{det.summary || det.error_message}</p>
                    <p className="mt-2 font-mono text-[11px] text-amber-300">
                      Train checkpoint: python ml/training/train.py --model {det.model_name}
                    </p>
                  </div>
                </div>
              )}

              {det.summary && det.status !== 'model_not_trained' && (
                <p className="text-sm text-slate-300">{det.summary}</p>
              )}

              <div className="grid gap-3 pt-2 text-xs sm:grid-cols-4">
                <div className="rounded-xl bg-navy-950 p-3">
                  <p className="text-slate-500">Device</p>
                  <p className="font-mono text-slate-200">{det.inference_device || 'N/A'}</p>
                </div>
                <div className="rounded-xl bg-navy-950 p-3">
                  <p className="text-slate-500">Latency</p>
                  <p className="font-mono text-slate-200">
                    {det.inference_time_ms !== null ? `${det.inference_time_ms} ms` : 'N/A'}
                  </p>
                </div>
                <div className="rounded-xl bg-navy-950 p-3">
                  <p className="text-slate-500">Faces Detected</p>
                  <p className="font-mono text-slate-200">{det.faces_detected ?? 'See frames'}</p>
                </div>
                <div className="rounded-xl bg-navy-950 p-3">
                  <p className="text-slate-500">Timestamp</p>
                  <p className="font-mono text-slate-200">
                    {new Date(det.created_at).toLocaleString()}
                  </p>
                </div>
              </div>
            </div>

            {/* Grad-CAM Viewer */}
            {det.gradcam_explanations.map((g) => (
              <GradCamViewer
                key={g.id}
                originalUrl={det.media_url}
                heatmapUrl={g.heatmap_url}
                overlayUrl={g.overlay_url}
                method={g.method}
                targetLayer={g.target_layer}
                caveatNote={g.caveat_note}
              />
            ))}

            {/* Original image preview when no Grad-CAM exists */}
            {det.media_type === 'image' && det.gradcam_explanations.length === 0 && det.media_url && (
              <div className="cyber-card p-6">
                <h3 className="mb-3 font-semibold text-white">Uploaded Image Preview</h3>
                <img
                  src={buildAuthMediaUrl(det.media_url)}
                  alt="Uploaded media"
                  className="max-h-96 rounded-xl border border-navy-700 object-contain"
                />
              </div>
            )}

            {/* SHAP Visualization */}
            {det.shap_explanations.map((s) => (
              <div key={s.id} className="cyber-card space-y-4 p-6">
                <h3 className="text-lg font-semibold text-white">SHAP Region Contributions</h3>
                {s.plot_url && (
                  <img
                    src={buildAuthMediaUrl(s.plot_url)}
                    alt="SHAP attribution plot"
                    className="w-full max-w-2xl rounded-xl border border-navy-700"
                  />
                )}
                {s.feature_contributions && s.feature_contributions.length > 0 && (
                  <div className="h-60 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={s.feature_contributions.slice(0, 10)}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1a274d" />
                        <XAxis dataKey="region" stroke="#94a3b8" fontSize={11} />
                        <YAxis stroke="#94a3b8" fontSize={11} />
                        <Tooltip
                          contentStyle={{
                            backgroundColor: '#0b1124',
                            borderColor: '#1a274d',
                            borderRadius: '12px',
                          }}
                        />
                        <Bar dataKey="contribution" name="SHAP Value">
                          {s.feature_contributions.slice(0, 10).map((entry, idx) => (
                            <Cell
                              key={idx}
                              fill={entry.contribution >= 0 ? '#f43f5e' : '#10b981'}
                            />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                )}
                <p className="text-xs text-amber-200">{s.caveat_note}</p>
              </div>
            ))}

            {/* Video Timeline Frames */}
            {det.media_type === 'video' && (
              <div className="cyber-card space-y-4 p-6">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h3 className="flex items-center gap-2 text-lg font-semibold text-white">
                    <Video className="h-5 w-5 text-violet-400" /> Extracted Frame Timeline
                  </h3>
                  <p className="font-mono text-xs text-slate-400">
                    Extracted: {det.frames_extracted} | Analyzed: {det.frames_analyzed} | Suspicious:{' '}
                    {det.suspicious_frames_count}
                  </p>
                </div>
                <div className="grid gap-4 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
                  {det.frames.map((f) => (
                    <div
                      key={f.id}
                      className={`overflow-hidden rounded-xl border ${
                        f.is_suspicious ? 'border-rose-500/60' : 'border-navy-700'
                      } bg-navy-950`}
                    >
                      <img
                        src={buildAuthMediaUrl(f.gradcam_url || f.frame_url)}
                        alt={`Frame ${f.frame_index}`}
                        className="h-32 w-full object-cover"
                      />
                      <div className="space-y-1 p-2.5 text-[11px]">
                        <div className="flex items-center justify-between font-mono text-slate-300">
                          <span>#{f.frame_index}</span>
                          <span>{(f.timestamp_ms / 1000).toFixed(2)}s</span>
                        </div>
                        <p className="text-slate-400">Faces: {f.faces_detected}</p>
                        <p
                          className={`font-semibold ${
                            f.prediction_label === 'fake'
                              ? 'text-rose-400'
                              : f.prediction_label === 'real'
                              ? 'text-emerald-400'
                              : 'text-slate-500'
                          }`}
                        >
                          {f.prediction_label
                            ? `${f.prediction_label.toUpperCase()} (${((f.confidence_score || 0) * 100).toFixed(1)}%)`
                            : 'Not classified'}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Reports & Limitations */}
            {det.reports.length > 0 && (
              <div className="cyber-card space-y-2 p-6">
                <h3 className="font-semibold text-white">Generated PDF Reports</h3>
                {det.reports.map((r) => (
                  <a
                    key={r.id}
                    href={buildAuthMediaUrl(r.download_url)}
                    target="_blank"
                    rel="noreferrer"
                    className="flex items-center justify-between rounded-xl border border-navy-700 bg-navy-950 px-4 py-2.5 text-xs hover:border-indigo-500"
                  >
                    <span className="font-mono text-slate-200">{r.report_filename}</span>
                    <span className="inline-flex items-center gap-1.5 text-indigo-400">
                      <Download className="h-3.5 w-3.5" /> {(r.file_size_bytes / 1024).toFixed(1)} KB
                    </span>
                  </a>
                ))}
              </div>
            )}

            {det.limitations_note && (
              <div className="flex items-start gap-2 rounded-xl border border-navy-700 bg-navy-900/60 p-4 text-xs text-slate-400">
                <Info className="mt-0.5 h-4 w-4 shrink-0 text-cyan-400" />
                <p>{det.limitations_note}</p>
              </div>
            )}
          </>
        )}
      </div>
    </DashboardLayout>
  );
}
