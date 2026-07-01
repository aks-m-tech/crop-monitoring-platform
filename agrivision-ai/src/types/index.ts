export interface CropData {
  id: string;
  field: string;
  cropType: string;
  growthStage: string;
  healthScore: number;
  moistureLevel: number;
  ndvi: number;
  stressLevel: "none" | "mild" | "moderate" | "severe";
  irrigationNeeded: boolean;
  daysToHarvest: number;
  plantedDate: string;
  area: number;
  coordinates: [number, number];
}

export interface WeatherData {
  temperature: number;
  humidity: number;
  rainfall: number;
  windSpeed: number;
  soilMoisture: number;
  evapotranspiration: number;
  forecast: ForecastDay[];
}

export interface ForecastDay {
  date: string;
  tempHigh: number;
  tempLow: number;
  humidity: number;
  rainfall: number;
  condition: string;
}

export interface NDVIMapPoint {
  lat: number;
  lng: number;
  ndvi: number;
  intensity: number;
}

export interface AdvisorMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
}

export interface Feature {
  title: string;
  description: string;
  icon: string;
  color: string;
  metrics: { label: string; value: string }[];
}

export interface Step {
  step: number;
  title: string;
  description: string;
}

export interface PricingPlan {
  name: string;
  price: number;
  period: string;
  description: string;
  features: string[];
  highlighted: boolean;
  cta: string;
}

export interface DashboardMetric {
  label: string;
  value: string;
  change: number;
  icon: string;
}
