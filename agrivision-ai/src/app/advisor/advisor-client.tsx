"use client";

import { motion } from "framer-motion";
import { Bot, Sparkles } from "lucide-react";
import AdvisorChat from "@/components/advisor/ChatInterface";

export default function AdvisorPageClient() {
  return (
    <div className="section-container">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-8"
      >
        <div className="flex items-center gap-3 mb-2">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center">
            <Bot className="w-5 h-5 text-white" />
          </div>
          <h1 className="text-3xl font-display font-bold">
            AI <span className="gradient-text">Agronomy</span> Advisor
          </h1>
        </div>
        <p className="text-white/50 ml-[52px]">
          Your personal AI agronomist — ask anything about your crops
        </p>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="grid lg:grid-cols-3 gap-6"
      >
        <div className="lg:col-span-2">
          <div className="glass rounded-2xl p-6">
            <AdvisorChat />
          </div>
        </div>

        <div className="space-y-4">
          <div className="glass rounded-2xl p-6">
            <h3 className="font-semibold text-white mb-3 flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-primary-400" />
              Capabilities
            </h3>
            <ul className="space-y-2.5">
              {[
                "Irrigation planning & scheduling",
                "Fertilizer recommendations",
                "Pest & disease management",
                "Weather risk assessment",
                "Yield prediction insights",
                "Crop health analysis",
              ].map((item) => (
                <li key={item} className="flex items-center gap-2 text-sm text-white/60">
                  <div className="w-1.5 h-1.5 rounded-full bg-primary-400" />
                  {item}
                </li>
              ))}
            </ul>
          </div>

          <div className="glass rounded-2xl p-6">
            <h3 className="font-semibold text-white mb-3">Farm Summary</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between"><span className="text-white/50">Active Fields</span><span className="text-white">8</span></div>
              <div className="flex justify-between"><span className="text-white/50">Total Area</span><span className="text-white">79.3 ha</span></div>
              <div className="flex justify-between"><span className="text-white/50">Avg Health</span><span className="text-primary-300">72%</span></div>
              <div className="flex justify-between"><span className="text-white/50">Alerts</span><span className="text-yellow-300">4 active</span></div>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
