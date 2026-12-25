import { useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { AlertCircle, CheckCircle2, KeyRound } from 'lucide-react';
import { apiClient } from '../lib/api';

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [token, setToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [step, setStep] = useState<'request' | 'reset' | 'done'>('request');
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const requestReset = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await apiClient.post<{ message: string; dev_reset_token?: string }>(
        '/auth/forgot-password',
        { email }
      );
      setMessage(res.data.message);
      if (res.data.dev_reset_token) {
        setToken(res.data.dev_reset_token);
      }
      setStep('reset');
    } catch {
      setError('Could not request reset token.');
    } finally {
      setLoading(false);
    }
  };

  const submitNewPassword = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await apiClient.post<{ message: string }>('/auth/reset-password', {
        token,
        new_password: newPassword,
      });
      setMessage(res.data.message);
      setStep('done');
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        'Reset failed. Check token and password length (min 8 chars).';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-[75vh] items-center justify-center px-6 py-12">
      <div className="cyber-card w-full max-w-md p-8">
        <div className="mb-6 text-center">
          <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-500/20 text-indigo-400">
            <KeyRound className="h-6 w-6" />
          </div>
          <h1 className="text-2xl font-bold text-white">Reset Password</h1>
          <p className="mt-1 text-xs text-slate-400">
            Recover access using a single-use cryptographic reset token
          </p>
        </div>

        {error && (
          <div className="mb-4 flex items-center gap-2 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-200">
            <AlertCircle className="h-4 w-4 shrink-0 text-rose-400" /> {error}
          </div>
        )}
        {message && step !== 'request' && (
          <div className="mb-4 flex items-center gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3 text-xs text-emerald-200">
            <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" /> {message}
          </div>
        )}

        {step === 'request' && (
          <form onSubmit={requestReset} className="space-y-4">
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Account email address"
              className="w-full rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none focus:border-indigo-500"
            />
            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-xl bg-cyber-gradient py-2.5 text-sm font-semibold text-white"
            >
              {loading ? 'Generating token...' : 'Request Reset Token'}
            </button>
          </form>
        )}

        {step === 'reset' && (
          <form onSubmit={submitNewPassword} className="space-y-4">
            <div>
              <label className="mb-1 block text-xs text-slate-300">Reset Token (auto-filled in dev mode)</label>
              <input
                required
                value={token}
                onChange={(e) => setToken(e.target.value)}
                placeholder="Paste reset token"
                className="w-full rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 font-mono text-xs text-white outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs text-slate-300">New Password</label>
              <input
                type="password"
                required
                minLength={8}
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="Minimum 8 characters"
                className="w-full rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none focus:border-indigo-500"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-xl bg-cyber-gradient py-2.5 text-sm font-semibold text-white"
            >
              {loading ? 'Resetting...' : 'Set New Password'}
            </button>
          </form>
        )}

        {step === 'done' && (
          <Link
            to="/login"
            className="block w-full rounded-xl bg-cyber-gradient py-2.5 text-center text-sm font-semibold text-white"
          >
            Return to Login
          </Link>
        )}
      </div>
    </div>
  );
}
