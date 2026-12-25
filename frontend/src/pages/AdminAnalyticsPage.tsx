import { useEffect, useState } from 'react';
import { BarChart3, ShieldAlert } from 'lucide-react';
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
import type { AdminAnalytics, AuditLogItem } from '../types';

export function AdminAnalyticsPage() {
  const [analytics, setAnalytics] = useState<AdminAnalytics | null>(null);
  const [logs, setLogs] = useState<AuditLogItem[]>([]);

  useEffect(() => {
    Promise.all([
      apiClient.get<AdminAnalytics>('/admin/analytics'),
      apiClient.get<AuditLogItem[]>('/admin/audit-logs?limit=50'),
    ]).then(([aRes, lRes]) => {
      setAnalytics(aRes.data);
      setLogs(lRes.data);
    });
  }, []);

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-white">
            <BarChart3 className="h-6 w-6 text-cyan-400" /> Analytics &amp; Audit Logs
          </h1>
          <p className="text-sm text-slate-400">Live platform trends and security event logs.</p>
        </div>

        <div className="cyber-card p-6">
          <h2 className="mb-4 font-semibold text-white">Monthly System Activity</h2>
          {analytics?.monthly_trends.length ? (
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics.monthly_trends}>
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
                  <Bar dataKey="total" fill="#6366f1" name="Total" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="authentic" fill="#10b981" name="Authentic" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="manipulated" fill="#f43f5e" name="Manipulated" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="failed" fill="#f59e0b" name="Failed" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="py-10 text-center text-sm text-slate-500">No analytics data recorded yet.</p>
          )}
        </div>

        <div className="cyber-card overflow-hidden">
          <div className="flex items-center gap-2 border-b border-navy-700 px-6 py-4">
            <ShieldAlert className="h-4 w-4 text-violet-400" />
            <h2 className="font-semibold text-white">Audit Logs (Latest 50)</h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-navy-950/70 text-slate-400">
                <tr>
                  <th className="px-5 py-3">Time</th>
                  <th className="px-5 py-3">Actor</th>
                  <th className="px-5 py-3">Action</th>
                  <th className="px-5 py-3">Resource</th>
                  <th className="px-5 py-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-navy-800">
                {logs.map((l) => (
                  <tr key={l.id} className="hover:bg-navy-800/30">
                    <td className="px-5 py-2.5 font-mono text-slate-400">
                      {new Date(l.created_at).toLocaleString()}
                    </td>
                    <td className="px-5 py-2.5 text-slate-200">{l.actor_email || 'anonymous'}</td>
                    <td className="px-5 py-2.5 font-mono text-indigo-300">{l.action}</td>
                    <td className="px-5 py-2.5 text-slate-400">
                      {l.resource_type ? `${l.resource_type}#${l.resource_id}` : '—'}
                    </td>
                    <td className="px-5 py-2.5 font-mono text-slate-300">{l.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
