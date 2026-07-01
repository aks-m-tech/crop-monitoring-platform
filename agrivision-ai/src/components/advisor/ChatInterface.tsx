"use client";

import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Send, Bot, User, Sprout, Droplets, Sun, Leaf } from "lucide-react";
import { advisorMessages } from "@/data/dummy";
import type { AdvisorMessage } from "@/types";

const quickActions = [
  { icon: Droplets, label: "Irrigation Plan" },
  { icon: Leaf, label: "Fertilizer" },
  { icon: Sun, label: "Weather Risk" },
  { icon: Sprout, label: "Pest Control" },
];

function getBotResponse(userMsg: string): string {
  const msg = userMsg.toLowerCase();
  if (msg.includes("irrigation") || msg.includes("water"))
    return "Based on current soil moisture levels and 7-day forecast, I recommend:\n\n**East Field B (Wheat):** Apply 30mm tomorrow morning\n**South Field C (Cotton):** Urgent — apply 40mm immediately\n**Central Field E (Maize):** Apply 25mm within 48 hours\n\nDrip irrigation recommended for maximum efficiency.";
  if (msg.includes("fertilizer") || msg.includes("nutrient"))
    return "**Fertilizer Recommendation:**\n\nBased on crop stage analysis:\n- **Rice (Flowering):** Apply 40kg/ha Urea + 20kg/ha Potash\n- **Wheat (Vegetative):** Apply 60kg/ha DAP\n- **Cotton (Maturity):** No additional nitrogen needed\n\nConsider soil testing for micronutrients.";
  if (msg.includes("pest") || msg.includes("disease"))
    return "**Pest Risk Assessment:**\n\n⚠️ **Hill Slope (Cotton):** Pink bollworm risk elevated\n  → Recommended: Pheromone traps + Neem spray\n\n✅ Other fields: Low pest pressure currently\n\nMonitor daily for early signs.";
  if (msg.includes("weather") || msg.includes("rain") || msg.includes("forecast"))
    return "**7-Day Weather Outlook:**\n\n- **Tomorrow:** 34°C, Partly Cloudy — good for fieldwork\n- **Day 3:** Thunderstorms expected (15mm) — delay irrigation\n- **Day 5:** Heavy rain (25mm) — ensure drainage\n\nTotal expected rainfall: 58mm";
  if (msg.includes("yield") || msg.includes("harvest"))
    return "**Yield Prediction:**\n\n- **North Field A (Rice):** Est. 3.2 tons/ha (+8% vs last season)\n- **East Field B (Wheat):** Est. 2.8 tons/ha (+5%)\n- **South Field C (Cotton):** Est. 2.1 tons/ha (-12% due to stress)\n\nOverall farm yield trending +6% above benchmark.";
  return "I understand you're asking about your crops. Could you please provide more details? For example:\n\n- Which field are you referring to?\n- What crop type are you concerned about?\n- Are you seeing any visible symptoms?\n\nI can help with irrigation planning, fertilizer recommendations, pest management, and yield predictions.";
}

export default function AdvisorChat() {
  const [messages, setMessages] = useState<AdvisorMessage[]>(advisorMessages);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  const handleSend = async () => {
    if (!input.trim()) return;
    const userMsg: AdvisorMessage = {
      id: Date.now().toString(),
      role: "user",
      content: input.trim(),
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setIsTyping(true);
    setTimeout(() => {
      const botMsg: AdvisorMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: getBotResponse(userMsg.content),
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, botMsg]);
      setIsTyping(false);
    }, 1500 + Math.random() * 1000);
  };

  return (
    <div className="flex flex-col h-[600px]">
      <div className="flex-1 overflow-y-auto space-y-4 pr-2 scrollbar-thin mb-4">
        {messages.map((msg) => (
          <motion.div
            key={msg.id}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className={`flex gap-3 ${msg.role === "user" ? "flex-row-reverse" : ""}`}
          >
            <div className={`w-8 h-8 rounded-xl flex items-center justify-center flex-shrink-0 ${
              msg.role === "assistant"
                ? "bg-gradient-to-br from-primary-500 to-primary-600"
                : "bg-white/10"
            }`}>
              {msg.role === "assistant" ? (
                <Bot className="w-4 h-4 text-white" />
              ) : (
                <User className="w-4 h-4 text-white/70" />
              )}
            </div>
            <div className={`max-w-[80%] ${
              msg.role === "user" ? "bg-primary-500/20 border border-primary-500/30" : "glass"
            } rounded-2xl px-4 py-3`}>
              <div className="text-sm text-white leading-relaxed whitespace-pre-line">
                {msg.content}
              </div>
              <div className="text-[10px] text-white/20 mt-1">
                {msg.timestamp.toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" })}
              </div>
            </div>
          </motion.div>
        ))}
        <AnimatePresence>
          {isTyping && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="flex gap-3"
            >
              <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center">
                <Bot className="w-4 h-4 text-white" />
              </div>
              <div className="glass rounded-2xl px-4 py-3">
                <div className="flex gap-1">
                  {[0, 1, 2].map((i) => (
                    <motion.div
                      key={i}
                      animate={{ opacity: [0.3, 1, 0.3] }}
                      transition={{ duration: 1, repeat: Infinity, delay: i * 0.2 }}
                      className="w-2 h-2 rounded-full bg-primary-400"
                    />
                  ))}
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
        <div ref={chatEndRef} />
      </div>

      <div className="flex flex-wrap gap-2 mb-3">
        {quickActions.map((action) => (
          <button
            key={action.label}
            onClick={() => {
              setInput(`Tell me about ${action.label.toLowerCase()}`);
            }}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10 text-xs text-white/60 hover:text-white transition-all"
          >
            <action.icon className="w-3 h-3" />
            {action.label}
          </button>
        ))}
      </div>

      <div className="flex gap-2">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSend(); } }}
          placeholder="Ask your AI agronomist..."
          className="input-field flex-1"
        />
        <button
          onClick={handleSend}
          disabled={!input.trim() || isTyping}
          className="btn-primary !p-3 !rounded-xl disabled:opacity-50"
        >
          <Send className="w-5 h-5" />
        </button>
      </div>
    </div>
  );
}
