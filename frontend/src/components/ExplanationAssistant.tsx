import { useState, type FormEvent } from 'react';
import { Bot, Info, Loader2, Send, Sparkles } from 'lucide-react';
import { apiClient } from '../lib/api';
import type { AssistantReply } from '../types';

interface ChatMessage {
  role: 'user' | 'assistant';
  text: string;
  disclaimer?: string;
}

const SUGGESTED_QUESTIONS = [
  'Why did the model give this result?',
  'Explain the Grad-CAM / attention heatmap simply.',
  'What does the confidence score mean?',
  'What does EXIF metadata say?',
  'Explain the ELA & forensic signals.',
  'Explain the SHAP feature contributions.',
];

export function ExplanationAssistant({ detectionId }: { detectionId: number }) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const ask = async (questionText: string) => {
    const trimmed = questionText.trim();
    if (!trimmed || loading) return;
    setError(null);
    setMessages((prev) => [...prev, { role: 'user', text: trimmed }]);
    setInput('');
    setLoading(true);
    try {
      const res = await apiClient.post<AssistantReply>(
        `/detections/${detectionId}/assistant`,
        { question: trimmed }
      );
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: res.data.answer,
          disclaimer: res.data.disclaimer,
        },
      ]);
    } catch {
      setError('Could not retrieve explanation from the assistant endpoint.');
    } finally {
      setLoading(false);
    }
  };

  const onSubmit = (e: FormEvent) => {
    e.preventDefault();
    ask(input);
  };

  return (
    <div className="cyber-card space-y-4 p-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="flex items-center gap-2 text-lg font-semibold text-white">
            <Bot className="h-5 w-5 text-indigo-400" />
            AI Explanation Assistant
          </h3>
          <p className="text-xs text-slate-400">
            Ask questions grounded strictly in this analysis&apos;s stored model outputs, metadata, and forensic signals
          </p>
        </div>
        <span className="inline-flex items-center gap-1 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-2.5 py-1 text-[10px] font-medium text-indigo-300">
          <Sparkles className="h-3 w-3" /> Grounded on DB Record
        </span>
      </div>

      {/* Quick Prompts */}
      <div className="flex flex-wrap gap-2">
        {SUGGESTED_QUESTIONS.map((q) => (
          <button
            key={q}
            type="button"
            disabled={loading}
            onClick={() => ask(q)}
            className="rounded-full border border-navy-700 bg-navy-950 px-3 py-1 text-[11px] text-slate-300 transition hover:border-indigo-500/50 hover:text-white disabled:opacity-50"
          >
            {q}
          </button>
        ))}
      </div>

      {/* Transcript */}
      {messages.length > 0 && (
        <div className="max-h-80 space-y-3 overflow-y-auto rounded-xl border border-navy-700 bg-navy-950/70 p-4">
          {messages.map((m, idx) => (
            <div
              key={idx}
              className={`rounded-xl p-3 text-xs leading-relaxed ${
                m.role === 'user'
                  ? 'ml-auto max-w-[85%] bg-indigo-600/30 text-indigo-100 border border-indigo-500/30'
                  : 'mr-auto max-w-[92%] bg-navy-900 text-slate-200 border border-navy-700'
              }`}
            >
              <p className="mb-1 text-[10px] font-semibold uppercase tracking-wider text-slate-400">
                {m.role === 'user' ? 'You' : 'Assistant Explanation (Derived from Model Findings)'}
              </p>
              <p>{m.text}</p>
              {m.disclaimer && (
                <p className="mt-2 border-t border-navy-700 pt-1.5 text-[10px] italic text-amber-200/80">
                  {m.disclaimer}
                </p>
              )}
            </div>
          ))}
          {loading && (
            <div className="flex items-center gap-2 text-xs text-slate-400">
              <Loader2 className="h-3.5 w-3.5 animate-spin text-indigo-400" />
              Reading stored model findings...
            </div>
          )}
        </div>
      )}

      {error && <p className="text-xs text-rose-400">{error}</p>}

      <form onSubmit={onSubmit} className="flex gap-2">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about confidence, Grad-CAM, SHAP, EXIF, or limitations..."
          className="flex-1 rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none focus:border-indigo-500"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="inline-flex items-center gap-1.5 rounded-xl bg-cyber-gradient px-4 py-2.5 text-xs font-semibold text-white disabled:opacity-50"
        >
          <Send className="h-3.5 w-3.5" /> Ask
        </button>
      </form>

      <div className="flex items-start gap-2 text-[11px] text-slate-500">
        <Info className="mt-0.5 h-3.5 w-3.5 shrink-0 text-cyan-400" />
        <p>
          Responses distinguish recorded model findings from explanatory text and never invent
          evidence or claim certainty.
        </p>
      </div>
    </div>
  );
}
