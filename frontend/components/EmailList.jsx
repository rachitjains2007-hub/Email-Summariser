"use client";

import { useState } from "react";
import { RefreshCw } from "lucide-react";
import EmailCard from "./EmailCard";

const CATEGORIES = ["all", "urgent", "meetings", "finance", "newsletters", "social", "notifications", "general"];

export default function EmailList({ emails, loading, syncing, onSync, onSelect, onArchive, selectedId }) {
  const [filter, setFilter] = useState("all");

  const filtered = filter === "all" ? emails : emails.filter((e) => e.category === filter);

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <div className="flex gap-1.5 overflow-x-auto pb-1">
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              onClick={() => setFilter(cat)}
              className={[
                "font-mono text-[11px] uppercase px-2.5 py-1 rounded-full border whitespace-nowrap transition-colors",
                filter === cat ? "border-ink bg-ink text-kraft" : "border-ink/20 text-ink/60 hover:border-ink/50",
              ].join(" ")}
            >
              {cat}
            </button>
          ))}
        </div>
        <button
          onClick={onSync}
          disabled={syncing}
          className="flex items-center gap-1.5 text-sm border border-ink/20 px-3 py-1.5 rounded-full hover:border-ink/50 transition-colors shrink-0 ml-3 disabled:opacity-50"
        >
          <RefreshCw size={13} className={syncing ? "animate-spin" : ""} />
          {syncing ? "Syncing" : "Sync"}
        </button>
      </div>

      {loading ? (
        <p className="text-sm text-ink/50">Loading inbox...</p>
      ) : filtered.length === 0 ? (
        <div className="border border-dashed border-ink/25 rounded-lg p-8 text-center">
          <p className="text-sm text-ink/50">
            Nothing here yet. Sync your inbox to start sorting.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {filtered.map((email) => (
            <EmailCard
              key={email.id}
              email={email}
              onSelect={onSelect}
              onArchive={onArchive}
              isSelected={selectedId === email.id}
            />
          ))}
        </div>
      )}
    </div>
  );
}
