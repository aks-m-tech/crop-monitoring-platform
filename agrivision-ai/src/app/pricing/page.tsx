"use client";

import { motion } from "framer-motion";
import { Check, ArrowRight } from "lucide-react";
import Link from "next/link";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import PageTransition from "@/components/layout/PageTransition";
import { pricingPlans } from "@/data/dummy";
import { cn } from "@/lib/utils";

export default function PricingPage() {
  return (
    <PageTransition>
      <Header />
      <main className="pt-24 pb-16">
        <div className="section-container">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center mb-16"
          >
            <span className="badge-green mb-4">Pricing</span>
            <h1 className="text-4xl sm:text-5xl font-display font-bold mb-4">
              Simple, Transparent <span className="gradient-text">Pricing</span>
            </h1>
            <p className="text-white/50 max-w-2xl mx-auto">
              Choose the plan that fits your farm size. All plans include a 14-day free trial.
            </p>
          </motion.div>

          <div className="grid md:grid-cols-3 gap-6 max-w-5xl mx-auto">
            {pricingPlans.map((plan, i) => (
              <motion.div
                key={plan.name}
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.1 }}
                className={cn(
                  "relative rounded-2xl p-8 border transition-all duration-300",
                  plan.highlighted
                    ? "bg-gradient-to-b from-primary-600/20 to-primary-800/10 border-primary-500/50 shadow-xl shadow-primary-500/10 scale-105"
                    : "glass border-white/10 hover:border-primary-500/30"
                )}
              >
                {plan.highlighted && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                    <span className="badge-green">Most Popular</span>
                  </div>
                )}

                <h3 className="text-xl font-bold text-white mb-2">{plan.name}</h3>
                <p className="text-sm text-white/50 mb-6">{plan.description}</p>

                <div className="flex items-baseline gap-1 mb-6">
                  <span className="text-4xl font-bold text-white">₹{plan.price.toLocaleString("en-IN")}</span>
                  <span className="text-white/40">/{plan.period}</span>
                </div>

                <ul className="space-y-3 mb-8">
                  {plan.features.map((feature) => (
                    <li key={feature} className="flex items-start gap-3 text-sm text-white/70">
                      <Check className="w-4 h-4 text-primary-400 mt-0.5 flex-shrink-0" />
                      {feature}
                    </li>
                  ))}
                </ul>

                <Link
                  href="/contact"
                  className={cn(
                    "w-full flex items-center justify-center gap-2 py-3 rounded-xl font-semibold transition-all duration-200",
                    plan.highlighted
                      ? "bg-gradient-to-r from-primary-600 to-primary-500 text-white hover:from-primary-500 hover:to-primary-400 shadow-lg shadow-primary-500/25"
                      : "border border-white/10 text-white/70 hover:text-white hover:bg-white/5"
                  )}
                >
                  {plan.cta}
                  <ArrowRight className="w-4 h-4" />
                </Link>
              </motion.div>
            ))}
          </div>

          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.4 }}
            className="text-center mt-12 p-8 glass rounded-2xl max-w-3xl mx-auto"
          >
            <h3 className="text-xl font-bold text-white mb-2">Need a Custom Plan?</h3>
            <p className="text-white/50 mb-6">Contact our sales team for custom pricing, on-premise deployment, and enterprise SLAs.</p>
            <Link href="/contact" className="btn-primary">Contact Sales</Link>
          </motion.div>
        </div>
      </main>
      <Footer />
    </PageTransition>
  );
}
