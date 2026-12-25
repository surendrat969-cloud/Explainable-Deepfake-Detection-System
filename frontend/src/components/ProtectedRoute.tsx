import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import type { ReactNode } from 'react';

export function ProtectedRoute({
  children,
  adminOnly = false,
}: {
  children: ReactNode;
  adminOnly?: boolean;
}) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="h-10 w-10 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent" />
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  if (adminOnly && user.role !== 'admin') {
    return (
      <div className="mx-auto max-w-xl px-6 py-20 text-center">
        <div className="cyber-card p-8">
          <h1 className="mb-2 text-2xl font-bold text-rose-400">Access Restricted</h1>
          <p className="text-sm text-slate-400">
            Administrator privileges are required to view this page.
          </p>
        </div>
      </div>
    );
  }

  return <>{children}</>;
}
