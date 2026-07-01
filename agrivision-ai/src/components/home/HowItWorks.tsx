"use client";

import { motion } from "framer-motion";
import { steps } from "@/data/dummy";
import { cn } from "@/lib/utils";

export default function HowItWorks() {
  return (
    <section className="section-padding relative" id="how-it-works">
      <div className="absolute inset-0 bg-gradient-to-b from-transparent via-earth-500/5 to-transparent" />

      <div className="section-container relative">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <span className="badge-green mb-4">How It Works</span>
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-display font-bold mb-4">
            From Satellite to{" "}
            <span className="gradient-text">Actionable Insights</span>
          </h2>
          <p className="text-white/50 max-w-2xl mx-auto text-lg">
            Our pipeline transforms raw satellite data into actionable farming
            recommendations in five simple steps
          </p>
        </motion.div>

        <div className="relative">
          <div className="absolute left-8 top-0 bottom-0 w-px bg-gradient-to-b from-primary-500/50 via-primary-500/20 to-transparent hidden md:block" />

          <div className="space-y-12">
            {steps.map((step, i) => (
              <motion.div
                key={step.step}
                initial={{ opacity: 0, x: -30 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.15 }}
                className="relative pl-0 md:pl-20"
              >
                <div className="hidden md:flex absolute left-4 top-0 w-9 h-9 rounded-full bg-gradient-to-br from-primary-500 to-primary-600 items-center justify-center text-sm font-bold shadow-lg shadow-primary-500/25 -translate-x-1/2">
                  {step.step}
                </div>

                <div className={cn(
                  "glass rounded-2xl p-6 md:p-8",
                  "hover:bg-white/10 hover:border-primary-500/30 transition-all duration-300",
                  "border border-white/10"
                )}>
                  <div className="flex md:hidden items-center gap-3 mb-3">
                    <div className="w-8 h-8 rounded-full bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center text-sm font-bold">
                      {step.step}
                    </div>
                    <h3 className="text-lg font-semibold text-white">{step.title}</h3>
                  </div>
                  <h3 className="hidden md:block text-xl font-semibold text-white mb-2">{step.title}</h3>
                  <p className="text-white/50 leading-relaxed">{step.description}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
