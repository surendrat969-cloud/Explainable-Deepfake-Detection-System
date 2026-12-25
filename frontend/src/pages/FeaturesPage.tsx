import { Link } from 'react-router-dom';
import { BarChart3, Eye, FileText, Image as ImageIcon, Lock, Server, Shield, Video } from 'lucide-react';

const ITEMS = [
  { icon: ImageIcon, title: 'Image Authenticity Analysis', desc: 'Supports JPG, JPEG, PNG, and WEBP with magic-byte verification, OpenCV face detection, and real PyTorch inference.' },
  { icon: Video, title: 'Video Frame-Level Pipeline', desc: 'MP4, MOV, and AVI uploads processed asynchronously via Celery & Redis (with background task fallback) and OpenCV sampling.' },
  { icon: Eye, title: 'Grad-CAM Interactive Viewer', desc: 'Side-by-side original and heatmap views, live opacity slider, target layer metadata, and PNG export.' },
  { icon: Shield, title: 'SHAP & ViT Attention', desc: 'Region-level contribution bars and plots showing evidence pushing toward authentic vs. manipulated classes.' },
  { icon: FileText, title: 'Forensic PDF Reports', desc: 'ReportLab generator bundling media hashes, verdicts, embedded heatmaps, frame tables, and limitations.' },
  { icon: BarChart3, title: 'User & Admin Analytics', desc: 'Recharts dashboards backed 100% by PostgreSQL/SQLAlchemy aggregations.' },
  { icon: Lock, title: 'Security & RBAC', desc: 'Argon2 password hashing, JWT access/refresh tokens, user isolation, audit logs, and security headers.' },
  { icon: Server, title: 'Production Ready', desc: 'Docker Compose stack, Nginx reverse proxy, Alembic migrations, Swagger docs, and GitHub Actions CI.' },
];

export function FeaturesPage() {
  return (
    <div className="mx-auto max-w-6xl px-6 py-14">
      <div className="mb-10 flex flex-wrap items-end justify-between gap-4">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-indigo-400">Platform Features</span>
          <h1 className="mt-2 text-4xl font-extrabold text-white">Built for Real Forensics &amp; Research</h1>
        </div>
        <Link to="/detect/image" className="rounded-xl bg-cyber-gradient px-5 py-2.5 text-sm font-semibold text-white">
          Try Image Detection
        </Link>
      </div>
      <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-4">
        {ITEMS.map((item) => (
          <div key={item.title} className="cyber-card p-5">
            <item.icon className="mb-3 h-6 w-6 text-indigo-400" />
            <h3 className="font-semibold text-white">{item.title}</h3>
            <p className="mt-2 text-xs leading-relaxed text-slate-400">{item.desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
