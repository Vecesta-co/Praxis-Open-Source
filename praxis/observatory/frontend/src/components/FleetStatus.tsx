// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

import React from 'react';
import { Activity, Server, Zap } from 'lucide-react';

export default function FleetStatus() {
  const agents = [
    { id: 'researcher-01', status: 'Active', load: '12%', trust: 0.98 },
    { id: 'executor-alpha', status: 'Idle', load: '0%', trust: 0.95 },
    { id: 'monitor-prime', status: 'Active', load: '45%', trust: 0.88 },
  ];

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-xl">
      <div className="px-6 py-4 border-b border-slate-800 flex items-center justify-between">
        <h2 className="text-xl font-bold flex items-center gap-2">
          <Server className="w-5 h-5 text-blue-400" /> Agent Fleet Health
        </h2>
        <span className="text-xs text-slate-500 uppercase tracking-widest font-mono">Real-time Feed</span>
      </div>
      <div className="p-0">
        <table className="w-full text-left">
          <thead className="bg-slate-950 text-slate-400 text-xs uppercase">
            <tr>
              <th className="px-6 py-3">Agent ID</th>
              <th className="px-6 py-3">Status</th>
              <th className="px-6 py-3">Trust</th>
              <th className="px-6 py-3">Load</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {agents.map((agent) => (
              <tr key={agent.id} className="hover:bg-slate-800/50 transition-colors group">
                <td className="px-6 py-4 font-mono text-sm text-blue-300">{agent.id}</td>
                <td className="px-6 py-4">
                  <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-xs font-medium ${
                    agent.status === 'Active' ? 'bg-green-500/10 text-green-400' : 'bg-slate-500/10 text-slate-400'
                  }`}>
                    <span className={`w-1.5 h-1.5 rounded-full ${agent.status === 'Active' ? 'bg-green-500 animate-pulse' : 'bg-slate-500'}`} />
                    {agent.status}
                  </span>
                </td>
                <td className="px-6 py-4">
                  <div className="w-full bg-slate-800 rounded-full h-1.5 max-w-[100px]">
                    <div 
                      className={`h-1.5 rounded-full ${agent.trust > 0.9 ? 'bg-blue-500' : 'bg-yellow-500'}`} 
                      style={{ width: `${agent.trust * 100}%` }}
                    />
                  </div>
                </td>
                <td className="px-6 py-4 text-slate-300 font-mono text-sm">{agent.load}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
