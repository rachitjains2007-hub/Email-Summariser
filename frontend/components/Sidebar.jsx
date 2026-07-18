"use client";

import { useState } from "react";
import { Loader2, ScrollText } from "lucide-react";
import RetrievalSelector from "./RetrievalSelector";
import { api } from "../lib/api";

export default function Sidebar({ onDigestCreated }) {
  const [method, setMethod] = useState("vector_rag");
  const [generating, setGenerating] = useState(false);
  const [digest, setDigest] = useState(null);
  const [error, setError] = useState("");

  async function handleGenerate() {
    setGenerating(true);
    setError("");
    try {
      const result = await api.createDigest(method, 30);
      setDigest(result);
      if (onDigestCreated) onDigestCreated(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setGenerating(false);
    }
  }

  return (
    <div className="border border-ink/15 rounded-lg p-5 bg-white/60">
      <div className="flex items-center gap-2 mb-4">
        <ScrollText size={16} className="text-stamp" />
        <h3 className="font-display text-lg">Daily digest</h3>
      </div>

      <p className="text-xs font-mono uppercase text-ink/50 mb-2">Retrieval method</p>
      <RetrievalSelector value={method} onChange={setMethod} compact />

      <button
        onClick={handleGenerate}
        disabled={generating}
        className="mt-4 w-full flex items-center justify-center gap-2 bg-ink text-kraft rounded-full py-2.5 text-sm hover:bg-stamp transition-colors disabled:opacity-50"
      >
        {generating ? <Loader2 size={14} className="animate-spin" /> : <ScrollText size={14} />}
        {generating ? "Compiling digest" : "Generate digest"}
      </button>

      {error && <p className="text-xs text-stamp mt-3">{error}</p>}

      {digest && (
        <div className="mt-5 pt-4 border-t border-ink/10">
          <p className="text-xs text-ink/40 mb-2 font-mono">
            {digest.email_count} emails · {digest.retrieval_method}
          </p>
          <p className="text-sm text-ink/80 whitespace-pre-line leading-relaxed">{digest.content}</p>
        </div>
      )}
    </div>
  );
}
