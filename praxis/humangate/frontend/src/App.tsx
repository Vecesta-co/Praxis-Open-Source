import { useCallback, useEffect, useState } from 'react';

interface Checkpoint {
  id: number;
  agent_id: string;
  session_id: string;
  action_description: string;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  status: 'PENDING' | 'APPROVED' | 'DENIED' | 'TIMEOUT';
  reviewed_by?: string | null;
  denial_reason?: string | null;
  created_at: string;
}

const API_BASE = import.meta.env.VITE_HUMANGATE_URL || 'http://localhost:8081';

export default function App() {
  const [checkpoints, setCheckpoints] = useState<Checkpoint[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reviewerId, setReviewerId] = useState('');
  const [token, setToken] = useState('');
  const [busyId, setBusyId] = useState<number | null>(null);

  const loadCheckpoints = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const resp = await fetch(`${API_BASE}/checkpoints/`);
      if (!resp.ok) {
        throw new Error(`Failed to fetch checkpoints (HTTP ${resp.status})`);
      }
      const data: Checkpoint[] = await resp.json();
      setCheckpoints(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to reach HumanGate API');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadCheckpoints();
  }, [loadCheckpoints]);

  const handleDecision = async (id: number, action: 'approve' | 'deny') => {
    if (!reviewerId.trim() || !token.trim()) {
      setError('Enter both Reviewer ID and X-Reviewer-Token before submitting a decision.');
      return;
    }
    setBusyId(id);
    setError(null);
    try {
      const resp = await fetch(`${API_BASE}/checkpoints/${id}/${action}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Reviewer-Token': token.trim(),
        },
        body: JSON.stringify({
          reviewer_id: reviewerId.trim(),
          reason: action === 'approve' ? 'Approved via HumanGate UI' : 'Denied via HumanGate UI',
        }),
      });
      if (!resp.ok) {
        const body = await resp.json().catch(() => ({}));
        throw new Error(body.detail || `Action failed (HTTP ${resp.status})`);
      }
      await loadCheckpoints();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Decision request failed');
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-8 font-sans">
      <div className="max-w-4xl mx-auto space-y-6">
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
          <div>
            <h1 className="text-2xl font-bold text-cyan-400">PRAXIS HumanGate</h1>
            <p className="text-sm text-slate-400">Authenticated Human-in-the-Loop Approval Console</p>
          </div>
          <button
            onClick={loadCheckpoints}
            className="px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-sm"
          >
            Refresh
          </button>
        </header>

        <section className="grid grid-cols-1 md:grid-cols-2 gap-4 bg-slate-900 border border-slate-800 rounded-lg p-4">
          <input
            type="text"
            value={reviewerId}
            onChange={(e) => setReviewerId(e.target.value)}
            placeholder="Reviewer ID (e.g. vansh@vecesta.co)"
            className="bg-slate-950 border border-slate-700 rounded px-3 py-2 text-sm"
          />
          <input
            type="password"
            value={token}
            onChange={(e) => setToken(e.target.value)}
            placeholder="X-Reviewer-Token"
            className="bg-slate-950 border border-slate-700 rounded px-3 py-2 text-sm"
          />
        </section>

        {error && (
          <div className="bg-red-950/60 border border-red-800 text-red-200 rounded-lg p-3 text-sm">
            {error}
          </div>
        )}

        {loading ? (
          <p className="text-slate-400 text-sm">Loading checkpoints from {API_BASE}...</p>
        ) : checkpoints.length === 0 ? (
          <div className="bg-slate-900 border border-slate-800 rounded-lg p-6 text-center text-slate-400">
            No checkpoints found.
          </div>
        ) : (
          <div className="space-y-4">
            {checkpoints.map((cp) => (
              <div
                key={cp.id}
                className="bg-slate-900 border border-slate-800 rounded-lg p-5 flex flex-col gap-3"
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono text-sm text-cyan-300">{cp.agent_id}</span>
                  <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-200">
                    {cp.risk_level} · {cp.status}
                  </span>
                </div>
                <p className="text-slate-100">{cp.action_description}</p>
                <div className="text-xs text-slate-400">
                  Session: {cp.session_id} · Created: {new Date(cp.created_at).toLocaleString()}
                  {cp.reviewed_by ? ` · Reviewed by: ${cp.reviewed_by}` : ''}
                </div>
                {cp.status === 'PENDING' && (
                  <div className="flex gap-3 pt-2">
                    <button
                      disabled={busyId === cp.id}
                      onClick={() => handleDecision(cp.id, 'approve')}
                      className="px-4 py-1.5 rounded bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-sm font-medium"
                    >
                      Approve
                    </button>
                    <button
                      disabled={busyId === cp.id}
                      onClick={() => handleDecision(cp.id, 'deny')}
                      className="px-4 py-1.5 rounded bg-rose-600 hover:bg-rose-500 disabled:opacity-50 text-sm font-medium"
                    >
                      Deny
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
