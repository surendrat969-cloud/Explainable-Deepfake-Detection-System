import { useEffect, useState } from 'react';
import { CheckCircle2, Cpu } from 'lucide-react';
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

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-white">
            <Cpu className="h-6 w-6 text-violet-400" /> Model Management
          </h1>
          <p className="text-sm text-slate-400">
            Registry status synced directly with actual PyTorch checkpoints in <code className="font-mono text-xs text-indigo-300">ml/weights/</code>.
          </p>
        </div>

        <div className="grid gap-5">
          {models.map((m) => (
            <div key={m.id} className="cyber-card space-y-3 p-6">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <div className="flex items-center gap-2">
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

              <div className="flex flex-wrap gap-2 text-[11px] font-mono text-slate-300">
                <span className="rounded-lg bg-navy-950 px-2.5 py-1">Grad-CAM: {m.supports_gradcam ? 'Yes' : 'No'}</span>
                <span className="rounded-lg bg-navy-950 px-2.5 py-1">SHAP: {m.supports_shap ? 'Yes' : 'No'}</span>
                <span className="rounded-lg bg-navy-950 px-2.5 py-1">ViT Attention: {m.supports_attention ? 'Yes' : 'No'}</span>
                <span className="rounded-lg bg-navy-950 px-2.5 py-1">Checkpoint: {m.weights_path || 'None yet'}</span>
              </div>

              {m.metrics_json && (
                <pre className="overflow-x-auto rounded-xl bg-navy-950 p-3 font-mono text-[11px] text-cyan-300">
                  {JSON.stringify(m.metrics_json, null, 2)}
                </pre>
              )}
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}
