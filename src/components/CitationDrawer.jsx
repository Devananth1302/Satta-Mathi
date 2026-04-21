import React from "react";

export default function CitationDrawer({ sources = [] }) {
  if (!sources || sources.length === 0) return null;
  return (
    <div className="mt-3">
      <div className="text-xs text-slate-400 mb-2">Citations</div>
      <div className="flex gap-3 overflow-x-auto scrollbar-hidden py-2">
        {sources.map((s, i) => (
          <div key={i} className="min-w-[220px] bg-[#0d1621] border border-slate-800 p-3 rounded-sm">
            <div className="text-xs text-slate-400">Statute</div>
            <div className="font-authority text-sm text-slate-100 my-1">{s.title || s.id || `Source ${i+1}`}</div>
            <pre className="text-xs text-slate-300 bg-[#07101a] p-2 mt-2 rounded-sm overflow-auto"><code>{s.snippet || s.excerpt || s.url || ''}</code></pre>
            <div className="mt-2 text-xs text-slate-500">{s.url ? <a className="text-gold" href={s.url} target="_blank" rel="noreferrer">Open</a> : null}</div>
          </div>
        ))}
      </div>
    </div>
  );
}