import { useEffect, useState } from 'react';
import { BarChart3, CheckCircle2, Cpu } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { DashboardLayout } from '../components/DashboardLayout';
import { apiClient } from '../lib/api';
import type { ModelInfo } from '../types';

export function AdminModelsPage() {
  const [models, setModels] = useState<ModelInfo[]>([]);

  const load = async () => {
    const res = await apiClient.get<ModelInfo[]>('/admin/models');
    setModels(res.data);
  };

  useEffect(() => {
    load();
  }, []);

  const activate = async (id: number) => {
    await apiClient.patch(`/admin/models/${id}`, { is_active: true });
    load();
  };

  // Build comparison chart ONLY from models with real recorded metrics_json
  const evaluatedModels = models
    .filter((m) => m.metrics_json && typeof m.metrics_json === 'object')
    .map((m) => {
      const mj = m.metrics_json as Record<string, unknown>;
      return {
        name: m.name,
        accuracy: typeof mj.accuracy === 'number' ? Number((mj.accuracy * 100).toFixed(1)) : 0,
        precision: typeof mj.precision === 'number' ? Number((mj.precision * 100).toFixed(1)) : 0,
        recall: typeof mj.recall === 'number' ? Number((mj.recall * 100).toFixed(1)) : 0,
        f1_score: typeof mj.f1_score === 'number' ? Number((mj.f1_score * 100).toFixed(1)) : 0,
        roc_auc: typeof mj.roc_auc === 'number' ? Number((mj.roc_auc * 100).toFixed(1)) : 0,
      };
    });

  const bestModel =
    evaluatedModels.length > 0
      ? evaluatedModels.reduce((best, cur) => (cur.f1_score > best.f1_score ? cur : best))
      : null;

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-white">
            <Cpu className="h-6 w-6 text-violet-400" /> Model Management &amp; Comparison
          </h1>
          <p className="text-sm text-slate-400">
            Registry status synced directly with real PyTorch &amp; HuggingFace checkpoints in{' '}
            <code className="font-mono text-xs text-indigo-300">ml/weights/</code>.
          </p>
        </div>

        {/* Real Measured Evaluation Comparison Chart */}
        <div className="cyber-card space-y-4 p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="flex items-center gap-2 font-semibold text-white">
              <BarChart3 className="h-4 w-4 text-cyan-400" /> Model Evaluation Comparison (Real Test Metrics)
            </h2>
            {bestModel && (
              <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 font-mono text-[11px] text-emerald-300">
                Best F1: {bestModel.name} ({bestModel.f1_score}%)
              </span>
            )}
          </div>

          {evaluatedModels.length > 0 ? (
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={evaluatedModels}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1a274d" />
                  <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} />
                  <YAxis stroke="#94a3b8" fontSize={11} domain={[0, 100]} unit="%" />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0b1124',
                      borderColor: '#1a274d',
                      borderRadius: '12px',
                    }}
                  />
                  <Legend />
                  <Bar dataKey="accuracy" fill="#3b82f6" name="Accuracy %" />
                  <Bar dataKey="precision" fill="#6366f1" name="Precision %" />
                  <Bar dataKey="recall" fill="#8b5cf6" name="Recall %" />
                  <Bar dataKey="f1_score" fill="#10b981" name="F1 %" />
                  <Bar dataKey="roc_auc" fill="#06b6d4" name="ROC-AUC %" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="rounded-xl border border-navy-700 bg-navy-950/70 p-4 text-xs text-slate-400">
              No formal held-out test metrics recorded yet. Run{' '}
              <code className="font-mono text-indigo-300">
                python ml/training/evaluate.py --data-dir ml/data/processed/test
              </code>{' '}
              on a licensed dataset to generate real Accuracy, Precision, Recall, F1, ROC-AUC, and
              confusion matrices. Metrics are never invented.
            </p>
          )}
        </div>

        <div className="grid gap-5">
          {models.map((m) => {
            const cm = (m.metrics_json as { confusion_matrix?: number[][] } | null)?.confusion_matrix;
            return (
              <div key={m.id} className="cyber-card space-y-3 p-6">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <h2 className="text-lg font-bold text-white">{m.architecture}</h2>
                      <span className="font-mono text-xs text-slate-400">v{m.version}</span>
                      {m.is_active && (
                        <span className="inline-flex items-center gap-1 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 text-[10px] font-semibold text-emerald-300">
                          <CheckCircle2 className="h-3 w-3" /> Active Default
                        </span>
                      )}
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-[10px] font-semibold uppercase ${
                          m.training_status === 'trained'
                            ? 'bg-emerald-500/15 text-emerald-300'
                            : 'bg-amber-500/15 text-amber-300'
                        }`}
                      >
                        {m.training_status.replace('_', ' ')}
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-slate-400">{m.description}</p>
                  </div>
                  {!m.is_active && (
                    <button
                      onClick={() => activate(m.id)}
                      className="rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-3.5 py-1.5 text-xs font-semibold text-indigo-200 hover:bg-indigo-500/25"
                    >
                      Set Active
                    </button>
                  )}
                </div>

                <div className="flex flex-wrap gap-2 font-mono text-[11px] text-slate-300">
                  <span className="rounded-lg bg-navy-950 px-2.5 py-1">Grad-CAM: {m.supports_gradcam ? 'Yes' : 'No'}</span>
                  <span className="rounded-lg bg-navy-950 px-2.5 py-1">SHAP: {m.supports_shap ? 'Yes' : 'No'}</span>
                  <span className="rounded-lg bg-navy-950 px-2.5 py-1">ViT Attention: {m.supports_attention ? 'Yes' : 'No'}</span>
                  <span className="rounded-lg bg-navy-950 px-2.5 py-1">Checkpoint: {m.weights_path || 'None yet'}</span>
                </div>

                {Array.isArray(cm) && cm.length === 2 && (
                  <div className="pt-2">
                    <p className="mb-2 text-xs font-semibold text-slate-300">Confusion Matrix</p>
                    <div className="grid max-w-xs grid-cols-3 gap-1 text-center font-mono text-[11px]">
                      <div />
                      <div className="text-slate-400">Pred Real</div>
                      <div className="text-slate-400">Pred Fake</div>
                      <div className="text-slate-400">True Real</div>
                      <div className="rounded bg-emerald-500/15 py-2 text-emerald-300">{cm[0][0]}</div>
                      <div className="rounded bg-rose-500/15 py-2 text-rose-300">{cm[0][1]}</div>
                      <div className="text-slate-400">True Fake</div>
                      <div className="rounded bg-amber-500/15 py-2 text-amber-300">{cm[1][0]}</div>
                      <div className="rounded bg-emerald-500/15 py-2 text-emerald-300">{cm[1][1]}</div>
                    </div>
                  </div>
                )}

                {m.metrics_json && (
                  <pre className="overflow-x-auto rounded-xl bg-navy-950 p-3 font-mono text-[11px] text-cyan-300">
                    {JSON.stringify(m.metrics_json, null, 2)}
                  </pre>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </DashboardLayout>
  );
}
