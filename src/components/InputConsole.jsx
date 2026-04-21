import React, { useState } from "react";
import axios from "axios";

export default function InputConsole({ onSend }) {
  const [text, setText] = useState("");
  const [mode, setMode] = useState("Consult");

  const send = async () => {
    if (!text.trim()) return;
    const clientMsg = { id: Date.now(), role: "user", content: text };
    onSend(text);

    // Optimistic placeholder AI message (shows skeleton while backend processes)
    const placeholder = { id: Date.now()+1, role: "ai", content: "", loading: true, sources: [], confidence: 0 };
    onSend(placeholder);

    try {
      const res = await axios.post("/api/query", { query: text, mode });
      // Expect response: { answer: string, sources: [{title,snippet,url}], confidence: number }
      const ai = { id: Date.now()+2, role: "ai", content: res.data.answer || res.data.text || "", sources: res.data.sources || [], confidence: res.data.confidence || 0 };
      // replace last loading message with final
      onSend(ai);
    } catch (e) {
      const err = { id: Date.now()+3, role: "ai", content: "Error retrieving response.", sources: [], confidence: 0 };
      onSend(err);
    } finally {
      setText("");
    }
  };

  const modes = ["Consult", "Draft", "Research"];

  return (
    <div className="fixed left-80 right-0 bottom-6 px-8">
      <div className="max-w-4xl mx-auto">
        <div className="bg-[#07101a] border border-slate-800 rounded-sm px-4 py-3 flex items-center gap-3">
          <div className="flex gap-2">
            {modes.map(m => (
              <button key={m} onClick={() => setMode(m)} className={`px-3 py-1 border rounded-sm text-xs ${mode===m ? 'bg-gold text-navy' : 'text-slate-300 border-slate-800'}`}>{m}</button>
            ))}
          </div>
          <input value={text} onChange={e => setText(e.target.value)} placeholder="Ask Sattamathi..." className="flex-1 bg-transparent outline-none px-4 text-slate-200" />
          <button onClick={send} className="ml-3 px-4 py-2 bg-gold text-navy rounded-sm">Submit</button>
        </div>
      </div>
    </div>
  );
}