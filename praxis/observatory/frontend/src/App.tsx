// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

import React from 'react';
import { Activity, Shield, Cpu, BarChart3 } from 'lucide-react';
import FleetStatus from './components/FleetStatus';
import TrustHeatmap from './components/TrustHeatmap';

export default function App() {
  return (
    <div className="min-h-screen p-8 max-w-7xl mx-auto">
      <header className="flex items-center justify-between mb-12">
        <div className="flex items-center gap-4">
          <div className="p-3 bg-blue-600 rounded-2xl shadow-lg shadow-blue-500/20">
            <Shield className="w-8 h-8 text-white" />
          </div>
          <div>
            <h1 className="text-4xl font-black tracking-tighter text-white">
              OBSERVATORY<span className="text-blue-500">.OS</span>
            </h1>
            <p className="text-slate-400 font-medium">Real-time Agentic Fleet Intelligence</p>
          </div>
        </div>
        <div className="flex gap-6">
          <StatCard label="Live Agents" value="24" icon={<Activity className="w-4 h-4" />} />
          StatCard label="Compliance Score" value="98%" icon={<Shield className="w-4 h-4" />} />
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-8">
          <FleetStatus />
          <div className="grid grid-cols-2 gap-8">
            <div className="bg-slate-900 border border-slate-800 rounded-3xl p-6 h-64">
              <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                <BarChart3 className="w-5 h-5 text-indigo-400" /> Action Velocity
              </h3>
              {/* Chart Placeholder */}
              <div className="w-full h-40 bg-slate-800/50 rounded-xl animate-pulse" />
            </div>
            <div className="bg-slate-900 border border-slate-800 rounded-3xl p-6 h-64">
              <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                <Cpu className="w-5 h-5 text-emerald-400" /> Resource Allocation
              </h3>
              {/* Chart Placeholder */}
              <div className="w-full h-40 bg-slate-800/50 rounded-xl animate-pulse" />
            </div>
          </div>
        </div>
        <aside className="space-y-8">
          <TrustHeatmap />
          <div className="bg-gradient-to-br from-blue-600 to-indigo-700 rounded-3xl p-8 text-white shadow-2xl">
            <h3 className="text-xl font-bold mb-2">Governance Alert</h3>
            <p className="text-blue-100 text-sm mb-6 opacity-90">
              Agent 'trading-alpha' has exceeded its risk threshold. Action paused for manual review.
            </p>
            <button className="w-full py-3 bg-white text-blue-600 font-bold rounded-xl hover:bg-blue-50 transition-colors shadow-lg">
              Review Now
            </button>
          </div>
        </aside>
      </div>
    </div>
  );
}

function StatCard({ label, value, icon }) {
  return (
    <div className="px-6 py-3 bg-slate-900 border border-slate-800 rounded-2xl flex items-center gap-4">
      <div className="p-2 bg-slate-800 rounded-lg text-slate-400">
        {icon}
      </div>
      <div>
        <div className="text-xs font-bold text-slate-500 uppercase tracking-widest">{label}</div>
        <div className="text-xl font-black text-white">{value}</div>
      </div>
    </div>
  );
}
