"use client";

import { useState, useRef, useEffect } from "react";
import DashboardShell from "@/components/DashboardShell";
import { chatWithAI } from "@/lib/api";
import { ChatMessage } from "@/lib/types";
import { Bot, Send, User, Sparkles, Trash2 } from "lucide-react";

const EXAMPLE_PROMPTS = [
  "Is there any leakage in Block A?",
  "How much water was wasted today?",
  "Which building consumes the most water?",
  "Explain the current pipeline status.",
  "What should I do if pressure suddenly drops?",
  "How can our university save more water?",
  "Generate a water conservation audit summary.",
];

export default function AIAssistantPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "1",
      role: "assistant",
      content:
        "👋 **Hello! I am AQUA AI**, your autonomous water management assistant for Apex Metropolitan Smart University Campus.\n\nI am actively monitoring all 7 campus zones, analyzing pressure-flow correlations, and ready to assist you. Select one of the quick prompts below or type your question!",
      timestamp: new Date().toLocaleTimeString(),
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSubmit = async (queryText?: string) => {
    const text = queryText || input;
    if (!text.trim() || loading) return;

    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      role: "user",
      content: text,
      timestamp: new Date().toLocaleTimeString(),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const response = await chatWithAI(text);
      const aiMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: response,
        timestamp: new Date().toLocaleTimeString(),
      };
      setMessages((prev) => [...prev, aiMsg]);
    } catch (err: any) {
      const errorMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: `⚠️ Error consulting database: ${err.message}`,
        timestamp: new Date().toLocaleTimeString(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardShell
      title="AQUA AI • Contextual Hydraulic Intelligence"
      subtitle="Context-Aware Natural Language Interface Grounded on Real-Time Hydraulic Telemetry"
    >
      {/* Quick Demonstration Prompts Pills */}
      <div className="aqua-card p-4 space-y-2">
        <div className="flex items-center justify-between text-xs">
          <span className="font-bold text-[#80DEEA] flex items-center gap-1.5 uppercase">
            <Sparkles className="w-3.5 h-3.5 text-[#00E5FF]" />
            <span>⚡ Quick Hackathon Demonstration Questions:</span>
          </span>
          <button
            onClick={() => setMessages(messages.slice(0, 1))}
            className="text-[11px] text-slate-400 hover:text-white flex items-center gap-1 transition-colors"
          >
            <Trash2 className="w-3 h-3" />
            <span>Clear Chat</span>
          </button>
        </div>

        <div className="flex flex-wrap gap-2 pt-1">
          {EXAMPLE_PROMPTS.map((prompt, idx) => (
            <button
              key={idx}
              onClick={() => handleSubmit(prompt)}
              className="px-3 py-1.5 rounded-lg bg-[#070D1E] hover:bg-[#162B55] border border-[#162B55] hover:border-[#00E5FF]/50 text-slate-200 text-xs font-medium transition-all active:scale-95 text-left"
            >
              {prompt}
            </button>
          ))}
        </div>
      </div>

      {/* Chat Messages Container */}
      <div className="aqua-card p-6 h-[480px] flex flex-col justify-between overflow-hidden">
        <div className="flex-1 overflow-y-auto space-y-4 pr-2">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex items-start gap-3 ${
                msg.role === "user" ? "flex-row-reverse" : ""
              }`}
            >
              <div
                className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 text-sm ${
                  msg.role === "assistant"
                    ? "bg-[#00E5FF]/20 border border-[#00E5FF]/40 text-[#00E5FF]"
                    : "bg-[#2979FF]/20 border border-[#2979FF]/40 text-white"
                }`}
              >
                {msg.role === "assistant" ? <Bot className="w-4 h-4" /> : <User className="w-4 h-4" />}
              </div>

              <div
                className={`max-w-2xl p-4 rounded-2xl text-xs sm:text-sm leading-relaxed ${
                  msg.role === "user"
                    ? "bg-[#0A2558] text-white border border-[#2979FF]/40 rounded-tr-none"
                    : "bg-[#070D1E] text-slate-100 border border-[#162B55] rounded-tl-none whitespace-pre-line"
                }`}
              >
                {msg.content}
                <div className="text-[9px] text-slate-500 mt-1 text-right">
                  {msg.timestamp}
                </div>
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex items-center gap-2 text-xs text-[#00E5FF] animate-pulse">
              <Bot className="w-4 h-4" />
              <span>AQUA AI analyzing live telemetry & SQL database...</span>
            </div>
          )}
          <div ref={endRef} />
        </div>

        {/* Input Bar */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSubmit();
          }}
          className="mt-4 pt-3 border-t border-[#162B55] flex items-center gap-2"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask AQUA AI about leakage, zones, telemetry, or conservation SOPs..."
            className="flex-1 px-4 py-2.5 rounded-xl bg-[#070D1E] border border-[#162B55] text-white text-xs sm:text-sm focus:outline-none focus:border-[#00E5FF]"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="p-2.5 rounded-xl bg-[#00E5FF] hover:bg-[#00B4D8] text-black font-bold transition-all disabled:opacity-40 active:scale-95"
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
      </div>
    </DashboardShell>
  );
}
