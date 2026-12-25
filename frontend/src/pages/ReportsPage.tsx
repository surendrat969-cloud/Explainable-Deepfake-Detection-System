import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Download, FileText } from 'lucide-react';
import { DashboardLayout } from '../components/DashboardLayout';
import { apiClient, buildAuthMediaUrl } from '../lib/api';
import type { ReportItem } from '../types';

export function ReportsPage() {
  const [reports, setReports] = useState<ReportItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiClient
      .get<ReportItem[]>('/detections/reports/all')
      .then((res) => setReports(res.data))
      .finally(() => setLoading(false));
  }, []);

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="flex items-center gap-2.5 text-2xl font-bold text-white">
            <FileText className="h-6 w-6 text-cyan-400" /> Download Reports
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            All ReportLab PDF authenticity reports generated for your detections.
          </p>
        </div>

        <div className="cyber-card overflow-hidden">
          {loading ? (
            <p className="p-8 text-center text-sm text-slate-400">Loading reports...</p>
          ) : reports.length === 0 ? (
            <div className="p-10 text-center">
              <p className="text-sm text-slate-400">No PDF reports generated yet.</p>
              <Link
                to="/history"
                className="mt-4 inline-flex rounded-xl bg-cyber-gradient px-4 py-2 text-xs font-semibold text-white"
              >
                Open Detection History
              </Link>
            </div>
          ) : (
            <div className="divide-y divide-navy-800">
              {reports.map((r) => (
                <div
                  key={r.id}
                  className="flex flex-wrap items-center justify-between gap-3 px-6 py-4 hover:bg-navy-800/30"
                >
                  <div>
                    <p className="font-mono text-sm text-white">{r.report_filename}</p>
                    <p className="text-xs text-slate-400">
                      Detection{' '}
                      <Link to={`/results/${r.detection_id}`} className="text-indigo-400 hover:underline">
                        #{r.detection_id}
                      </Link>{' '}
                      &bull; {(r.file_size_bytes / 1024).toFixed(1)} KB &bull;{' '}
                      {new Date(r.generated_at).toLocaleString()}
                    </p>
                  </div>
                  <a
                    href={buildAuthMediaUrl(r.download_url)}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-2 rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-3.5 py-2 text-xs font-semibold text-indigo-200 hover:bg-indigo-500/25"
                  >
                    <Download className="h-3.5 w-3.5" /> Download PDF
                  </a>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
