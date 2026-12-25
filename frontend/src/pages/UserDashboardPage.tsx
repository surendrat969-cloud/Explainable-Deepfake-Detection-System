import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  CheckCircle2,
  FileText,
  Image as ImageIcon,
  ShieldAlert,
  ShieldCheck,
  Video,
} from 'lucide-react';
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
import { StatusBadge } from '../components/StatusBadge';
import { apiClient } from '../lib/api';
import type { UserDashboardStats } from '../types';

export function UserDashboardPage() {
  const [stats, setStats] = useState<UserDashboardStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiClient
      .get<UserDashboardStats>('/dashboard/user-stats')
      .then((res) => setStats(res.data))
      .finally(() => setLoading(false));
  }, []);

  const cards = [
    { label: 'Total Analyses', value: stats?.total_analyses ?? 0, icon: ShieldCheck, color: 'text-indigo-400' },
    { label: 'Image Analyses', value: stats?.image_analyses ?? 0, icon: ImageIcon, color: 'text-blue-400' },
    { label: 'Video Analyses', value: stats?.video_analyses ?? 0, icon: Video, color: 'text-violet-400' },
    { label: 'Authentic', value: stats?.authentic_predictions ?? 0, icon: CheckCircle2, color: 'text-emerald-400' },
    { label: 'Manipulated', value: stats?.manipulated_predictions ?? 0, icon: ShieldAlert, color: 'text-rose-400' },
    { label: 'PDF Reports', value: stats?.total_reports ?? 0, icon: FileText, color: 'text-cyan-400' },
  ];

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-white">User Dashboard</h1>
            <p className="text-sm text-slate-400">Live statistics pulled from your database records.</p>
          </div>
          <div className="flex gap-2">
            <Link
              to="/detect/image"
              className="rounded-xl bg-cyber-gradient px-4 py-2 text-xs font-semibold text-white"
            >
              + Detect Image
            </Link>
            <Link
              to="/detect/video"
              className="rounded-xl border border-navy-700 bg-navy-900 px-4 py-2 text-xs font-semibold text-slate-200 hover:border-violet-500/50"
            >
              + Detect Video
            </Link>
          </div>
        </div>

        {loading ? (
          <p className="text-sm text-slate-400">Loading dashboard metrics...</p>
        ) : (
          <>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {cards.map((c) => (
                <div key={c.label} className="cyber-card flex items-center justify-between p-5">
                  <div>
                    <p className="text-xs text-slate-400">{c.label}</p>
                    <p className="mt-1 font-mono text-2xl font-bold text-white">{c.value}</p>
                  </div>
                  <c.icon className={`h-7 w-7 ${c.color}`} />
                </div>
              ))}
            </div>

            <div className="cyber-card p-6">
              <h2 className="mb-4 text-lg font-semibold text-white">Monthly Analysis Trend</h2>
              {stats?.monthly_trends.length ? (
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={stats.monthly_trends}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#1a274d" />
                      <XAxis dataKey="month" stroke="#94a3b8" fontSize={12} />
                      <YAxis stroke="#94a3b8" fontSize={12} allowDecimals={false} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: '#0b1124',
                          borderColor: '#1a274d',
                          borderRadius: '12px',
                        }}
                      />
                      <Legend />
                      <Bar dataKey="authentic" fill="#10b981" name="Authentic" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="manipulated" fill="#f43f5e" name="Manipulated" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="other" fill="#6366f1" name="Pending / Untrained" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <p className="py-12 text-center text-sm text-slate-500">
                  No analyses yet. Upload an image or video to populate charts.
                </p>
              )}
            </div>

            <div className="cyber-card overflow-hidden">
              <div className="flex items-center justify-between border-b border-navy-700 px-6 py-4">
                <h2 className="font-semibold text-white">Recent Activity</h2>
                <Link to="/history" className="text-xs text-indigo-400 hover:underline">
                  View all &rarr;
                </Link>
              </div>
              {stats?.recent_activity.length ? (
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-navy-950/60 text-slate-400">
                      <tr>
                        <th className="px-6 py-3">File</th>
                        <th className="px-6 py-3">Type</th>
                        <th className="px-6 py-3">Status / Verdict</th>
                        <th className="px-6 py-3">Confidence</th>
                        <th className="px-6 py-3">Date</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-navy-800">
                      {stats.recent_activity.map((item) => (
                        <tr key={item.id} className="hover:bg-navy-800/40">
                          <td className="px-6 py-3 font-medium text-white">
                            <Link to={`/results/${item.id}`} className="hover:text-indigo-400">
                              {item.original_filename}
                            </Link>
                          </td>
                          <td className="px-6 py-3 uppercase text-slate-400">{item.media_type}</td>
                          <td className="px-6 py-3">
                            <StatusBadge
                              status={item.status}
                              predictionLabel={item.prediction_label}
                            />
                          </td>
                          <td className="px-6 py-3 font-mono text-slate-300">
                            {item.confidence_score !== null
                              ? `${(item.confidence_score * 100).toFixed(1)}%`
                              : '—'}
                          </td>
                          <td className="px-6 py-3 text-slate-400">
                            {new Date(item.created_at).toLocaleDateString()}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p className="p-8 text-center text-sm text-slate-500">No recent activity yet.</p>
              )}
            </div>
          </>
        )}
      </div>
    </DashboardLayout>
  );
}
