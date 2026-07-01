import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import PageTransition from "@/components/layout/PageTransition";
import FeaturesSection from "@/components/home/Features";

export default function FeaturesPage() {
  return (
    <PageTransition>
      <Header />
      <main className="pt-24">
        <div className="section-container text-center pt-12 pb-8">
          <h1 className="text-4xl sm:text-5xl font-display font-bold mb-4">
            Powerful <span className="gradient-text">Features</span>
          </h1>
          <p className="text-white/50 max-w-2xl mx-auto">
            Everything you need to monitor, analyze, and optimize your farm
          </p>
        </div>
        <FeaturesSection />
      </main>
      <Footer />
    </PageTransition>
  );
}
