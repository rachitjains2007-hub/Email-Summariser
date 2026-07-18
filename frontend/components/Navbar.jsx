"use client";

import { Mail, LogOut } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useRouter } from "next/navigation";

export default function Navbar() {
  const { user, logout } = useAuth();
  const router = useRouter();

  function handleLogout() {
    logout();
    router.push("/");
  }

  return (
    <header className="border-b border-ink/15 bg-kraft/95 backdrop-blur sticky top-0 z-10">
      <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-full postmark flex items-center justify-center text-stamp">
            <Mail size={14} strokeWidth={2.5} />
          </div>
          <span className="font-display text-base tracking-tight">Sorting Room</span>
        </div>
        {user && (
          <div className="flex items-center gap-4">
            <span className="text-sm text-ink/60 font-mono">{user.email}</span>
            <button
              onClick={handleLogout}
              className="flex items-center gap-1.5 text-sm text-ink/60 hover:text-stamp transition-colors"
            >
              <LogOut size={14} />
              Sign out
            </button>
          </div>
        )}
      </div>
    </header>
  );
}
