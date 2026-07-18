"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { Mail, Network, GitBranch, Ban } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../lib/api";
import { RETRIEVAL_METHODS, COLOR_CLASSES } from "../lib/retrievalMethods";

const METHOD_ICONS = { no_rag: Ban, vector_rag: Network, graph_rag: GitBranch };

export default function LandingPage() {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && user) {
      router.push("/dashboard");
    }
  }, [loading, user, router]);

  async function handleLogin() {
    const { authorization_url } = await api.getLoginUrl();
    window.location.href = authorization_url;
  }

  return (
    <main className="max-w-5xl mx-auto px-6 py-16">
      <div className="flex items-center gap-3 mb-20">
        <div className="w-9 h-9 rounded-full postmark flex items-center justify-center text-stamp">
          <Mail size={16} strokeWidth={2.5} />
        </div>
        <span className="font-display text-lg tracking-tight">Sorting Room</span>
      </div>

      <section className="grid md:grid-cols-[1.3fr_1fr] gap-12 items-center mb-28">
        <div>
          <p className="font-mono text-xs tracking-[0.2em] uppercase text-stamp mb-5">
            Inbox Triage · Automated
          </p>
          <h1 className="font-display text-5xl md:text-6xl leading-[1.05] mb-6">
            Your inbox, <br />sorted like mail
            <br /> used to be.
          </h1>
          <p className="text-lg text-ink/70 max-w-md mb-9 leading-relaxed">
            Every message gets read, weighed, and stamped with a priority —
            summarized, categorized, and delivered as one calm daily digest.
          </p>
          <button
            onClick={handleLogin}
            className="bg-ink text-kraft px-7 py-3.5 rounded-full font-medium hover:bg-stamp transition-colors"
          >
            Connect Gmail to begin
          </button>
        </div>

        <div className="relative border-2 border-ink rounded-2xl p-6 bg-kraft rotate-1 shadow-[6px_6px_0_0_#1c2321]">
          <div className="ledger-divider mb-4" />
          <p className="font-mono text-[11px] uppercase tracking-wider text-ink/50 mb-3">
            Today's digest — preview
          </p>
          {[
            ["Urgent", "Contract renewal needs signature by 5pm", "stamp"],
            ["Meetings", "Design review moved to 2:30, room B", "sorted"],
            ["Finance", "Invoice #4471 paid, receipt attached", "seal"],
          ].map(([tag, text, color]) => (
            <div key={tag} className="flex items-start gap-3 py-3 border-b border-ink/10 last:border-0">
              <span
                className={`font-mono text-[10px] uppercase px-2 py-0.5 rounded-full border shrink-0 mt-0.5 ${COLOR_CLASSES[color].border} ${COLOR_CLASSES[color].text}`}
              >
                {tag}
              </span>
              <p className="text-sm text-ink/80 leading-snug">{text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mb-24">
        <h2 className="font-display text-2xl mb-2">Three ways to retrieve context</h2>
        <p className="text-ink/60 mb-10 max-w-2xl">
          Choose how the assistant finds relevant emails before summarizing, replying, or answering
          a question — and compare them side by side.
        </p>
        <div className="grid md:grid-cols-3 gap-5">
          {RETRIEVAL_METHODS.map((method) => {
            const Icon = METHOD_ICONS[method.id];
            return (
              <div key={method.id} className="border border-ink/20 rounded-xl p-6 bg-kraftdark/40">
                <Icon size={22} className={`${COLOR_CLASSES[method.color].text} mb-4`} strokeWidth={2} />
                <h3 className="font-display text-lg mb-1">{method.label}</h3>
                <p className="font-mono text-[11px] uppercase tracking-wide text-ink/50 mb-3">
                  {method.tagline}
                </p>
                <p className="text-sm text-ink/70 leading-relaxed">{method.description}</p>
              </div>
            );
          })}
        </div>
      </section>
    </main>
  );
}
