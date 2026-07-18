"use client";

import { Archive, Sparkles, Reply, Clock } from "lucide-react";

const CATEGORY_COLORS = {
  urgent: "text-stamp border-stamp",
  meetings: "text-sorted border-sorted",
  finance: "text-seal border-seal",
  newsletters: "text-ink/50 border-ink/30",
  social: "text-ink/50 border-ink/30",
  notifications: "text-ink/50 border-ink/30",
  general: "text-ink/60 border-ink/30",
};

export default function EmailCard({ email, onSelect, onArchive, isSelected }) {
  const categoryClass = CATEGORY_COLORS[email.category] || CATEGORY_COLORS.general;

  return (
    <div
      onClick={() => onSelect(email)}
      className={[
        "border rounded-lg p-4 cursor-pointer transition-colors bg-white/60",
        isSelected ? "border-ink shadow-[3px_3px_0_0_#1c2321]" : "border-ink/15 hover:border-ink/40",
      ].join(" ")}
    >
      <div className="flex items-start justify-between gap-3 mb-2">
        <div className="min-w-0">
          <p className="font-medium text-sm truncate">{email.sender_name || email.sender}</p>
          <p className="text-sm text-ink/80 truncate">{email.subject || "(no subject)"}</p>
        </div>
        <span className={`font-mono text-[10px] uppercase px-2 py-0.5 rounded-full border shrink-0 ${categoryClass}`}>
          {email.category}
        </span>
      </div>

      <p className="text-xs text-ink/50 line-clamp-2 mb-3">{email.summary || email.snippet}</p>

      <div className="flex items-center justify-between">
        <div className="flex items-center gap-1.5">
          <div className="w-16 h-1.5 bg-ink/10 rounded-full overflow-hidden">
            <div
              className="h-full bg-stamp"
              style={{ width: `${Math.round(email.priority_score * 100)}%` }}
            />
          </div>
          <span className="text-[10px] font-mono text-ink/40">
            {Math.round(email.priority_score * 100)}
          </span>
        </div>

        <button
          onClick={(e) => {
            e.stopPropagation();
            onArchive(email.id);
          }}
          className="text-ink/40 hover:text-stamp transition-colors"
          title="Archive"
        >
          <Archive size={15} />
        </button>
      </div>
    </div>
  );
}
