import { Link } from 'react-router-dom';
import { ShieldCheck } from 'lucide-react';
import { API_BASE_URL } from '../lib/api';

const DOCS_URL = `${API_BASE_URL.replace(/\/api\/v1\/?$/, '')}/docs`;

export function Footer() {
  return (
    <footer className="border-t border-navy-700/70 bg-navy-950/80">
      <div className="mx-auto grid max-w-7xl gap-8 px-6 py-10 md:grid-cols-4">
        <div className="md:col-span-2">
          <div className="mb-3 flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-cyber-gradient">
              <ShieldCheck className="h-4 w-4 text-white" />
            </div>
            <span className="font-bold text-white">Explainable Deepfake Detection System</span>
          </div>
          <p className="max-w-md text-xs leading-relaxed text-slate-400">
            AI cybersecurity platform built with PyTorch, EfficientNet-B0, Baseline CNN, Vision
            Transformer experiments, Grad-CAM, SHAP, OpenCV, FastAPI, and React. Visual
            explanations represent model attention rather than absolute forensic proof.
          </p>
        </div>

        <div>
          <h4 className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-300">
            Platform
          </h4>
          <ul className="space-y-2 text-xs text-slate-400">
            <li><Link to="/detect/image" className="hover:text-indigo-400">Image Detection</Link></li>
            <li><Link to="/detect/video" className="hover:text-indigo-400">Video Detection</Link></li>
            <li><Link to="/explainable-ai" className="hover:text-indigo-400">Explainable AI</Link></li>
            <li><Link to="/features" className="hover:text-indigo-400">Features</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-300">
            Project & Legal
          </h4>
          <ul className="space-y-2 text-xs text-slate-400">
            <li><Link to="/about" className="hover:text-indigo-400">About Project</Link></li>
            <li><Link to="/contact" className="hover:text-indigo-400">Contact</Link></li>
            <li><Link to="/privacy" className="hover:text-indigo-400">Privacy Policy</Link></li>
            <li><a href={DOCS_URL} target="_blank" rel="noreferrer" className="hover:text-indigo-400">API Docs (Swagger)</a></li>
          </ul>
        </div>
      </div>
      <div className="border-t border-navy-800 py-4 text-center text-xs text-slate-500">
        &copy; {new Date().getFullYear()} Explainable Deepfake Detection System &mdash; B.Tech AI &amp; ML Major Project
      </div>
    </footer>
  );
}
