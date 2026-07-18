"use client";

import { useState } from "react";
import { Copy, Check } from "lucide-react";

export default function ReplySuggestions({ suggestions }) {
  const [copiedIndex, setCopiedIndex] = useState(null);

  if (!suggestions || suggestions.length === 0) {
    return <p className="text-xs text-ink/40">No reply drafts yet.</p>;
  }

  function handleCopy(text, index) {
    navigator.clipboard.writeText(text);
    setCopiedIndex(index);
    setTimeout(() => setCopiedIndex(null), 1500);
  }

  return (
    <div className="space-y-2">
      {suggestions.map((text, index) => (
        <div key={index} className="border border-ink/15 rounded-md p-3 bg-white flex items-start justify-between gap-3">
          <p className="text-sm text-ink/80 leading-relaxed">{text}</p>
          <button
            onClick={() => handleCopy(text, index)}
            className="text-ink/40 hover:text-sorted shrink-0"
          >
            {copiedIndex === index ? <Check size={14} /> : <Copy size={14} />}
          </button>
        </div>
      ))}
    </div>
  );
}
