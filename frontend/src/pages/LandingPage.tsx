import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BrainCircuit,
  Cpu,
  Database,
  Eye,
  FileText,
  Image as ImageIcon,
  Lock,
  ShieldAlert,
  ShieldCheck,
  Video,
} from 'lucide-react';
import { apiClient } from '../lib/api';
import type { PublicStats } from '../types';

export function LandingPage() {
  const [stats, setStats] = useState<PublicStats | null>(null);

  useEffect(() => {
    apiClient
      .get<PublicStats>('/dashboard/public-stats')
      .then((res) => setStats(res.data))
      .catch(() => setStats(null));
  }, []);

  const features = [
    {
      icon: ImageIcon,
      title: 'Image Deepfake Detection',
      desc: 'Validate JPG, PNG, and WEBP images via magic bytes, detect faces with OpenCV, and run PyTorch inference.',
    },
    {
      icon: Video,
      title: 'Video Frame Analysis',
      desc: 'Extract frames from MP4, MOV, and AVI uploads at configurable intervals with async Celery/Redis processing.',
    },
    {
      icon: Eye,
      title: 'Grad-CAM Heatmaps',
      desc: 'Inspect class-discriminative regions side by side with interactive opacity controls and downloadable overlays.',
    },
    {
      icon: BrainCircuit,
      title: 'SHAP Feature Attribution',
      desc: 'Quantify positive and negative spatial region contributions pushing predictions toward authentic or manipulated.',
    },
    {
      icon: FileText,
      title: 'Downloadable PDF Reports',
      desc: 'Export ReportLab forensic reports containing confidence scores, visual heatmaps, frame tables, and caveats.',
    },
    {
      icon: Lock,
      title: 'Role-Based Security',
      desc: 'Argon2 password hashing, JWT refresh authentication, strict owner isolation, audit logging, and admin RBAC.',
    },
  ];

  const steps = [
    { num: '01', title: 'Upload Media', desc: 'Secure drag-and-drop with file signature verification and SHA-256 hashing.' },
    { num: '02', title: 'Preprocess & Extract', desc: 'OpenCV detects faces in images and samples frames from video timelines.' },
    { num: '03', title: 'PyTorch Inference', desc: 'Run Baseline CNN, EfficientNet-B0, or Vision Transformer checkpoints.' },
    { num: '04', title: 'Explain & Report', desc: 'Explore Grad-CAM, SHAP, and attention maps, then export a PDF report.' },
  ];

  const stack = ['React + TypeScript', 'Vite + Tailwind', 'FastAPI + SQLAlchemy', 'PostgreSQL + Redis', 'Celery', 'PyTorch + timm', 'EfficientNet-B0 & ViT', 'OpenCV', 'Grad-CAM & SHAP', 'ReportLab', 'Docker + CI'];

  return (
    <div className="bg-obsidian bg-grid-pattern bg-grid-sm">
      {/* Hero */}
      <section className="relative overflow-hidden border-b border-navy-800/80">
        <div className="pointer-events-none absolute -top-40 left-1/2 h-[500px] w-[900px] -translate-x-1/2 rounded-full bg-gradient-to-r from-blue-600/20 via-indigo-600/20 to-violet-600/20 blur-3xl" />
        <div className="relative mx-auto max-w-7xl px-6 py-24 text-center sm:py-28">
          <span className="mb-6 inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-4 py-1.5 text-xs font-medium text-indigo-300">
            <ShieldCheck className="h-3.5 w-3.5" /> Explainable AI Media Forensics Platform
          </span>
          <h1 className="mx-auto max-w-4xl text-4xl font-extrabold tracking-tight text-white sm:text-6xl">
            Detect Deepfakes.{' '}
            <span className="gradient-text">Understand the Truth.</span>
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-base leading-relaxed text-slate-400 sm:text-lg">
            Detect AI-generated and manipulated images and videos with PyTorch deep learning models,
            then inspect <span className="text-slate-200">why</span> the model decided using
            Grad-CAM, SHAP, and Vision Transformer attention visualization.
          </p>
          <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
            <Link
              to="/detect/image"
              className="inline-flex items-center gap-2 rounded-xl bg-cyber-gradient px-6 py-3.5 text-sm font-semibold text-white shadow-xl shadow-indigo-500/25 transition hover:opacity-95"
            >
              Start Detection <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              to="/detect/video"
              className="inline-flex items-center gap-2 rounded-xl border border-navy-700 bg-navy-900/90 px-6 py-3.5 text-sm font-semibold text-slate-200 transition hover:border-indigo-500/50 hover:text-white"
            >
              <Video className="h-4 w-4 text-violet-400" /> Analyze Video
            </Link>
            <Link
              to="/explainable-ai"
              className="inline-flex items-center gap-2 rounded-xl border border-navy-700/80 bg-transparent px-6 py-3.5 text-sm font-medium text-slate-300 transition hover:border-slate-500 hover:text-white"
            >
              <Eye className="h-4 w-4 text-cyan-400" /> Explore XAI
            </Link>
          </div>
        </div>
      </section>

      {/* Live System Statistics from DB */}
      <section className="mx-auto max-w-7xl px-6 py-12">
        <div className="mb-4 flex items-center justify-between">
          <p className="text-xs font-semibold uppercase tracking-wider text-indigo-400">
            Live Database Metrics
          </p>
          <p className="text-[11px] text-slate-500">Queried directly from backend database</p>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            { label: 'Registered Users', value: stats?.total_registered_users ?? '—', icon: Database },
            { label: 'Completed Analyses', value: stats?.total_analyses_completed ?? '—', icon: ShieldCheck },
            { label: 'Media Uploaded (Img / Vid)', value: stats ? `${stats.total_images_uploaded} / ${stats.total_videos_uploaded}` : '—', icon: ImageIcon },
            { label: 'Models (Trained / Total)', value: stats ? `${stats.models_trained} / ${stats.models_registered}` : '—', icon: Cpu },
          ].map((item) => (
            <div key={item.label} className="cyber-card flex items-center justify-between p-5">
              <div>
                <p className="text-xs text-slate-400">{item.label}</p>
                <p className="mt-1 font-mono text-2xl font-bold text-white">{item.value}</p>
              </div>
              <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-500/10 text-indigo-400">
                <item.icon className="h-5 w-5" />
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section className="mx-auto max-w-7xl px-6 py-14">
        <div className="mb-10 max-w-2xl">
          <h2 className="text-3xl font-bold text-white">Key Capabilities</h2>
          <p className="mt-2 text-sm text-slate-400">
            Built as a complete full-stack AI cybersecurity system with real APIs, relational storage,
            and transparent model reporting.
          </p>
        </div>
        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {features.map((f) => (
            <div
              key={f.title}
              className="cyber-card group p-6 transition hover:-translate-y-0.5 hover:border-indigo-500/40"
            >
              <div className="mb-4 inline-flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500/20 to-violet-500/20 text-indigo-300 ring-1 ring-indigo-500/30">
                <f.icon className="h-5 w-5" />
              </div>
              <h3 className="text-lg font-semibold text-white">{f.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-400">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section className="border-y border-navy-800/80 bg-navy-950/60 py-16">
        <div className="mx-auto max-w-7xl px-6">
          <h2 className="mb-10 text-center text-3xl font-bold text-white">How the System Works</h2>
          <div className="grid gap-5 md:grid-cols-4">
            {steps.map((s) => (
              <div key={s.num} className="cyber-card p-5">
                <span className="font-mono text-xs font-bold text-violet-400">STEP {s.num}</span>
                <h3 className="mt-2 text-base font-semibold text-white">{s.title}</h3>
                <p className="mt-1.5 text-xs leading-relaxed text-slate-400">{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Awareness + XAI Caveat */}
      <section className="mx-auto max-w-7xl px-6 py-16">
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="cyber-card p-8">
            <div className="mb-3 inline-flex items-center gap-2 rounded-lg bg-rose-500/10 px-3 py-1 text-xs font-medium text-rose-300">
              <ShieldAlert className="h-4 w-4" /> Deepfake Awareness
            </div>
            <h3 className="text-2xl font-bold text-white">Why Synthetic Media Verification Matters</h3>
            <p className="mt-3 text-sm leading-relaxed text-slate-400">
              Modern generative models produce highly realistic faces, voices, and video clips that
              challenge human perception. Transparent detection tools help researchers, journalists,
              and everyday users evaluate media critically rather than blindly trusting a single score.
            </p>
          </div>
          <div className="cyber-card p-8">
            <div className="mb-3 inline-flex items-center gap-2 rounded-lg bg-cyan-500/10 px-3 py-1 text-xs font-medium text-cyan-300">
              <Eye className="h-4 w-4" /> Scientific Integrity
            </div>
            <h3 className="text-2xl font-bold text-white">Explainability ≠ Absolute Proof</h3>
            <p className="mt-3 text-sm leading-relaxed text-slate-400">
              Grad-CAM heatmaps, SHAP attributions, and ViT attention maps highlight regions that
              influenced a neural network&apos;s output. They must always be interpreted alongside human
              review, metadata checks, and model limitations.
            </p>
          </div>
        </div>
      </section>

      {/* Tech Stack */}
      <section className="mx-auto max-w-7xl px-6 pb-20 text-center">
        <h2 className="mb-6 text-xl font-semibold text-white">Core Technology Stack</h2>
        <div className="flex flex-wrap justify-center gap-2.5">
          {stack.map((t) => (
            <span
              key={t}
              className="rounded-full border border-navy-700 bg-navy-900/80 px-4 py-1.5 font-mono text-xs text-slate-300"
            >
              {t}
            </span>
          ))}
        </div>
      </section>
    </div>
  );
}
