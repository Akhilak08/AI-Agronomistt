import { ShieldCheck, ArrowDownRight } from "lucide-react";

export default function HeroSection() {
  return (
    <section
      id="overview"
      className="relative overflow-hidden rounded-2xl border border-agro-200/80 bg-gradient-to-br from-white via-agro-50/70 to-soil-50 p-6 shadow-sm sm:p-10"
    >
      <div className="max-w-3xl space-y-4">
        <div className="inline-flex items-center gap-2 rounded-full border border-agro-200 bg-white px-3 py-1 text-xs font-semibold text-agro-700 shadow-xs">
          <ShieldCheck className="h-3.5 w-3.5 text-agro-600" />
          Evidence-Grounded Farming Guidance • Telangana Edition
        </div>

        <h1 className="text-2xl font-bold tracking-tight text-[#17231A] sm:text-3xl lg:text-4xl">
          Namaste! Smart Agricultural Guidance for Telangana Farmers
        </h1>

        <p className="text-sm leading-relaxed text-stone-600 sm:text-base lg:text-lg">
          Ask practical questions about crop cultivation, nursery timelines, soil management,
          and seasonal Kharif advisories. Every response is grounded in official ICAR
          agricultural reference documents with clear document and page citations.
        </p>

        <div className="flex flex-wrap items-center gap-3 pt-2">
          <a
            href="#ask"
            className="inline-flex items-center gap-2 rounded-xl bg-agro-600 px-5 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-agro-700"
          >
            Ask AI Agronomist
            <ArrowDownRight className="h-4 w-4" />
          </a>
          <a
            href="#crops"
            className="inline-flex items-center gap-2 rounded-xl border border-agro-200 bg-white px-5 py-2.5 text-sm font-semibold text-agro-800 transition hover:bg-agro-50"
          >
            Browse Supported Crops
          </a>
        </div>
      </div>
    </section>
  );
}
