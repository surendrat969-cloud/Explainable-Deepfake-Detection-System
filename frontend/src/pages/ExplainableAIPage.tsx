import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { BrainCircuit, Eye, Info, Sparkles } from 'lucide-react';
import { DashboardLayout } from '../components/DashboardLayout';
import { GradCamViewer } from '../components/GradCamViewer';
import { StatusBadge } from '../components/StatusBadge';
import { useAuth } from '../context/AuthContext';
import { apiClient, buildAuthMediaUrl } from '../lib/api';
import type { DetectionListResponse, DetectionResult } from '../types';

export function ExplainableAIPage() {
  const { user } = useAuth();
  const [recentWithXai, setRecentWithXai] = useState<DetectionResult | null>(null);

  useEffect(() => {
    if (!user) return;
    apiClient
      .get<DetectionListResponse>('/detections?page_size=20')
      .then((res) => {
        const match = res.data.items.find(
          (d) => d.gradcam_explanations.length > 0 || d.shap_explanations.length > 0
        );
        setRecentWithXai(match || null);
      })
      .catch(() => setRecentWithXai(null));
  }, [user]);

  return (
    <div className={user ? '' : 'mx-auto max-w-6xl px-6 py-12'}>
      {(() => {
        const content = (
          <div className="space-y-6">
            <div>
              <h1 className="flex items-center gap-2.5 text-2xl font-bold text-white">
                <Eye className="h-6 w-6 text-cyan-400" /> Explainable AI Dashboard
              </h1>
              <p className="mt-1 text-sm text-slate-400">
                Understand model predictions via Grad-CAM heatmaps, SHAP region attributions, and
                Vision Transformer attention rollout.
              </p>
            </div>

            <div className="flex items-start gap-3 rounded-2xl border border-indigo-500/25 bg-navy-950/80 p-4 text-xs text-slate-300">
              <Info className="mt-0.5 h-4 w-4 shrink-0 text-cyan-400" />
              <p>
                <strong className="text-white">How to Read These Maps:</strong> Highlighted regions visualize model
                attention or local feature contribution toward a neural network output. They are{' '}
                <strong className="text-slate-100">not</strong> independently verified forensic proof of manipulation.
              </p>
            </div>

            <div className="grid gap-5 md:grid-cols-3">
              {[
                {
                  icon: Eye,
                  title: 'Grad-CAM',
                  desc: 'Uses gradients flowing into the final convolutional layer (CNN / EfficientNet-B0) to localize influential facial or background regions.',
                },
                {
                  icon: BrainCircuit,
                  title: 'SHAP Partition Explainer',
                  desc: 'Perturbs image regions with blur masking to quantify positive (toward fake) and negative (toward real) spatial contributions.',
                },
                {
                  icon: Sparkles,
                  title: 'ViT Attention Rollout',
                  desc: 'Aggregates multi-head self-attention maps across Vision Transformer blocks to show which patches influenced the CLS token.',
                },
              ].map((card) => (
                <div key={card.title} className="cyber-card p-5">
                  <card.icon className="mb-3 h-6 w-6 text-indigo-400" />
                  <h3 className="font-semibold text-white">{card.title}</h3>
                  <p className="mt-2 text-xs leading-relaxed text-slate-400">{card.desc}</p>
                </div>
              ))}
            </div>

            {recentWithXai?.gradcam_explanations[0] ? (
              <div className="space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2.5">
                    <h2 className="text-lg font-semibold text-white">
                      Latest Generated Explanation (Detection #{recentWithXai.id})
                    </h2>
                    <StatusBadge
                      status={recentWithXai.status}
                      predictionLabel={recentWithXai.prediction_label}
                    />
                    {recentWithXai.confidence_score !== null && (
                      <span className="font-mono text-xs text-indigo-300">
                        {(recentWithXai.confidence_score * 100).toFixed(1)}% confidence
                      </span>
                    )}
                  </div>
                  <Link
                    to={`/results/${recentWithXai.id}`}
                    className="text-xs text-indigo-400 hover:underline"
                  >
                    Open full result &rarr;
                  </Link>
                </div>
                <GradCamViewer
                  originalUrl={recentWithXai.media_url}
                  heatmapUrl={recentWithXai.gradcam_explanations[0].heatmap_url}
                  overlayUrl={recentWithXai.gradcam_explanations[0].overlay_url}
                  method={recentWithXai.gradcam_explanations[0].method}
                  targetLayer={recentWithXai.gradcam_explanations[0].target_layer}
                  caveatNote={recentWithXai.gradcam_explanations[0].caveat_note}
                />
                {recentWithXai.shap_explanations[0]?.plot_url && (
                  <div className="cyber-card p-6">
                    <h3 className="mb-3 text-lg font-semibold text-white">SHAP Attribution Plot</h3>
                    <img
                      src={buildAuthMediaUrl(recentWithXai.shap_explanations[0].plot_url)}
                      alt="SHAP explanation"
                      className="w-full max-w-2xl rounded-xl border border-navy-700"
                    />
                  </div>
                )}
              </div>
            ) : (
              <div className="cyber-card p-10 text-center">
                <p className="text-sm font-medium text-slate-200">
                  No generated Grad-CAM or SHAP explanations yet.
                </p>
                <p className="mt-2 text-xs text-slate-400">
                  {user
                    ? 'Run an image analysis with a trained model checkpoint in ml/weights/ to inspect live heatmaps and attributions here.'
                    : 'Sign in and run an image detection with a trained model checkpoint to inspect live heatmaps.'}
                </p>
                <Link
                  to={user ? '/detect/image' : '/login'}
                  className="mt-5 inline-flex rounded-xl bg-cyber-gradient px-5 py-2.5 text-xs font-semibold text-white"
                >
                  {user ? 'Go to Image Detection' : 'Sign In'}
                </Link>
              </div>
            )}
          </div>
        );
        return user ? <DashboardLayout>{content}</DashboardLayout> : content;
      })()}
    </div>
  );
}
