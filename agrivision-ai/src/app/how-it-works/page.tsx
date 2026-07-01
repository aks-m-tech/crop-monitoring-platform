import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import PageTransition from "@/components/layout/PageTransition";
import HowItWorksSection from "@/components/home/HowItWorks";

export default function HowItWorksPage() {
  return (
    <PageTransition>
      <Header />
      <main className="pt-24">
        <div className="section-container text-center pt-12 pb-8">
          <h1 className="text-4xl sm:text-5xl font-display font-bold mb-4">
            How <span className="gradient-text">AgriVision AI</span> Works
          </h1>
          <p className="text-white/50 max-w-2xl mx-auto">
            From satellite data to actionable farming insights in five steps
          </p>
        </div>
        <HowItWorksSection />
      </main>
      <Footer />
    </PageTransition>
  );
}
