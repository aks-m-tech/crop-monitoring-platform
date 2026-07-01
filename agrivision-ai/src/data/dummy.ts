import type { CropData, WeatherData, Feature, Step, PricingPlan, DashboardMetric, AdvisorMessage, NDVIMapPoint } from "@/types";

export const crops: CropData[] = [
  { id: "C001", field: "North Field A", cropType: "Rice", growthStage: "Flowering", healthScore: 92, moistureLevel: 75, ndvi: 0.82, stressLevel: "none", irrigationNeeded: false, daysToHarvest: 45, plantedDate: "2024-01-15", area: 12.5, coordinates: [28.61, 77.23] },
  { id: "C002", field: "East Field B", cropType: "Wheat", growthStage: "Vegetative", healthScore: 78, moistureLevel: 55, ndvi: 0.65, stressLevel: "mild", irrigationNeeded: true, daysToHarvest: 72, plantedDate: "2024-02-01", area: 8.3, coordinates: [28.65, 77.28] },
  { id: "C003", field: "South Field C", cropType: "Cotton", growthStage: "Maturity", healthScore: 65, moistureLevel: 35, ndvi: 0.42, stressLevel: "moderate", irrigationNeeded: true, daysToHarvest: 18, plantedDate: "2023-11-20", area: 15.0, coordinates: [28.58, 77.19] },
  { id: "C004", field: "West Field D", cropType: "Soybean", growthStage: "Seedling", healthScore: 85, moistureLevel: 68, ndvi: 0.71, stressLevel: "none", irrigationNeeded: false, daysToHarvest: 95, plantedDate: "2024-03-10", area: 6.7, coordinates: [28.63, 77.15] },
  { id: "C005", field: "Central Field E", cropType: "Maize", growthStage: "Flowering", healthScore: 55, moistureLevel: 22, ndvi: 0.28, stressLevel: "severe", irrigationNeeded: true, daysToHarvest: 60, plantedDate: "2024-01-28", area: 10.2, coordinates: [28.60, 77.25] },
  { id: "C006", field: "North Ridge", cropType: "Rice", growthStage: "Maturity", healthScore: 88, moistureLevel: 70, ndvi: 0.78, stressLevel: "none", irrigationNeeded: false, daysToHarvest: 15, plantedDate: "2023-12-05", area: 9.8, coordinates: [28.68, 77.30] },
  { id: "C007", field: "River Bank", cropType: "Wheat", growthStage: "Flowering", healthScore: 72, moistureLevel: 48, ndvi: 0.58, stressLevel: "mild", irrigationNeeded: true, daysToHarvest: 50, plantedDate: "2024-01-05", area: 11.5, coordinates: [28.55, 77.22] },
  { id: "C008", field: "Hill Slope", cropType: "Cotton", growthStage: "Vegetative", healthScore: 45, moistureLevel: 18, ndvi: 0.22, stressLevel: "severe", irrigationNeeded: true, daysToHarvest: 85, plantedDate: "2024-02-20", area: 5.3, coordinates: [28.67, 77.10] },
];

export const weatherData: WeatherData = {
  temperature: 32,
  humidity: 65,
  rainfall: 12.5,
  windSpeed: 8.2,
  soilMoisture: 45,
  evapotranspiration: 4.8,
  forecast: [
    { date: "2024-06-21", tempHigh: 34, tempLow: 24, humidity: 62, rainfall: 5, condition: "Partly Cloudy" },
    { date: "2024-06-22", tempHigh: 36, tempLow: 26, humidity: 58, rainfall: 2, condition: "Sunny" },
    { date: "2024-06-23", tempHigh: 33, tempLow: 23, humidity: 70, rainfall: 15, condition: "Thunderstorms" },
    { date: "2024-06-24", tempHigh: 31, tempLow: 22, humidity: 75, rainfall: 25, condition: "Rain" },
    { date: "2024-06-25", tempHigh: 32, tempLow: 23, humidity: 68, rainfall: 8, condition: "Cloudy" },
    { date: "2024-06-26", tempHigh: 35, tempLow: 25, humidity: 55, rainfall: 0, condition: "Sunny" },
    { date: "2024-06-27", tempHigh: 34, tempLow: 24, humidity: 60, rainfall: 3, condition: "Partly Cloudy" },
  ],
};

export const ndviData: NDVIMapPoint[] = Array.from({ length: 50 }, (_, i) => ({
  lat: 28.55 + Math.random() * 0.2,
  lng: 77.10 + Math.random() * 0.3,
  ndvi: 0.1 + Math.random() * 0.8,
  intensity: 0.2 + Math.random() * 0.8,
}));

export const features: Feature[] = [
  { title: "Crop Type Classification", description: "AI-powered identification of crop types from satellite imagery with 99% accuracy, supporting rice, wheat, cotton, soybean, and maize.", icon: "ScanLine", color: "from-emerald-500 to-green-600", metrics: [{ label: "Accuracy", value: "99%" }, { label: "Crops", value: "5+" }, { label: "Response", value: "<2s" }] },
  { title: "Growth Stage Detection", description: "Real-time monitoring of crop phenology from seedling to harvest, enabling precise timing for irrigation and fertilizer application.", icon: "Sprout", color: "from-green-500 to-emerald-600", metrics: [{ label: "Stages", value: "4" }, { label: "Precision", value: "96%" }, { label: "Update", value: "Daily" }] },
  { title: "Moisture Stress Detection", description: "Early detection of water stress through analysis of thermal infrared bands and NDWI indices, preventing yield loss.", icon: "Droplets", color: "from-blue-500 to-cyan-600", metrics: [{ label: "Early Warning", value: "7 days" }, { label: "Accuracy", value: "94%" }, { label: "Coverage", value: "100%" }] },
  { title: "Irrigation Advisory", description: "Smart irrigation recommendations based on soil moisture, weather forecast, crop type, and growth stage optimization algorithms.", icon: "Droplet", color: "from-teal-500 to-emerald-600", metrics: [{ label: "Water Saved", value: "35%" }, { label: "Yield Gain", value: "22%" }, { label: "Coverage", value: "All" }] },
  { title: "Weather Intelligence", description: "Hyperlocal weather forecasting integrated with crop models for proactive farm management decisions.", icon: "CloudSun", color: "from-amber-500 to-orange-600", metrics: [{ label: "Accuracy", value: "92%" }, { label: "Forecast", value: "7 days" }, { label: "Resolution", value: "1km" }] },
  { title: "Yield Prediction", description: "ML-based yield forecasting using historical data, current crop health, weather patterns, and satellite imagery analysis.", icon: "TrendingUp", color: "from-purple-500 to-violet-600", metrics: [{ label: "Accuracy", value: "93%" }, { label: "Lead Time", value: "30 days" }, { label: "Crops", value: "All" }] },
  { title: "Satellite Monitoring", description: "Continuous monitoring via Sentinel-1 SAR and Sentinel-2 multispectral imagery with automated anomaly detection.", icon: "Satellite", color: "from-sky-500 to-blue-600", metrics: [{ label: "Frequency", value: "5 days" }, { label: "Resolution", value: "10m" }, { label: "Bands", value: "13" }] },
];

export const steps: Step[] = [
  { step: 1, title: "Satellite Data Collection", description: "Automated ingestion of Sentinel-1 SAR and Sentinel-2 multispectral imagery from Copernicus Data Space and Google Earth Engine." },
  { step: 2, title: "AI Processing Pipeline", description: "Advanced deep learning models process raw satellite data to compute vegetation indices and extract meaningful crop parameters." },
  { step: 3, title: "Crop Analysis", description: "Classification algorithms identify crop types, determine growth stages, and assess overall crop health across all monitored fields." },
  { step: 4, title: "Stress Detection", description: "Multi-sensor fusion detects moisture stress, nutrient deficiencies, and pest infestations before visible symptoms appear." },
  { step: 5, title: "Irrigation Recommendations", description: "Actionable AI-driven irrigation schedules delivered via dashboard and mobile alerts, optimized for water conservation." },
];

export const pricingPlans: PricingPlan[] = [
  { name: "Starter", price: 0, period: "month", description: "Perfect for small farms exploring AI-driven agriculture.", features: ["Up to 10 hectares", "Basic NDVI monitoring", "7-day weather forecast", "Email support", "Monthly reports", "Mobile app access"], highlighted: false, cta: "Get Started Free" },
  { name: "Professional", price: 4999, period: "month", description: "For medium-scale farms needing comprehensive crop intelligence.", features: ["Up to 100 hectares", "Advanced NDVI & SAR analysis", "Growth stage detection", "Irrigation advisory", "Stress alerts", "API access", "Priority support", "Custom reports"], highlighted: true, cta: "Start Free Trial" },
  { name: "Enterprise", price: 19999, period: "month", description: "For large agricultural operations and agribusinesses.", features: ["Unlimited hectares", "Full satellite pipeline", "Custom model training", "Yield prediction", "Weather intelligence", "Dedicated account manager", "SLA guarantee", "On-premise deployment", "24/7 support", "Team training"], highlighted: false, cta: "Contact Sales" },
];

export const dashboardMetrics: DashboardMetric[] = [
  { label: "Total Fields", value: "8", change: 0, icon: "Map" },
  { label: "Crop Health Avg", value: "72%", change: 5, icon: "Heart" },
  { label: "Moisture Avg", value: "49%", change: -3, icon: "Droplets" },
  { label: "Irrigation Alert", value: "4", change: 2, icon: "AlertTriangle" },
  { label: "Water Saved", value: "35%", change: 12, icon: "Leaf" },
  { label: "Est. Yield", value: "2.4T", change: 8, icon: "TrendingUp" },
];

export const advisorMessages: AdvisorMessage[] = [
  { id: "1", role: "assistant", content: "Welcome to AgriVision AI Advisor! I'm your personal agronomy assistant. I can help with irrigation planning, fertilizer recommendations, pest management, and crop health optimization. How can I help you today?", timestamp: new Date("2024-06-20T08:00:00") },
  { id: "2", role: "user", content: "What irrigation schedule do you recommend for my wheat field (East Field B)?", timestamp: new Date("2024-06-20T08:05:00") },
  { id: "3", role: "assistant", content: "Based on the current analysis of **East Field B**:\n\n**Crop:** Wheat (Vegetative Stage)\n**Soil Moisture:** 55% (below optimal)\n**7-Day Forecast:** Mix of sun and rain\n\n**Recommendation:**\n- Apply **30mm irrigation tomorrow morning** before temperatures rise\n- Next irrigation in **5-7 days** depending on forecast rainfall\n- Current moisture stress is **mild** — early action recommended\n- Consider using **drip irrigation** to maximize efficiency\n\nWould you like me to adjust this based on your water availability?", timestamp: new Date("2024-06-20T08:05:30") },
];

export const teamMembers = [
  { name: "Dr. Arjun Sharma", role: "Chief Agronomist", bio: "20+ years in precision agriculture and crop science. Former ICAR senior scientist.", image: "" },
  { name: "Priya Patel", role: "Head of AI", bio: "ML researcher specializing in remote sensing and computer vision. PhD from IIT Bombay.", image: "" },
  { name: "Rajesh Verma", role: "Satellite Engineer", bio: "Expert in SAR and multispectral imagery processing. Former ISRO engineer.", image: "" },
  { name: "Anika Singh", role: "Product Director", bio: "Building agritech products that serve millions of farmers across India.", image: "" },
];

export const testimonials = [
  { name: "Suresh Kumar", role: "Rice Farmer, Punjab", content: "AgriVision AI helped me reduce water usage by 40% while increasing yield by 25%. The stress detection alerts saved my crop from a pest outbreak.", rating: 5 },
  { name: "Lakshmi Devi", role: "Cotton Farmer, Maharashtra", content: "The irrigation advisor is like having an expert agronomist in my pocket. My input costs have dropped significantly.", rating: 5 },
  { name: "Ramesh Patel", role: "Farm Manager, Gujarat", content: "Managing 500 hectares was overwhelming until we deployed AgriVision. Now I get real-time insights for every field.", rating: 5 },
];

export const faqItems = [
  { q: "How accurate is the crop classification?", a: "Our AI models achieve 99% accuracy for major Indian crops including rice, wheat, cotton, soybean, and maize." },
  { q: "How often is satellite data updated?", a: "Sentinel-2 provides new imagery every 5 days at 10m resolution. Sentinel-1 SAR data is available every 6 days regardless of cloud cover." },
  { q: "Do I need internet connectivity in my field?", a: "The dashboard works online, but our mobile app supports offline mode with sync when connectivity is available." },
  { q: "Can I integrate my own weather station data?", a: "Yes, our platform supports API integration with personal weather stations for hyperlocal accuracy." },
  { q: "What areas do you cover?", a: "Currently serving all agricultural regions across India with expansion to Southeast Asia planned for 2025." },
];
