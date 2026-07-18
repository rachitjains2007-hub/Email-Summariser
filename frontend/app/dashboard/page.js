"use client";

import { useEffect, useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { useAuth } from "../../context/AuthContext";
import { api, setToken } from "../../lib/api";
import Navbar from "../../components/Navbar";
import EmailList from "../../components/EmailList";
import SummaryPanel from "../../components/SummaryPanel";
import Sidebar from "../../components/Sidebar";
import RagComparisonView from "../../components/RagComparisonView";

function DashboardContent() {
  const { user, loading: authLoading, setUser } = useAuth();
  const router = useRouter();
  const searchParams = useSearchParams();

  const [emails, setEmails] = useState([]);
  const [loadingEmails, setLoadingEmails] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [selectedEmail, setSelectedEmail] = useState(null);
  const [view, setView] = useState("inbox");

  useEffect(() => {
    const token = searchParams.get("token");
    if (token) {
      setToken(token);
      api.getMe().then(setUser).catch(() => {});
      router.replace("/dashboard");
    }
  }, [searchParams, router, setUser]);

  useEffect(() => {
    if (!authLoading && !user && !searchParams.get("token")) {
      router.push("/");
    }
  }, [authLoading, user, searchParams, router]);

  useEffect(() => {
    if (user) {
      loadEmails();
    }
  }, [user]);

  async function loadEmails() {
    setLoadingEmails(true);
    try {
      const data = await api.listEmails({ limit: 100 });
      setEmails(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingEmails(false);
    }
  }

  async function handleSync() {
    setSyncing(true);
    try {
      await api.syncEmails(50);
      await loadEmails();
    } catch (err) {
      console.error(err);
    } finally {
      setSyncing(false);
    }
  }

  async function handleArchive(emailId) {
    await api.archiveEmail(emailId);
    setEmails((prev) => prev.filter((e) => e.id !== emailId));
    if (selectedEmail?.id === emailId) setSelectedEmail(null);
  }

  function handleEmailUpdated(updatedEmail) {
    setEmails((prev) => prev.map((e) => (e.id === updatedEmail.id ? updatedEmail : e)));
    setSelectedEmail(updatedEmail);
  }

  if (authLoading || !user) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-sm text-ink/50">Loading...</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen">
      <Navbar />
      <main className="max-w-6xl mx-auto px-6 py-8">
        <div className="flex items-center gap-2 mb-8">
          <button
            onClick={() => setView("inbox")}
            className={`text-sm px-4 py-1.5 rounded-full transition-colors ${
              view === "inbox" ? "bg-ink text-kraft" : "text-ink/60 hover:text-ink"
            }`}
          >
            Inbox
          </button>
          <button
            onClick={() => setView("compare")}
            className={`text-sm px-4 py-1.5 rounded-full transition-colors ${
              view === "compare" ? "bg-ink text-kraft" : "text-ink/60 hover:text-ink"
            }`}
          >
            Compare retrieval
          </button>
        </div>

        {view === "inbox" ? (
          <div className="grid lg:grid-cols-[1.2fr_1fr] gap-8">
            <div>
              <EmailList
                emails={emails}
                loading={loadingEmails}
                syncing={syncing}
                onSync={handleSync}
                onSelect={setSelectedEmail}
                onArchive={handleArchive}
                selectedId={selectedEmail?.id}
              />
            </div>
            <div className="space-y-6">
              <SummaryPanel email={selectedEmail} onUpdated={handleEmailUpdated} />
              <Sidebar />
            </div>
          </div>
        ) : (
          <RagComparisonView />
        )}
      </main>
    </div>
  );
}

export default function DashboardPage() {
  return (
    <Suspense fallback={<div className="min-h-screen flex items-center justify-center text-sm text-ink/50">Loading...</div>}>
      <DashboardContent />
    </Suspense>
  );
}
