"use client";

import { cn } from "@/lib/utils";
import { motion } from "framer-motion";

interface CardProps {
  children: React.ReactNode;
  className?: string;
  hover?: boolean;
  glow?: boolean;
}

export function Card({ children, className, hover = true, glow = false }: CardProps) {
  return (
    <motion.div
      whileHover={hover ? { y: -4, scale: 1.01 } : undefined}
      className={cn(
        "relative rounded-2xl p-6 bg-white/5 backdrop-blur-xl border border-white/10 shadow-xl",
        "transition-all duration-300",
        hover && "hover:bg-white/10 hover:border-primary-500/30",
        glow && "shadow-lg shadow-primary-500/10",
        className
      )}
    >
      {glow && (
        <div className="absolute -inset-[1px] bg-gradient-to-r from-primary-500/20 via-primary-400/10 to-earth-500/20 rounded-2xl blur-xl -z-10" />
      )}
      {children}
    </motion.div>
  );
}
