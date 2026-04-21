import React, { useRef, useEffect } from "react";
import Message from "./Message";
import SkeletonLoader from "./SkeletonLoader";

export default function ChatArea({ messages = [], setMessages }) {
  const viewportRef = useRef();
  const loading = messages.some(m => m.loading);

  useEffect(() => {
    const el = viewportRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [messages, loading]);

  return (
    <section className="h-full flex flex-col bg-transparent">
      <div ref={viewportRef} className="flex-1 overflow-auto pr-4 scrollbar-hidden">
        <div className="max-w-3xl mx-auto space-y-6 py-6">
          {messages.map(msg => (
            <Message key={msg.id} message={msg} />
          ))}
          {loading && <SkeletonLoader />}
        </div>
      </div>
    </section>
  );
}