import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import PageTransition from "@/components/layout/PageTransition";
import AdvisorPageClient from "./advisor-client";

export const metadata = {
  title: "AI Advisor | AgriVision AI",
};

export default function AdvisorPage() {
  return (
    <PageTransition>
      <Header />
      <main className="pt-24 pb-16">
        <AdvisorPageClient />
      </main>
      <Footer />
    </PageTransition>
  );
}
