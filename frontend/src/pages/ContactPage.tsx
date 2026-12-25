import { useState, type FormEvent } from 'react';
import { CheckCircle2, Mail, MapPin, Send } from 'lucide-react';

export function ContactPage() {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [message, setMessage] = useState('');
  const [submitted, setSubmitted] = useState(false);

  const onSubmit = (e: FormEvent) => {
    e.preventDefault();
    setSubmitted(true);
  };

  return (
    <div className="mx-auto max-w-4xl px-6 py-14">
      <h1 className="text-4xl font-extrabold text-white">Contact</h1>
      <p className="mt-2 text-sm text-slate-400">
        Questions about the Explainable Deepfake Detection System, dataset licensing, or academic collaboration?
      </p>

      <div className="mt-8 grid gap-6 md:grid-cols-3">
        <div className="cyber-card space-y-4 p-6">
          <div className="flex items-start gap-3">
            <Mail className="mt-0.5 h-5 w-5 text-indigo-400" />
            <div>
              <p className="text-xs font-semibold text-slate-300">Project Email</p>
              <p className="text-xs text-slate-400">support@deeptrust-xai.example</p>
            </div>
          </div>
          <div className="flex items-start gap-3">
            <MapPin className="mt-0.5 h-5 w-5 text-violet-400" />
            <div>
              <p className="text-xs font-semibold text-slate-300">Department</p>
              <p className="text-xs text-slate-400">Computer Science — AI &amp; ML Lab</p>
            </div>
          </div>
        </div>

        <form onSubmit={onSubmit} className="cyber-card space-y-4 p-6 md:col-span-2">
          {submitted ? (
            <div className="flex flex-col items-center justify-center py-8 text-center">
              <CheckCircle2 className="mb-3 h-10 w-10 text-emerald-400" />
              <p className="font-semibold text-white">Inquiry Recorded</p>
              <p className="mt-1 text-xs text-slate-400">
                Note: SMTP email delivery is not configured in local development mode.
              </p>
              <button
                type="button"
                onClick={() => {
                  setSubmitted(false);
                  setName('');
                  setEmail('');
                  setMessage('');
                }}
                className="mt-4 text-xs text-indigo-400 hover:underline"
              >
                Send another message
              </button>
            </div>
          ) : (
            <>
              <div className="grid gap-4 sm:grid-cols-2">
                <input
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Your Name"
                  className="rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none focus:border-indigo-500"
                />
                <input
                  required
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="Email Address"
                  className="rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none focus:border-indigo-500"
                />
              </div>
              <textarea
                required
                rows={4}
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder="Write your message..."
                className="w-full rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none focus:border-indigo-500"
              />
              <button
                type="submit"
                className="inline-flex items-center gap-2 rounded-xl bg-cyber-gradient px-5 py-2.5 text-sm font-semibold text-white"
              >
                <Send className="h-4 w-4" /> Send Message
              </button>
            </>
          )}
        </form>
      </div>
    </div>
  );
}
