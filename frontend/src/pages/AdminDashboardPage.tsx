import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertTriangle, BarChart3, Cpu, FileText, Image as ImageIcon, Shield, Users, Video } from 'lucide-react';
import { DashboardLayout } from '../components/DashboardLayout';
import { apiClient } from '../lib/api';
import type { AdminAnalytics } from '../types';

export function AdminDashboardPage() {
  const [data, setData] = useState<AdminAnalytics | null>(null);

  useEffect(() => {
    apiClient.get<AdminAnalytics>('/admin/analytics').then((res) => setData(res.data));
  }, []);

  const kpis = [
    { label: 'Total Users', value: data?.total_users ?? 0, icon: Users, color: 'text-indigo-400' },
    { label: 'Active Users', value: data?.active_users ?? 0, icon: Shield, color: 'text-emerald-400' },
    { label: 'Image Analyses', value: data?.total_image_analyses ?? 0, icon: ImageIcon, color: 'text-blue-400' },
    { label: 'Video Analyses', value: data?.total_video_analyses ?? 0, icon: Video, color: 'text-violet-400' },
    { label: 'Processing Failures', value: data?.processing_failures ?? 0, icon: AlertTriangle, color: 'text-rose-400' },
    { label: 'PDF Reports', value: data?.total_reports ?? 0, icon: FileText, color: 'text-cyan-400' },
  ];

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-white">Admin Dashboard</h1>
            <p className="text-sm text-slate-400">System-wide database metrics &amp; operational health.</p>
          </div>
          <div className="flex gap-2">
            <Link to="/admin/users" className="rounded-xl border border-navy-700 bg-navy-900 px-3.5 py-2 text-xs text-slate-200 hover:border-indigo-500">
              Manage Users
            </Link>
            <Link to="/admin/models" className="rounded-xl border border-navy-700 bg-navy-900 px-3.5 py-2 text-xs text-slate-200 hover:border-violet-500">
              Manage Models
            </Link>
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {kpis.map((k) => (
            <div key={k.label} className="cyber-card flex items-center justify-between p-5">
              <div>
                <p className="text-xs text-slate-400">{k.label}</p>
                <p className="mt-1 font-mono text-2xl font-bold text-white">{k.value}</p>
              </div>
              <k.icon className={`h-7 w-7 ${k.color}`} />
            </div>
          ))}
        </div>

        <div className="grid gap-5 md:grid-cols-2">
          <div className="cyber-card p-6">
            <h2 className="mb-3 flex items-center gap-2 font-semibold text-white">
              <Cpu className="h-4 w-4 text-violet-400" /> Usage by Model
            </h2>
            {data?.model_breakdown.length ? (
              <div className="space-y-2">
                {data.model_breakdown.map((m) => (
                  <div key={m.model} className="flex items-center justify-between rounded-xl bg-navy-950 px-4 py-2.5 text-xs">
                    <span className="font-mono text-slate-200">{m.model}</span>
                    <span className="font-mono font-bold text-indigo-400">{m.count}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-slate-500">No detections recorded yet.</p>
            )}
          </div>

          <div className="cyber-card p-6">
            <h2 className="mb-3 flex items-center gap-2 font-semibold text-white">
              <BarChart3 className="h-4 w-4 text-rose-400" /> Recent Processing Failures
            </h2>
            {data?.recent_failures.length ? (
              <div className="space-y-2">
                {data.recent_failures.map((f) => (
                  <div key={f.id} className="rounded-xl border border-rose-500/20 bg-rose-500/5 p-3 text-xs">
                    <p className="font-mono text-rose-300">#{f.id} ({f.media_type} / {f.model_name})</p>
                    <p className="mt-0.5 text-slate-400">{f.error_message}</p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-emerald-400">No processing failures recorded.</p>
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
