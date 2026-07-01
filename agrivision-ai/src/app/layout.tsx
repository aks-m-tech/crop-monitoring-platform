import type { Metadata } from "next";
import "@/styles/globals.css";

export const metadata: Metadata = {
  title: "AgriVision AI | Intelligent Crop Monitoring Platform",
  description: "AI-powered satellite intelligence for Indian agriculture. Monitor crop health, detect stress, and optimize irrigation.",
  keywords: ["agriculture", "AI", "satellite monitoring", "crop health", "precision farming", "India"],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-gradient-to-br from-green-950 via-green-900 to-earth-900 text-white font-sans antialiased">
        {children}
      </body>
    </html>
  );
}
