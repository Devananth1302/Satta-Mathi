import React, { useState } from "react";
import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import ChatArea from "./components/ChatArea";
import InputConsole from "./components/InputConsole";

export default function App() {
  const [sessions, setSessions] = useState([
    { id: 1, title: "Contract Review", subtitle: "NDA — Feb 12", type: "Contract Review" },
    { id: 2, title: "Statute Search", subtitle: "Tax Code §12", type: "Statute Search" }
  ]);
  const [activeSession, setActiveSession] = useState(null);
  const [messages, setMessages] = useState([]);

  return (
    <div className="h-screen flex bg-navy">
      <Sidebar sessions={sessions} onSelect={setActiveSession} />
      <div className="flex-1 flex flex-col">
        <Header />
        <main className="flex-1 overflow-hidden px-8 py-6">
          <ChatArea messages={messages} setMessages={setMessages} />
        </main>
        <InputConsole onSend={(m) => {
          setMessages((s) => [...s, { id: Date.now(), role: "user", content: m }]);
        }} />
      </div>
    </div>
  );
}