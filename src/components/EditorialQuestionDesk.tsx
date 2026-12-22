"use client";

import { useState } from "react";

export function EditorialQuestionDesk() {
  const [subject, setSubject] = useState("");
  const [message, setMessage] = useState("");
  const [copied, setCopied] = useState(false);

  const email = "editorial@movieradiodb.com";
  const mailtoHref = `mailto:${email}?subject=${encodeURIComponent(
    subject.trim() || "MovieRadioDB Editorial Question"
  )}&body=${encodeURIComponent(message.trim())}`;

  const copyEmail = async () => {
    try {
      await navigator.clipboard.writeText(email);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {}
  };

  return (
    <section className="mx-auto max-w-xl rounded-2xl border border-amber-500/30 bg-zinc-900/80 p-6 shadow-2xl space-y-5">
      <div>
        <span className="text-xs font-mono uppercase tracking-wider text-amber-400">
          Editorial &amp; Archive Desk
        </span>
        <h2 className="mt-1 text-2xl font-bold text-zinc-100">Submit a Question or Correction</h2>
        <p className="mt-1 text-xs text-zinc-400">
          Send station requests, tracklist corrections, or support questions directly to{' '}
          <strong className="text-amber-300">{email}</strong>.
        </p>
      </div>

      <div className="space-y-3">
        <div>
          <label className="block text-xs font-semibold text-zinc-300 mb-1">Subject</label>
          <input
            type="text"
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            placeholder="e.g., Missing track credit, station request, or licensing note"
            className="w-full rounded-lg border border-zinc-700 bg-zinc-950/90 px-3 py-2 text-sm text-zinc-100 placeholder-zinc-500 focus:border-amber-400 focus:outline-none"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-zinc-300 mb-1">
            Your Question or Correction
          </label>
          <textarea
            rows={5}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Include the movie title, station name, and track details..."
            className="w-full rounded-lg border border-zinc-700 bg-zinc-950/90 px-3 py-2 text-sm text-zinc-100 placeholder-zinc-500 focus:border-amber-400 focus:outline-none"
          />
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
        <button
          type="button"
          onClick={copyEmail}
          className="rounded-lg border border-zinc-700 bg-zinc-800/80 px-3 py-2 text-xs font-semibold text-zinc-200 hover:border-amber-400 transition cursor-pointer"
        >
          {copied ? `Copied ${email}` : `Copy ${email}`}
        </button>

        <a
          href={mailtoHref}
          className="rounded-lg bg-amber-400 px-4 py-2 text-xs font-bold text-zinc-950 hover:bg-amber-300 transition"
        >
          Submit to {email}
        </a>
      </div>
    </section>
  );
}
