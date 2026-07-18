"use client";

import { useState } from "react";
import { Search, Loader2 } from "lucide-react";
import { RETRIEVAL_METHODS, COLOR_CLASSES } from "../lib/retrievalMethods";
import { api } from "../lib/api";

export default function RagComparisonView() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState("");

  async function handleCompare(e) {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setError("");
    setResults(null);
    try {
      const response = await api.compareRag(query, 5);
      setResults(response.results);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="border border-ink/15 rounded-lg p-6 bg-white/60">
      <h3 className="font-display text-lg mb-1">Compare retrieval methods</h3>
      <p className="text-sm text-ink/60 mb-4">
        Ask a question across your inbox and see how each method retrieves and answers it.
      </p>

      <form onSubmit={handleCompare} className="flex gap-2 mb-6">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="e.g. what invoices are due this week?"
          className="flex-1 border border-ink/20 rounded-full px-4 py-2 text-sm bg-white"
        />
        <button
          type="submit"
          disabled={loading}
          className="flex items-center gap-1.5 bg-ink text-kraft px-4 py-2 rounded-full text-sm hover:bg-stamp transition-colors disabled:opacity-50"
        >
          {loading ? <Loader2 size={14} className="animate-spin" /> : <Search size={14} />}
          Compare
        </button>
      </form>

      {error && <p className="text-sm text-stamp mb-4">{error}</p>}

      {results && (
        <div className="grid md:grid-cols-3 gap-4">
          {results.map((result) => {
            const meta = RETRIEVAL_METHODS.find((m) => m.id === result.method);
            const colors = COLOR_CLASSES[meta.color];
            return (
              <div key={result.method} className={`border rounded-lg p-4 ${colors.border} bg-white`}>
                <div className="flex items-center justify-between mb-2">
                  <p className={`font-medium text-sm ${colors.text}`}>{meta.label}</p>
                  <span className="font-mono text-[10px] text-ink/40">{result.latency_ms}ms</span>
                </div>
                <p className="text-sm text-ink/80 leading-relaxed mb-3">{result.answer}</p>
                <p className="text-[10px] font-mono text-ink/40">
                  {result.retrieved_email_ids.length} emails retrieved
                </p>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
