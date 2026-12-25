import { useState, type FormEvent } from 'react';
import { CheckCircle2, Key, Save, Shield, Trash2, User as UserIcon } from 'lucide-react';
import { DashboardLayout } from '../components/DashboardLayout';
import { useAuth } from '../context/AuthContext';
import { apiClient } from '../lib/api';

export function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [organization, setOrganization] = useState(user?.organization || '');
  const [bio, setBio] = useState(user?.bio || '');
  const [profileMsg, setProfileMsg] = useState<string | null>(null);

  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [pwMsg, setPwMsg] = useState<string | null>(null);
  const [pwErr, setPwErr] = useState<string | null>(null);

  const [retentionDays, setRetentionDays] = useState<string>(
    user?.retention_days ? String(user.retention_days) : ''
  );
  const [privacyMsg, setPrivacyMsg] = useState<string | null>(null);
  const [deleteBusy, setDeleteBusy] = useState(false);

  const savePrivacy = async () => {
    setPrivacyMsg(null);
    await apiClient.patch('/auth/me/privacy', {
      retention_days: retentionDays ? Number(retentionDays) : null,
    });
    await refreshUser();
    setPrivacyMsg('Privacy retention preference saved.');
  };

  const deleteAllMyData = async () => {
    if (
      !window.confirm(
        'Permanently delete ALL your uploaded images, videos, analyses, heatmaps, and PDF reports? This cannot be undone.'
      )
    ) {
      return;
    }
    setDeleteBusy(true);
    setPrivacyMsg(null);
    try {
      const res = await apiClient.delete<{ message: string }>('/auth/me/data');
      setPrivacyMsg(res.data.message);
    } finally {
      setDeleteBusy(false);
    }
  };

  const saveProfile = async (e: FormEvent) => {
    e.preventDefault();
    setProfileMsg(null);
    await apiClient.put('/auth/me', {
      full_name: fullName,
      organization,
      bio,
    });
    await refreshUser();
    setProfileMsg('Profile updated successfully.');
  };

  const changePassword = async (e: FormEvent) => {
    e.preventDefault();
    setPwMsg(null);
    setPwErr(null);
    try {
      await apiClient.post('/auth/change-password', {
        current_password: currentPassword,
        new_password: newPassword,
      });
      setPwMsg('Password changed successfully.');
      setCurrentPassword('');
      setNewPassword('');
    } catch (err: unknown) {
      setPwErr(
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
          'Failed to change password.'
      );
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-white">User Profile</h1>
          <p className="text-sm text-slate-400">Manage your account details and security settings.</p>
        </div>

        <form onSubmit={saveProfile} className="cyber-card space-y-4 p-6">
          <div className="flex items-center gap-3 border-b border-navy-700 pb-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-500/20 text-indigo-300">
              <UserIcon className="h-6 w-6" />
            </div>
            <div>
              <p className="font-semibold text-white">{user?.email}</p>
              <span className="rounded-full border border-violet-500/30 bg-violet-500/10 px-2.5 py-0.5 text-[10px] font-semibold uppercase text-violet-300">
                {user?.role}
              </span>
            </div>
          </div>

          {profileMsg && (
            <div className="flex items-center gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3 text-xs text-emerald-200">
              <CheckCircle2 className="h-4 w-4" /> {profileMsg}
            </div>
          )}

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs text-slate-400">Full Name</label>
              <input
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="w-full rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs text-slate-400">Organization</label>
              <input
                value={organization}
                onChange={(e) => setOrganization(e.target.value)}
                className="w-full rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none focus:border-indigo-500"
              />
            </div>
          </div>
          <div>
            <label className="mb-1 block text-xs text-slate-400">Bio</label>
            <textarea
              rows={3}
              value={bio}
              onChange={(e) => setBio(e.target.value)}
              className="w-full rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none focus:border-indigo-500"
            />
          </div>
          <button
            type="submit"
            className="inline-flex items-center gap-2 rounded-xl bg-cyber-gradient px-5 py-2.5 text-sm font-semibold text-white"
          >
            <Save className="h-4 w-4" /> Save Changes
          </button>
        </form>

        <form onSubmit={changePassword} className="cyber-card space-y-4 p-6">
          <h2 className="flex items-center gap-2 text-lg font-semibold text-white">
            <Key className="h-5 w-5 text-violet-400" /> Change Password
          </h2>
          {pwMsg && <p className="text-xs text-emerald-400">{pwMsg}</p>}
          {pwErr && <p className="text-xs text-rose-400">{pwErr}</p>}
          <div className="grid gap-4 sm:grid-cols-2">
            <input
              type="password"
              required
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              placeholder="Current Password"
              className="rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none focus:border-indigo-500"
            />
            <input
              type="password"
              required
              minLength={8}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              placeholder="New Password (min 8 chars)"
              className="rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none focus:border-indigo-500"
            />
          </div>
          <button
            type="submit"
            className="rounded-xl border border-indigo-500/40 bg-indigo-500/15 px-5 py-2 text-sm font-medium text-indigo-200 hover:bg-indigo-500/25"
          >
            Update Password
          </button>
        </form>

        {/* Privacy & Data Retention Controls (Phase 8) */}
        <div className="cyber-card space-y-4 p-6">
          <h2 className="flex items-center gap-2 text-lg font-semibold text-white">
            <Shield className="h-5 w-5 text-cyan-400" /> Privacy &amp; Data Retention Controls
          </h2>
          {privacyMsg && (
            <div className="flex items-center gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3 text-xs text-emerald-200">
              <CheckCircle2 className="h-4 w-4" /> {privacyMsg}
            </div>
          )}
          <div className="flex flex-wrap items-end gap-3">
            <div>
              <label className="mb-1 block text-xs text-slate-400">
                Auto-delete preference for uploaded media
              </label>
              <select
                value={retentionDays}
                onChange={(e) => setRetentionDays(e.target.value)}
                className="rounded-xl border border-navy-700 bg-navy-950 px-3.5 py-2.5 text-sm text-white outline-none"
              >
                <option value="">Keep until I delete manually</option>
                <option value="1">1 day</option>
                <option value="7">7 days</option>
                <option value="30">30 days</option>
                <option value="90">90 days</option>
              </select>
            </div>
            <button
              type="button"
              onClick={savePrivacy}
              className="rounded-xl border border-cyan-500/40 bg-cyan-500/15 px-4 py-2.5 text-xs font-semibold text-cyan-200 hover:bg-cyan-500/25"
            >
              Save Retention Preference
            </button>
          </div>
          <div className="border-t border-navy-700 pt-4">
            <p className="mb-2 text-xs text-slate-400">
              Remove all uploaded originals, extracted video frames, ELA/Grad-CAM/SHAP heatmaps, and PDF reports owned by your account.
            </p>
            <button
              type="button"
              disabled={deleteBusy}
              onClick={deleteAllMyData}
              className="inline-flex items-center gap-2 rounded-xl border border-rose-500/40 bg-rose-500/15 px-4 py-2 text-xs font-semibold text-rose-200 hover:bg-rose-500/25 disabled:opacity-50"
            >
              <Trash2 className="h-3.5 w-3.5" />
              {deleteBusy ? 'Deleting...' : 'Delete All My Analyses & Uploaded Files'}
            </button>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
