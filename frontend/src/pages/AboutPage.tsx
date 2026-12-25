import { BookOpen, Cpu, Eye, ShieldCheck } from 'lucide-react';

export function AboutPage() {
  return (
    <div className="mx-auto max-w-5xl space-y-8 px-6 py-14">
      <div>
        <span className="text-xs font-semibold uppercase tracking-wider text-indigo-400">About Project</span>
        <h1 className="mt-2 text-4xl font-extrabold text-white">
          Explainable Deepfake Detection System
        </h1>
        <p className="mt-3 text-slate-400">
          Designed as a B.Tech Computer Science (AI &amp; ML) final-year major project combining
          deep learning, Explainable AI, secure web engineering, and forensic reporting.
        </p>
      </div>

      <div className="grid gap-5 md:grid-cols-2">
        <div className="cyber-card p-6">
          <BookOpen className="mb-3 h-6 w-6 text-indigo-400" />
          <h2 className="text-lg font-semibold text-white">Problem Statement</h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-400">
            Most deepfake detectors operate as black boxes outputting a bare probability. Users need
            interpretable visual and statistical explanations showing which facial or spatial regions
            drove the prediction, plus honest reporting of uncertainty and limitations.
          </p>
        </div>
        <div className="cyber-card p-6">
          <Cpu className="mb-3 h-6 w-6 text-violet-400" />
          <h2 className="text-lg font-semibold text-white">Model Architectures</h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-400">
            Supports comparative training and evaluation across a custom 4-block Baseline CNN,
            transfer-learning EfficientNet-B0 (primary), and Vision Transformer
            (<code className="font-mono text-xs text-indigo-300">vit_small_patch16_224</code>)
            trained on licensed public datasets such as FaceForensics++ or DFDC.
          </p>
        </div>
        <div className="cyber-card p-6">
          <Eye className="mb-3 h-6 w-6 text-cyan-400" />
          <h2 className="text-lg font-semibold text-white">Explainability Suite</h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-400">
            Integrates real PyTorch Grad-CAM hooks for convolutional layers, SHAP Partition
            explainer superpixel attributions, and Vision Transformer Attention Rollout maps.
          </p>
        </div>
        <div className="cyber-card p-6">
          <ShieldCheck className="mb-3 h-6 w-6 text-emerald-400" />
          <h2 className="text-lg font-semibold text-white">Zero-Fabrication Guarantee</h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-400">
            If trained checkpoints are missing for a model, the backend explicitly reports{' '}
            <code className="font-mono text-xs text-amber-300">model_not_trained</code> instead of
            returning synthetic scores. All dashboard metrics reflect live database records.
          </p>
        </div>
      </div>
    </div>
  );
}
