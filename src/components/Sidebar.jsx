import React from "react";
import { FileText } from "lucide-react";

export default function Sidebar({ sessions = [], onSelect }) {
  return (
    <aside className="w-80 bg-slate-900 border-r border-slate-800 p-6 flex flex-col">
      <div className="mb-6">
        <h2 className="text-gold font-authority text-xl">Case Records</h2>
        <p className="text-sm text-slate-400 mt-1">Session history</p>
      </div>
      <nav className="flex-1 overflow-auto scrollbar-hidden">
        {sessions.map((s) => (
          <button key={s.id} onClick={() => onSelect(s)} className="w-full text-left mb-3 p-3 bg-[#0f1724] hover:bg-[#172033] rounded-sm flex items-start gap-3">
            <FileText className="text-gold" />
            <div>
              <div className="font-authority text-sm text-slate-100">{s.title}</div>
              <div className="text-xs text-slate-400">{s.subtitle} · {s.type}</div>
            </div>
          </button>
        ))}
      </nav>
      <div className="pt-4 text-xs text-slate-500">© Sattamathi</div>
    </aside>
  );
}