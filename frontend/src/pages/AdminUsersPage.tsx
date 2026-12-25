import { useCallback, useEffect, useState } from 'react';
import { Search, Users } from 'lucide-react';
import { DashboardLayout } from '../components/DashboardLayout';
import { apiClient } from '../lib/api';
import type { User } from '../types';

export function AdminUsersPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [search, setSearch] = useState('');

  const load = useCallback(async () => {
    const res = await apiClient.get<User[]>('/admin/users', {
      params: search.trim() ? { search: search.trim() } : {},
    });
    setUsers(res.data);
  }, [search]);

  useEffect(() => {
    load();
  }, [load]);

  const toggleActive = async (u: User) => {
    await apiClient.patch(`/admin/users/${u.id}`, { is_active: !u.is_active });
    load();
  };

  const toggleRole = async (u: User) => {
    await apiClient.patch(`/admin/users/${u.id}`, {
      role: u.role === 'admin' ? 'user' : 'admin',
    });
    load();
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h1 className="flex items-center gap-2 text-2xl font-bold text-white">
            <Users className="h-6 w-6 text-indigo-400" /> User Management
          </h1>
          <div className="relative w-64">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search users..."
              className="w-full rounded-xl border border-navy-700 bg-navy-950 py-2 pl-9 pr-3 text-xs text-white outline-none focus:border-indigo-500"
            />
          </div>
        </div>

        <div className="cyber-card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-navy-950/70 text-slate-400">
                <tr>
                  <th className="px-5 py-3">Name</th>
                  <th className="px-5 py-3">Email</th>
                  <th className="px-5 py-3">Role</th>
                  <th className="px-5 py-3">Status</th>
                  <th className="px-5 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-navy-800">
                {users.map((u) => (
                  <tr key={u.id} className="hover:bg-navy-800/30">
                    <td className="px-5 py-3 font-medium text-white">{u.full_name}</td>
                    <td className="px-5 py-3 text-slate-300">{u.email}</td>
                    <td className="px-5 py-3">
                      <span className="rounded-full border border-violet-500/30 bg-violet-500/10 px-2 py-0.5 font-mono text-[10px] uppercase text-violet-300">
                        {u.role}
                      </span>
                    </td>
                    <td className="px-5 py-3">
                      <span
                        className={`text-[11px] font-medium ${
                          u.is_active ? 'text-emerald-400' : 'text-rose-400'
                        }`}
                      >
                        {u.is_active ? 'Active' : 'Disabled'}
                      </span>
                    </td>
                    <td className="px-5 py-3 text-right">
                      <div className="inline-flex gap-2">
                        <button
                          onClick={() => toggleRole(u)}
                          className="rounded-lg border border-navy-700 px-2.5 py-1 text-[11px] text-slate-300 hover:border-violet-500"
                        >
                          Make {u.role === 'admin' ? 'User' : 'Admin'}
                        </button>
                        <button
                          onClick={() => toggleActive(u)}
                          className="rounded-lg border border-navy-700 px-2.5 py-1 text-[11px] text-slate-300 hover:border-amber-500"
                        >
                          {u.is_active ? 'Disable' : 'Activate'}
                        </button>
                      </div>
                    </td>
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
