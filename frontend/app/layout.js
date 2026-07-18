import "../styles/globals.css";
import { AuthProvider } from "../context/AuthContext";

export const metadata = {
  title: "Sorting Room — Email Summarizer",
  description: "AI-powered email summarization, prioritization, and retrieval comparison",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body className="font-body bg-kraft text-ink min-h-screen">
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
