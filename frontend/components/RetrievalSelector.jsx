"use client";

import { Ban, Network, GitBranch } from "lucide-react";
import { RETRIEVAL_METHODS, COLOR_CLASSES } from "../lib/retrievalMethods";

const METHOD_ICONS = { no_rag: Ban, vector_rag: Network, graph_rag: GitBranch };

export default function RetrievalSelector({ value, onChange, compact = false }) {
  return (
    <div className={compact ? "flex gap-2" : "grid sm:grid-cols-3 gap-3"}>
      {RETRIEVAL_METHODS.map((method) => {
        const Icon = METHOD_ICONS[method.id];
        const active = value === method.id;
        const colors = COLOR_CLASSES[method.color];

        return (
          <button
            key={method.id}
            type="button"
            onClick={() => onChange(method.id)}
            className={[
              "text-left border rounded-lg transition-colors",
              compact ? "px-3 py-2 flex items-center gap-2" : "p-4",
              active ? `${colors.border} bg-white` : "border-ink/15 bg-white/40 hover:border-ink/30",
            ].join(" ")}
          >
            <Icon size={compact ? 14 : 18} className={active ? colors.text : "text-ink/40"} />
            <div>
              <p className={`font-medium ${compact ? "text-xs" : "text-sm"} ${active ? colors.text : "text-ink/80"}`}>
                {method.label}
              </p>
              {!compact && <p className="text-xs text-ink/50 mt-0.5">{method.tagline}</p>}
            </div>
          </button>
        );
      })}
    </div>
  );
}
