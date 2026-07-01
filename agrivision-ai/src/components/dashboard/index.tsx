"use client";

import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { crops } from "@/data/dummy";
import { ndviColor, healthColor, moistureColor } from "@/lib/utils";

export default function NDVIMap() {
  return (
    <Card className="overflow-hidden">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">NDVI Map</h3>
        <Badge variant="green">Live</Badge>
      </div>
      <div className="relative aspect-video rounded-xl bg-gradient-to-br from-green-950 via-green-900 to-earth-900 overflow-hidden">
        <div className="absolute inset-0 opacity-30" style={{
          backgroundImage: `radial-gradient(circle at 20% 30%, rgba(34,197,94,0.3) 0%, transparent 50%),
                            radial-gradient(circle at 70% 60%, rgba(132,204,22,0.2) 0%, transparent 50%),
                            radial-gradient(circle at 50% 80%, rgba(239,68,68,0.15) 0%, transparent 50%)`
        }} />
        {crops.map((crop, i) => {
          const x = 15 + (i % 4) * 22 + Math.sin(i * 1.5) * 5;
          const y = 15 + Math.floor(i / 4) * 30 + Math.cos(i * 0.8) * 8;
          return (
            <div
              key={crop.id}
              className="absolute w-4 h-4 rounded-full -translate-x-1/2 -translate-y-1/2 shadow-lg"
              style={{
                left: `${x}%`,
                top: `${y}%`,
                background: ndviColor(crop.ndvi),
                boxShadow: `0 0 12px ${ndviColor(crop.ndvi)}80`,
              }}
              title={`${crop.field}: NDVI ${crop.ndvi}`}
            >
              <div className="absolute -bottom-6 left-1/2 -translate-x-1/2 whitespace-nowrap">
                <span className="text-[10px] text-white/50">{crop.ndvi.toFixed(2)}</span>
              </div>
            </div>
          );
        })}
        <div className="absolute bottom-3 left-3 right-3 flex items-center gap-1">
          {["#ef4444","#f97316","#eab308","#84cc16","#22c55e","#16a34a"].map((color, i) => (
            <div key={i} className="flex-1 h-1.5 rounded-full" style={{ background: color }} />
          ))}
          <span className="text-[10px] text-white/30 ml-2">NDVI</span>
        </div>
      </div>
    </Card>
  );
}

export function CropHealthMap() {
  return (
    <Card>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">Crop Health Overview</h3>
        <Badge variant="green">Updated Today</Badge>
      </div>
      <div className="space-y-3">
        {crops.map((crop) => (
          <div key={crop.id} className="flex items-center gap-3 group hover:bg-white/5 rounded-lg p-2 -mx-2 transition-colors">
            <div className="w-2 h-8 rounded-full" style={{ background: healthColor(crop.healthScore) }} />
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium text-white truncate">{crop.field}</div>
              <div className="text-xs text-white/40">{crop.cropType} &middot; {crop.growthStage}</div>
            </div>
            <div className="text-right">
              <div className="text-sm font-bold" style={{ color: healthColor(crop.healthScore) }}>
                {crop.healthScore}%
              </div>
              <Badge variant={crop.stressLevel === "none" ? "green" : crop.stressLevel === "mild" ? "yellow" : "red"}>
                {crop.stressLevel}
              </Badge>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}

export function SoilMoistureMap() {
  return (
    <Card>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">Soil Moisture</h3>
        <Badge variant="yellow">4 Need Irrigation</Badge>
      </div>
      <div className="space-y-3">
        {crops.filter(c => c.moistureLevel < 60).map((crop) => (
          <div key={crop.id} className="flex items-center gap-3">
            <div className="flex-1">
              <div className="flex justify-between text-sm mb-1">
                <span className="text-white/80">{crop.field}</span>
                <span className="text-white/50">{crop.moistureLevel}%</span>
              </div>
              <div className="h-2 rounded-full bg-white/5 overflow-hidden">
                <div
                  className="h-full rounded-full transition-all duration-500"
                  style={{
                    width: `${crop.moistureLevel}%`,
                    background: moistureColor(crop.moistureLevel),
                  }}
                />
              </div>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}

import { weatherData as wd } from "@/data/dummy";

export function WeatherWidget() {
  const w = wd;
  return (
    <Card>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">Weather Intelligence</h3>
        <Badge variant="blue">7-Day Forecast</Badge>
      </div>
      <div className="grid grid-cols-2 gap-3 mb-4">
        {[
          { label: "Temperature", value: `${w.temperature}°C` },
          { label: "Humidity", value: `${w.humidity}%` },
          { label: "Rainfall", value: `${w.rainfall}mm` },
          { label: "Wind", value: `${w.windSpeed} km/h` },
        ].map((item) => (
          <div key={item.label} className="glass rounded-xl p-3 text-center">
            <div className="text-[10px] text-white/40 uppercase tracking-wider">{item.label}</div>
            <div className="text-lg font-bold text-white mt-0.5">{item.value}</div>
          </div>
        ))}
      </div>
      <div className="flex gap-2 overflow-x-auto pb-1">
        {w.forecast.slice(0, 5).map((day: any) => (
          <div key={day.date} className="flex-shrink-0 glass rounded-xl p-2.5 text-center min-w-[64px]">
            <div className="text-[10px] text-white/40">{new Date(day.date).toLocaleDateString("en", { weekday: "short" })}</div>
            <div className="text-sm font-bold text-white mt-1">{day.tempHigh}°</div>
            <div className="text-[10px] text-white/30">{day.condition}</div>
          </div>
        ))}
      </div>
    </Card>
  );
}

export function RiskAssessment() {
  return (
    <Card>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">Risk Assessment</h3>
        <Badge variant="yellow">2 Warnings</Badge>
      </div>
      <div className="space-y-3">
        <div className="glass rounded-xl p-4 border-l-4 border-l-red-500">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm font-medium text-white">Drought Risk</div>
              <div className="text-xs text-white/40">South Field C &bull; 35% moisture</div>
            </div>
            <Badge variant="red">High</Badge>
          </div>
        </div>
        <div className="glass rounded-xl p-4 border-l-4 border-l-yellow-500">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm font-medium text-white">Pest Pressure</div>
              <div className="text-xs text-white/40">Hill Slope &bull; Cotton crop</div>
            </div>
            <Badge variant="yellow">Moderate</Badge>
          </div>
        </div>
        <div className="glass rounded-xl p-4 border-l-4 border-l-green-500">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm font-medium text-white">Heat Stress</div>
              <div className="text-xs text-white/40">Expected next week &bull; 36°C</div>
            </div>
            <Badge variant="green">Low</Badge>
          </div>
        </div>
      </div>
    </Card>
  );
}
