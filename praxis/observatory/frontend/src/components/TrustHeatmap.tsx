// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

import React from 'react';

export default function TrustHeatmap() {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
      <h2 className="text-xl font-bold mb-4">Trust Distribution</h2>
      <div className="grid grid-cols-10 gap-1">
        {Array.from({ length: 50 }).map((_, i) => (
          <div 
            key={i} 
            className="aspect-square rounded-sm bg-blue-500" 
            style={{ opacity: Math.random() * 0.8 + 0.2 }}
          />
        ))}
      </div>
    </div>
  );
}
