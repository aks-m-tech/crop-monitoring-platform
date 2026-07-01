import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import PageTransition from "@/components/layout/PageTransition";
import DynamicDashboard from "./dashboard-client";

export const metadata = {
  title: "Dashboard | AgriVision AI",
};

export default function DashboardPage() {
  return (
    <PageTransition>
      <Header />
      <main className="pt-24 pb-16">
        <DynamicDashboard />
      </main>
      <Footer />
    </PageTransition>
  );
}
