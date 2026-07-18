"use client";

import { useState } from "react";
import { Sparkles, Reply, Clock, Loader2 } from "lucide-react";
import RetrievalSelector from "./RetrievalSelector";
import ReplySuggestions from "./ReplySuggestions";
import { api } from "../lib/api";

export default function SummaryPanel({ email, onUpdated }) {
  const [retrievalMethod, setRetrievalMethod] = useState("vector_rag");
  const [summarizing, setSummarizing] = useState(false);
  const [generatingReplies, setGeneratingReplies] = useState(false);
  const [replies, setReplies] = useState([]);
  const [reminderNote, setReminderNote] = useState("");
  const [reminderTime, setReminderTime] = useState("");
  const [reminderStatus, setReminderStatus] = useState("");

  if (!email) {
    return (
      <div className="border border-dashed border-ink/25 rounded-lg p-10 text-center h-full flex items-center justify-center">
        <p className="text-sm text-ink/50">Select an email to view details.</p>
      </div>
    );
  }

  async function handleSummarize() {
    setSummarizing(true);
    try {
      const result = await api.summarizeEmail(email.id, retrievalMethod);
      onUpdated({ ...email, summary: result.summary, action_items: result.action_items });
    } catch (err) {
      console.error(err);
    } finally {
      setSummarizing(false);
    }
  }

  async function handleGenerateReplies() {
    setGeneratingReplies(true);
    setReplies([]);
    try {
      const result = await api.generateReplies(email.id, "professional", retrievalMethod);
      setReplies(result.suggestions);
    } catch (err) {
      console.error(err);
    } finally {
      setGeneratingReplies(false);
    }
  }

  async function handleCreateReminder() {
    if (!reminderTime) return;
    try {
      await api.createReminder(email.id, new Date(reminderTime).toISOString(), reminderNote);
      setReminderStatus("Reminder set.");
      setReminderNote("");
      setReminderTime("");
    } catch (err) {
      setReminderStatus("Could not set reminder.");
    }
  }

  return (
    <div className="border border-ink/15 rounded-lg p-6 bg-white/60">
      <p className="font-mono text-[11px] uppercase text-ink/50 mb-1">{email.sender_name || email.sender}</p>
      <h2 className="font-display text-xl mb-4">{email.subject || "(no subject)"}</h2>

      <div className="ledger-divider mb-5" />

      <p className="text-xs font-mono uppercase text-ink/50 mb-2">Retrieval method for this email</p>
      <RetrievalSelector value={retrievalMethod} onChange={setRetrievalMethod} />

      <div className="mt-5">
        <p className="text-xs font-mono uppercase text-ink/50 mb-1.5">Summary</p>
        <p className="text-sm text-ink/80 leading-relaxed mb-2">
          {email.summary || "Not yet summarized."}
        </p>
        {email.action_items && email.action_items !== "none" && (
          <p className="text-xs text-ink/60">
            <span className="font-medium">Action items:</span> {email.action_items}
          </p>
        )}
        <button
          onClick={handleSummarize}
          disabled={summarizing}
          className="mt-3 flex items-center gap-1.5 text-sm border border-ink/20 px-3 py-1.5 rounded-full hover:border-ink/50 transition-colors disabled:opacity-50"
        >
          {summarizing ? <Loader2 size={13} className="animate-spin" /> : <Sparkles size={13} />}
          {summarizing ? "Summarizing" : "Summarize"}
        </button>
      </div>

      <div className="ledger-divider my-5" />

      <div>
        <p className="text-xs font-mono uppercase text-ink/50 mb-2">Suggested replies</p>
        <button
          onClick={handleGenerateReplies}
          disabled={generatingReplies}
          className="flex items-center gap-1.5 text-sm border border-ink/20 px-3 py-1.5 rounded-full hover:border-ink/50 transition-colors disabled:opacity-50 mb-3"
        >
          {generatingReplies ? <Loader2 size={13} className="animate-spin" /> : <Reply size={13} />}
          {generatingReplies ? "Drafting" : "Generate replies"}
        </button>
        <ReplySuggestions suggestions={replies} />
      </div>

      <div className="ledger-divider my-5" />

      <div>
        <p className="text-xs font-mono uppercase text-ink/50 mb-2">Set a reminder</p>
        <div className="flex flex-wrap gap-2 items-center">
          <input
            type="datetime-local"
            value={reminderTime}
            onChange={(e) => setReminderTime(e.target.value)}
            className="border border-ink/20 rounded-md px-2 py-1.5 text-sm bg-white"
          />
          <input
            type="text"
            placeholder="Note (optional)"
            value={reminderNote}
            onChange={(e) => setReminderNote(e.target.value)}
            className="border border-ink/20 rounded-md px-2 py-1.5 text-sm bg-white flex-1 min-w-[140px]"
          />
          <button
            onClick={handleCreateReminder}
            className="flex items-center gap-1.5 text-sm border border-ink/20 px-3 py-1.5 rounded-full hover:border-ink/50 transition-colors"
          >
            <Clock size={13} />
            Remind me
          </button>
        </div>
        {reminderStatus && <p className="text-xs text-sorted mt-2">{reminderStatus}</p>}
      </div>
    </div>
  );
}
