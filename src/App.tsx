import Navbar from "./components/Navbar";
import Hero from "./components/Hero";
import MarketPreview from "./components/MarketPreview";
import FeaturedKnives from "./components/FeaturedKnives";
import Categories from "./components/Categories";
import Features from "./components/Features";
import HowItWorks from "./components/HowItWorks";
import Statistics from "./components/Statistics";
import Technology from "./components/Technology";
import FAQ from "./components/FAQ";
import CTA from "./components/CTA";
import Footer from "./components/Footer";

export default function App() {
  return (
    <>
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:fixed focus:top-4 focus:left-4 focus:z-[100] focus:bg-accent focus:px-4 focus:py-2 focus:rounded-lg"
      >
        Asosiy kontentga o'tish
      </a>
      <Navbar />
      <main id="main">
        <Hero />
        <MarketPreview />
        <FeaturedKnives />
        <Categories />
        <Features />
        <HowItWorks />
        <Statistics />
        <Technology />
        <FAQ />
        <CTA />
      </main>
      <Footer />
    </>
  );
}
