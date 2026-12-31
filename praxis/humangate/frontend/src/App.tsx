// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

import React, { useState, useEffect } from 'react';
import { Shield, CheckCircle, XCircle, Clock } from 'lucide-react';

export default function App() {
  const [checkpoints, setCheckpoints] = useState([]);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-50 font-sans p-8">
      <header className="mb-12 border-b border-slate-800 pb-6 flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-indigo-400">
            PRAXIS HumanGate
          </h1>
          <p className="text-slate-400 mt-1">Sovereign Human-in-the-Loop Governance</p>
        </div>
        <Shield className="w-10 h-10 text-blue-500" />
      </header>

      <main>
        <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {/* Mock Checkpoint Card */}
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-2xl hover:border-blue-500/50 transition-colors">
            <div className="flex justify-between items-start mb-4">
              <span className="px-2 py-1 bg-yellow-500/10 text-yellow-500 text-xs font-bold rounded uppercase tracking-wider">
                Medium Risk
              </span>
              <Clock className="w-4 h-4 text-slate-500" />
            </div>
            <h3 className="text-lg font-semibold mb-2">Agent: research-bot-v1</h3>
            <p className="text-slate-400 text-sm mb-4">
              "Accessing sensitive healthcare database for patient history summary."
            </p>
            <div className="flex gap-3">
              <button className="flex-1 bg-green-600 hover:bg-green-500 text-white py-2 rounded-lg font-medium transition-colors flex items-center justify-center gap-2">
                <CheckCircle className="w-4 h-4" /> Approve
              </button>
              <button className="flex-1 bg-red-600 hover:bg-red-500 text-white py-2 rounded-lg font-medium transition-colors flex items-center justify-center gap-2">
                <XCircle className="w-4 h-4" /> Deny
              </button>
            </div>
          </div>
        </section>
      </main>
      
      <footer className="mt-20 pt-8 border-t border-slate-800 text-center text-slate-600 text-sm">
        Constructed and Owned by Vecêstá.co
      </footer>
    </div>
  );
}
