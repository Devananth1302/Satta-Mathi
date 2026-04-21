import React from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeRaw from "rehype-raw";
import CitationDrawer from "./CitationDrawer";
import RadialGauge from "./RadialGauge";

export default function Message({ message }) {
  if (message.role === "user") {
    return (
      <div className="text-right">
        <div className="inline-block bg-slate-800 px-4 py-2 rounded-sm text-slate-100 max-w-[70%]">{message.content}</div>
      </div>
    );
  }

  // AI response rendered as formal legal brief
  const { content = "", sources = [], confidence = 0 } = message;
  return (
    <article className="bg-[#071123] border border-slate-800 p-6 rounded-sm shadow-sm relative">
      <div className="absolute top-4 right-4">
        <RadialGauge value={confidence} />
      </div>
      <div className="font-authority text-slate-100 mb-3 text-lg">Legal Brief</div>
      <div className="prose prose-invert text-slate-200 max-w-none">
        <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeRaw]}>
          {content}
        </ReactMarkdown>
      </div>
      <div className="mt-4">
        <CitationDrawer sources={sources} />
      </div>
    </article>
  );
}