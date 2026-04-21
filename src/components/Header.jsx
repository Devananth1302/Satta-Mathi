import React from "react";
import { Circle } from "lucide-react";

export default function Header() {
  return (
    <header className="h-16 flex items-center justify-between px-8 border-b border-slate-800 bg-navy">
      <div>
        <div className="text-lg font-authority text-slate-100">Sattamathi Intelligence <span className="text-slate-500">| v1.0</span></div>
        <div className="text-xs text-slate-400">Modern Executive Legal AI</div>
      </div>
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2 px-3 py-1 rounded-sm bg-[#07101a] border border-slate-800">
          <Circle className="text-gold" size={12} />
          <span className="text-xs text-slate-200">Legal Engine Online</span>
        </div>
      </div>
    </header>
  );
}