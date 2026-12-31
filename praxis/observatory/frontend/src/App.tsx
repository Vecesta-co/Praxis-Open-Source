import { useCallback, useEffect, useState, type ReactNode } from 'react';
import { Activity, Shield, RefreshCw } from 'lucide-react';

interface FleetAgent {
  agent_id: string;
  last_action_type: string;
  trust_score: number;
}

const API_BASE = import.meta.env.VITE_OBSERVATORY_URL || 'http://localhost:8082';

function StatCard({ label, value, icon }: { label: string; value: string; icon: ReactNode }) {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-lg p-5 flex items-center justify-between">
      <div>
        <p className="text-xs uppercase tracking-wider text-slate-400">{label}</p>
        <p className="text-2xl font-bold text-slate-100 mt-1">{value}</p>
      </div>
      <div className="text-cyan-400">{icon}</div>
    </div>
  );
}

export default function App() {
  const [agents, setAgents] = useState<FleetAgent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadFleet = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const resp = await fetch(`${API_BASE}/api/v1/fleet/status`);
      if (!resp.ok) {
        throw new Error(`Observatory API error (HTTP ${resp.status})`);
      }
      const data = await resp.json();
      setAgents(Array.isArray(data.agents) ? data.agents : []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to reach Observatory API');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadFleet();
    const timer = window.setInterval(loadFleet, 10000);
    return () => window.clearInterval(timer);
  }, [loadFleet]);

  const avgTrust =
    agents.length > 0
      ? (agents.reduce((sum, a) => sum + a.trust_score, 0) / agents.length).toFixed(2)
      : '—';

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-8 font-sans">
      <div className="max-w-5xl mx-auto space-y-6">
        <header className="flex items-center justify-between border-b border-slate-800 pb-4">
          <div>
            <h1 className="text-2xl font-bold text-cyan-400">PRAXIS Observatory</h1>
            <p className="text-sm text-slate-400">Live Agent Fleet Telemetry & Trust Scores</p>
          </div>
          <button
            onClick={loadFleet}
            className="flex items-center gap-2 px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-sm"
          >
            <RefreshCw className="w-4 h-4" /> Refresh
          </button>
        </header>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <StatCard label="Observed Agents" value={String(agents.length)} icon={<Activity className="w-5 h-5" />} />
          <StatCard label="Average Trust Score" value={avgTrust} icon={<Shield className="w-5 h-5" />} />
        </div>

        {error && (
          <div className="bg-red-950/60 border border-red-800 text-red-200 rounded-lg p-3 text-sm">
            {error}
          </div>
        )}

        <section className="bg-slate-900 border border-slate-800 rounded-lg overflow-hidden">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-800/70 text-slate-300">
              <tr>
                <th className="px-4 py-3">Agent ID</th>
                <th className="px-4 py-3">Last Action Type</th>
                <th className="px-4 py-3">Trust Score</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {loading ? (
                <tr>
                  <td colSpan={3} className="px-4 py-6 text-center text-slate-400">
                    Loading live fleet status from {API_BASE}...
                  </td>
                </tr>
              ) : agents.length === 0 ? (
                <tr>
                  <td colSpan={3} className="px-4 py-6 text-center text-slate-400">
                    No fleet events received yet. POST events to {API_BASE}/api/v1/fleet/events.
                  </td>
                </tr>
              ) : (
                agents.map((a) => (
                  <tr key={a.agent_id}>
                    <td className="px-4 py-3 font-mono text-cyan-300">{a.agent_id}</td>
                    <td className="px-4 py-3">{a.last_action_type}</td>
                    <td className="px-4 py-3 font-semibold">{a.trust_score.toFixed(2)}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </section>
      </div>
    </div>
  );
}
