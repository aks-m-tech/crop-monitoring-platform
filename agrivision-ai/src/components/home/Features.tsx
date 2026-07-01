"use client";

import { motion } from "framer-motion";
import {
  ScanLine, Sprout, Droplets, Droplet, CloudSun, TrendingUp, Satellite,
} from "lucide-react";
import Link from "next/link";
import { features } from "@/data/dummy";

const iconMap: Record<string, React.ElementType> = {
  ScanLine, Sprout, Droplets, Droplet, CloudSun, TrendingUp, Satellite,
};

const containerVariants = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.1 } },
};

const cardVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5 } },
};

export default function Features() {
  return (
    <section className="section-padding relative" id="features">
      <div className="absolute inset-0 bg-gradient-to-b from-transparent via-primary-500/5 to-transparent" />

      <div className="section-container relative">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <span className="badge-green mb-4">Platform Features</span>
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-display font-bold mb-4">
            Everything You Need for{" "}
            <span className="gradient-text">Smart Farming</span>
          </h2>
          <p className="text-white/50 max-w-2xl mx-auto text-lg">
            Comprehensive suite of AI-powered tools designed specifically for
            Indian agriculture conditions
          </p>
        </motion.div>

        <motion.div
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
          className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          {features.map((feature) => {
            const Icon = iconMap[feature.icon] || ScanLine;
            return (
              <motion.div
                key={feature.title}
                variants={cardVariants}
                className="group glass rounded-2xl p-6 glass-hover cursor-default"
              >
                <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${feature.color} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform duration-300`}>
                  <Icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">{feature.title}</h3>
                <p className="text-sm text-white/50 leading-relaxed mb-4">
                  {feature.description}
                </p>
                <div className="flex gap-3 pt-4 border-t border-white/5">
                  {feature.metrics.map((m) => (
                    <div key={m.label} className="text-center flex-1">
                      <div className="text-sm font-bold text-primary-300">{m.value}</div>
                      <div className="text-[10px] text-white/30">{m.label}</div>
                    </div>
                  ))}
                </div>
              </motion.div>
            );
          })}
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mt-10"
        >
          <Link href="/features" className="btn-secondary">
            Explore All Features
            <TrendingUp className="w-4 h-4" />
          </Link>
        </motion.div>
      </div>
    </section>
  );
}
