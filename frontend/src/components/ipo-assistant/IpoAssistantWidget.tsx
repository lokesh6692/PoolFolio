'use client';

import { KeyboardEvent, useEffect, useRef, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { Loader2, MessageCircle, Send, Sparkles, Trash2, X } from 'lucide-react';
import { api } from '@/lib/api';
import type { IpoChatMessage } from '@/types/ipoAssistant';

const MAX_LENGTH = 500;
const HISTORY_LIMIT = 10;
const STORAGE_KEY = 'poolfolio_ipo_chat';

function friendlyError(error: unknown): string {
  const status = (error as { status?: number } | null)?.status;
  if (status === 401 || status === 403) {
    return 'Your session may have expired. Please log in again.';
  }
  if (error instanceof Error && error.message) {
    return error.message;
  }
  return 'Something went wrong. Please try again.';
}

export function IpoAssistantWidget() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<IpoChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loaded, setLoaded] = useState(false);
  const storageKey = useRef<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Restore the conversation after a page change or refresh. The key includes the end of the
  // login token, so a different login never sees someone else's chat.
  useEffect(() => {
    try {
      const token = localStorage.getItem('poolfolio_token') ?? '';
      const key = STORAGE_KEY + '_' + token.slice(-16);
      storageKey.current = key;
      const raw = sessionStorage.getItem(key);
      if (raw) {
        const saved = JSON.parse(raw) as { open?: boolean; messages?: IpoChatMessage[] };
        if (Array.isArray(saved.messages)) setMessages(saved.messages);
        if (saved.open) setOpen(true);
      }
    } catch {
      // Storage unavailable or corrupt: start with an empty chat.
    }
    setLoaded(true);
  }, []);

  useEffect(() => {
    if (!loaded || !storageKey.current) return;
    try {
      sessionStorage.setItem(storageKey.current, JSON.stringify({ open, messages }));
    } catch {
      // Ignore storage errors.
    }
  }, [loaded, open, messages]);

  useEffect(() => {
    if (open) bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading, open]);

  useEffect(() => {
    if (open) textareaRef.current?.focus();
  }, [open]);

  async function send() {
    const message = input.trim();
    if (!message || loading) return;

    const history = messages.slice(-HISTORY_LIMIT);
    setMessages((prev) => [...prev, { role: 'user', content: message }]);
    setInput('');
    setError(null);
    setLoading(true);

    try {
      const response = await api.ipoAssistant.chat({ message, history });
      setMessages((prev) => [...prev, { role: 'assistant', content: response.reply }]);
    } catch (err) {
      // Take the question back out of the thread so history stays in user/assistant pairs.
      setMessages((prev) => prev.slice(0, -1));
      setInput(message);
      setError(friendlyError(err));
    } finally {
      setLoading(false);
    }
  }

  function onKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      void send();
    }
  }

  function clearChat() {
    setMessages([]);
    setError(null);
  }

  return (
    <>
      {open && (
        <div
          role="dialog"
          aria-label="IPO assistant"
          className="fixed bottom-24 right-4 z-50 flex h-[min(600px,calc(100vh_-_7rem))] w-[calc(100vw_-_2rem)] flex-col overflow-hidden rounded-2xl border border-slate-700/70 bg-[#0c121e] shadow-2xl shadow-black/50 sm:right-6 sm:w-[400px]"
        >
          <div className="flex items-center justify-between border-b border-slate-800/80 px-4 py-3">
            <div className="flex items-center gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-emerald-500/20 bg-emerald-500/10">
                <Sparkles className="h-4 w-4 text-emerald-400" />
              </div>
              <div>
                <h2 className="text-sm font-bold leading-tight text-white">IPO Assistant</h2>
                <p className="text-[11px] leading-tight text-slate-500">
                  Model estimate, not investment advice
                </p>
              </div>
            </div>
            <div className="flex items-center gap-1">
              {messages.length > 0 && (
                <button
                  type="button"
                  onClick={clearChat}
                  disabled={loading}
                  title="Clear chat"
                  aria-label="Clear chat"
                  className="rounded-lg p-2 text-slate-400 transition-colors hover:bg-rose-500/10 hover:text-rose-400 disabled:opacity-50"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              )}
              <button
                type="button"
                onClick={() => setOpen(false)}
                title="Close"
                aria-label="Close IPO assistant"
                className="rounded-lg p-2 text-slate-400 transition-colors hover:bg-slate-800 hover:text-white"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          </div>

          <div className="flex-1 space-y-3 overflow-y-auto px-4 py-4" aria-live="polite">
            {messages.length === 0 && !loading && (
              <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-3 text-sm text-slate-400">
                <p className="mb-3">
                  Type the name of a mainboard IPO. For one that has already listed, I report the actual
                  listing result. For one that has closed but not yet listed, I use the prediction model.
                  Every figure comes with its source.
                </p>
                <button
                  type="button"
                  onClick={() => setInput('Anjali Labtech')}
                  className="rounded-full border border-cyan-500/30 bg-cyan-500/10 px-3 py-1 text-xs font-medium text-cyan-400 transition-colors hover:bg-cyan-500/20"
                >
                  Try: Anjali Labtech
                </button>
              </div>
            )}

            {messages.map((m, index) => (
              <div key={index} className={m.role === 'user' ? 'flex justify-end' : 'flex justify-start'}>
                <div
                  className={
                    m.role === 'user'
                      ? 'max-w-[88%] whitespace-pre-wrap rounded-2xl rounded-br-md bg-gradient-to-r from-emerald-500 to-teal-500 px-3.5 py-2 text-sm font-medium text-slate-950'
                      : 'max-w-[88%] rounded-2xl rounded-bl-md border border-slate-700/60 bg-slate-800/70 px-3.5 py-2 text-sm text-slate-200'
                  }
                >
                  {m.role === 'user' ? (
                    m.content
                  ) : (
                    <ReactMarkdown
                      components={{
                        p: ({ children }) => <p className="my-2 first:mt-0 last:mb-0">{children}</p>,
                        ul: ({ children }) => <ul className="my-2 list-disc space-y-1 pl-5">{children}</ul>,
                        ol: ({ children }) => <ol className="my-2 list-decimal space-y-1 pl-5">{children}</ol>,
                        li: ({ children }) => <li>{children}</li>,
                        strong: ({ children }) => <strong className="font-semibold text-white">{children}</strong>,
                        a: ({ href, children }) => (
                          <a
                            href={href}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="break-all text-cyan-400 underline hover:text-cyan-300"
                          >
                            {children}
                          </a>
                        ),
                      }}
                    >
                      {m.content}
                    </ReactMarkdown>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="flex justify-start">
                <div className="flex max-w-[88%] items-center gap-2 rounded-2xl rounded-bl-md border border-slate-700/60 bg-slate-800/70 px-3.5 py-2 text-sm text-slate-400">
                  <Loader2 className="h-4 w-4 shrink-0 animate-spin text-emerald-400" />
                  Working on it. This can take up to a minute.
                </div>
              </div>
            )}

            <div ref={bottomRef} />
          </div>

          {error && (
            <div role="alert" className="border-t border-rose-500/20 bg-rose-500/10 px-4 py-2 text-sm text-rose-400">
              {error}
            </div>
          )}

          <div className="border-t border-slate-800/80 p-3">
            <div className="flex items-end gap-2">
              <textarea
                ref={textareaRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={onKeyDown}
                maxLength={MAX_LENGTH}
                rows={2}
                disabled={loading}
                aria-label="Message the IPO assistant"
                placeholder="Type an IPO name, then press Enter"
                className="flex-1 resize-none rounded-xl border border-slate-700 bg-slate-900/80 px-3 py-2 text-sm text-slate-100 placeholder:text-slate-500 outline-none transition-colors focus:border-emerald-500/60 disabled:opacity-60"
              />
              <button
                type="button"
                onClick={() => void send()}
                disabled={loading || input.trim().length === 0}
                aria-label="Send message"
                className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-gradient-to-r from-emerald-500 to-teal-500 text-slate-950 shadow-lg shadow-emerald-500/20 transition-all hover:from-emerald-400 hover:to-teal-400 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <Send className="h-4 w-4" />
              </button>
            </div>
            {input.length > 400 && (
              <p className="mt-1 text-right text-xs text-slate-500">
                {input.length}/{MAX_LENGTH}
              </p>
            )}
          </div>
        </div>
      )}

      <button
        type="button"
        onClick={() => setOpen((value) => !value)}
        aria-label={open ? 'Close IPO assistant' : 'Open IPO assistant'}
        title="IPO Assistant"
        className="fixed bottom-6 right-4 z-50 flex h-14 w-14 items-center justify-center rounded-full bg-gradient-to-tr from-emerald-500 to-cyan-500 text-slate-950 shadow-lg shadow-emerald-500/30 transition-transform hover:scale-105 sm:right-6"
      >
        {open ? <X className="h-6 w-6" /> : <MessageCircle className="h-6 w-6" />}
      </button>
    </>
  );
}