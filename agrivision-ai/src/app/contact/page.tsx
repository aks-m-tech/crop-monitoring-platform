"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Mail, MapPin, Phone, Send, CheckCircle } from "lucide-react";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import PageTransition from "@/components/layout/PageTransition";
import { Button } from "@/components/ui/Button";

export default function ContactPage() {
  const [sent, setSent] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setSent(true);
    setTimeout(() => setSent(false), 4000);
  };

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
            <span className="badge-green mb-4">Contact</span>
            <h1 className="text-4xl sm:text-5xl font-display font-bold mb-4">
              Get in <span className="gradient-text">Touch</span>
            </h1>
            <p className="text-white/50 max-w-2xl mx-auto">
              Have questions? Our team is ready to help you transform your farming with AI.
            </p>
          </motion.div>

          <div className="grid lg:grid-cols-2 gap-12 max-w-5xl mx-auto">
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2 }}
            >
              <form onSubmit={handleSubmit} className="space-y-5">
                <div className="grid sm:grid-cols-2 gap-5">
                  <input type="text" placeholder="Full Name" required className="input-field" />
                  <input type="email" placeholder="Email Address" required className="input-field" />
                </div>
                <input type="tel" placeholder="Phone Number" className="input-field" />
                <select className="input-field appearance-none">
                  <option value="" disabled selected>Select Subject</option>
                  <option value="general">General Inquiry</option>
                  <option value="sales">Sales</option>
                  <option value="support">Technical Support</option>
                  <option value="partnership">Partnership</option>
                </select>
                <textarea
                  placeholder="Tell us about your farm and requirements..."
                  rows={5}
                  required
                  className="input-field resize-none"
                />
                <Button type="submit" icon={<Send className="w-4 h-4" />} className="w-full">
                  {sent ? "Message Sent!" : "Send Message"}
                </Button>
                {sent && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="flex items-center gap-2 text-primary-300 text-sm justify-center"
                  >
                    <CheckCircle className="w-4 h-4" />
                    We&apos;ll get back to you within 24 hours
                  </motion.div>
                )}
              </form>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.3 }}
              className="space-y-6"
            >
              <div className="glass rounded-2xl p-6 space-y-6">
                {[
                  { icon: Mail, label: "Email", value: "hello@agrivision.ai", href: "mailto:hello@agrivision.ai" },
                  { icon: Phone, label: "Phone", value: "+91 1800-123-AGRI", href: "tel:+9118001232474" },
                  { icon: MapPin, label: "Office", value: "Bengaluru, Karnataka, India", href: "#" },
                ].map((item) => (
                  <a key={item.label} href={item.href} className="flex items-start gap-4 group">
                    <div className="w-10 h-10 rounded-xl bg-primary-500/20 flex items-center justify-center flex-shrink-0 group-hover:bg-primary-500/30 transition-colors">
                      <item.icon className="w-5 h-5 text-primary-400" />
                    </div>
                    <div>
                      <div className="text-sm text-white/40">{item.label}</div>
                      <div className="text-white font-medium group-hover:text-primary-300 transition-colors">{item.value}</div>
                    </div>
                  </a>
                ))}
              </div>

              <div className="glass rounded-2xl p-6">
                <h3 className="font-semibold text-white mb-3">Office Hours</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between"><span className="text-white/50">Mon - Fri</span><span className="text-white">9:00 AM - 6:00 PM</span></div>
                  <div className="flex justify-between"><span className="text-white/50">Saturday</span><span className="text-white">10:00 AM - 4:00 PM</span></div>
                  <div className="flex justify-between"><span className="text-white/50">Sunday</span><span className="text-white/40">Closed</span></div>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </main>
      <Footer />
    </PageTransition>
  );
}
