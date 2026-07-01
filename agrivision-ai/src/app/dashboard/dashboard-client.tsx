"use client";

import { motion } from "framer-motion";
import { Map, Heart, Droplets, AlertTriangle, Leaf, TrendingUp } from "lucide-react";
import { dashboardMetrics, crops } from "@/data/dummy";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import NDVIMap, { CropHealthMap, SoilMoistureMap, WeatherWidget, RiskAssessment } from "@/components/dashboard";

const iconMap: Record<string, React.ElementType> = {
  Map, Heart, Droplets, AlertTriangle, Leaf, TrendingUp,
};

export default function DynamicDashboard() {
  return (
    <div className="section-container">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-8"
      >
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <h1 className="text-3xl sm:text-4xl font-display font-bold">
              <span className="gradient-text">Farm Intelligence</span> Dashboard
            </h1>
            <p className="text-white/50 mt-1">Real-time monitoring and analytics</p>
          </div>
          <Badge variant="green">Last updated: 2 min ago</Badge>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8"
      >
        {dashboardMetrics.map((metric, i) => {
          const Icon = iconMap[metric.icon] || Map;
          return (
            <motion.div
              key={metric.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 + i * 0.05 }}
            >
              <Card className="text-center !p-4">
                <div className="w-9 h-9 rounded-xl bg-primary-500/20 flex items-center justify-center mx-auto mb-2">
                  <Icon className="w-4 h-4 text-primary-400" />
                </div>
                <div className="text-xl font-bold text-white">{metric.value}</div>
                <div className="text-[10px] text-white/40 mt-0.5">{metric.label}</div>
                {metric.change !== 0 && (
                  <div className={`text-[10px] font-medium mt-1 ${metric.change > 0 ? "text-primary-400" : "text-red-400"}`}>
                    {metric.change > 0 ? "+" : ""}{metric.change}%
                  </div>
                )}
              </Card>
            </motion.div>
          );
        })}
      </motion.div>

      <div className="grid lg:grid-cols-3 gap-6 mb-8">
        <div className="lg:col-span-2">
          <NDVIMap />
        </div>
        <CropHealthMap />
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        <SoilMoistureMap />
        <WeatherWidget />
        <RiskAssessment />
      </div>
    </div>
  );
}
