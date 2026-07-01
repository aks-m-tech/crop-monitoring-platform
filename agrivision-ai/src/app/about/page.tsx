"use client";

import { motion } from "framer-motion";
import { Quote, Sprout, Satellite, Brain, Users } from "lucide-react";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import PageTransition from "@/components/layout/PageTransition";
import { Card } from "@/components/ui/Card";
import { teamMembers, testimonials, faqItems } from "@/data/dummy";

export default function AboutPage() {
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
            <span className="badge-green mb-4">About Us</span>
            <h1 className="text-4xl sm:text-5xl font-display font-bold mb-4">
              Revolutionizing <span className="gradient-text">Indian Agriculture</span>
            </h1>
            <p className="text-white/50 max-w-3xl mx-auto text-lg">
              We are a team of agronomists, AI researchers, and satellite engineers
              on a mission to bring precision farming to every Indian farmer.
            </p>
          </motion.div>

          {/* Mission */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="grid md:grid-cols-3 gap-6 mb-16"
          >
            {[
              { icon: Satellite, title: "Satellite Intelligence", desc: "Real-time crop monitoring from space using Sentinel-1 SAR and Sentinel-2 imagery" },
              { icon: Brain, title: "AI-Powered Analytics", desc: "Deep learning models trained on millions of data points for accurate predictions" },
              { icon: Users, title: "Farmer First", desc: "Designed for Indian farming conditions with actionable insights in local context" },
            ].map((item) => (
              <Card key={item.title} className="text-center">
                <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center mx-auto mb-4">
                  <item.icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">{item.title}</h3>
                <p className="text-sm text-white/50">{item.desc}</p>
              </Card>
            ))}
          </motion.div>

          {/* Team */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="mb-16"
          >
            <h2 className="text-3xl font-display font-bold text-center mb-10">
              Meet Our <span className="gradient-text">Team</span>
            </h2>
            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
              {teamMembers.map((member) => (
                <Card key={member.name} className="text-center">
                  <div className="w-20 h-20 rounded-full bg-gradient-to-br from-primary-500/30 to-primary-700/30 mx-auto mb-4 flex items-center justify-center border border-primary-500/20">
                    <span className="text-2xl font-bold text-primary-300">
                      {member.name.split(" ").map(n => n[0]).join("")}
                    </span>
                  </div>
                  <h3 className="font-semibold text-white">{member.name}</h3>
                  <p className="text-xs text-primary-300 mb-2">{member.role}</p>
                  <p className="text-xs text-white/40 leading-relaxed">{member.bio}</p>
                </Card>
              ))}
            </div>
          </motion.div>

          {/* Testimonials */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="mb-16"
          >
            <h2 className="text-3xl font-display font-bold text-center mb-10">
              What Farmers <span className="gradient-text">Say</span>
            </h2>
            <div className="grid md:grid-cols-3 gap-6">
              {testimonials.map((t) => (
                <Card key={t.name} className="relative">
                  <Quote className="w-8 h-8 text-primary-500/20 absolute top-4 right-4" />
                  <div className="flex gap-1 mb-3">
                    {Array.from({ length: 5 }, (_, i) => (
                      <div key={i} className={`w-2 h-2 rounded-full ${i < t.rating ? "bg-primary-400" : "bg-white/10"}`} />
                    ))}
                  </div>
                  <p className="text-sm text-white/60 leading-relaxed mb-4">&ldquo;{t.content}&rdquo;</p>
                  <div>
                    <div className="text-sm font-semibold text-white">{t.name}</div>
                    <div className="text-xs text-white/40">{t.role}</div>
                  </div>
                </Card>
              ))}
            </div>
          </motion.div>

          {/* FAQ */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="max-w-3xl mx-auto"
          >
            <h2 className="text-3xl font-display font-bold text-center mb-10">
              Frequently Asked <span className="gradient-text">Questions</span>
            </h2>
            <div className="space-y-3">
              {faqItems.map((item) => (
                <details key={item.q} className="glass rounded-2xl overflow-hidden group">
                  <summary className="px-6 py-4 cursor-pointer text-white font-medium text-sm hover:bg-white/5 transition-colors list-none flex items-center justify-between">
                    {item.q}
                    <div className="w-5 h-5 rounded-full bg-primary-500/20 flex items-center justify-center group-open:rotate-180 transition-transform">
                      <svg width="10" height="6" viewBox="0 0 10 6" fill="none" className="text-primary-400">
                        <path d="M1 1L5 5L9 1" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                    </div>
                  </summary>
                  <div className="px-6 pb-4 text-sm text-white/50 leading-relaxed">
                    {item.a}
                  </div>
                </details>
              ))}
            </div>
          </motion.div>
        </div>
      </main>
      <Footer />
    </PageTransition>
  );
}
