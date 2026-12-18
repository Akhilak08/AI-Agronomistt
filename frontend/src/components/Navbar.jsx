import { Sprout, CheckCircle2, AlertCircle, Loader2, MapPin, Languages } from "lucide-react";

export default function Navbar({ healthStatus, activeState, activeLanguage }) {
  const statusBadge = () => {
    if (healthStatus === "checking") {
      return (
        <span className="inline-flex items-center gap-1.5 rounded-full border border-stone-200 bg-stone-50 px-3 py-1 text-xs font-medium text-stone-600">
          <Loader2 className="h-3.5 w-3.5 animate-spin text-agro-600" />
          Connecting API
        </span>
      );
    }
    if (healthStatus === "ok") {
      return (
        <span className="inline-flex items-center gap-1.5 rounded-full border border-agro-200 bg-agro-50 px-3 py-1 text-xs font-medium text-agro-700">
          <CheckCircle2 className="h-3.5 w-3.5 text-agro-600" />
          API Ready
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full border border-amber-200 bg-amber-50 px-3 py-1 text-xs font-medium text-amber-800">
        <AlertCircle className="h-3.5 w-3.5 text-amber-600" />
        Backend Offline
      </span>
    );
  };

  return (
    <header className="sticky top-0 z-30 border-b border-agro-200/70 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3.5 sm:px-6">
        <a href="#overview" className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-agro-600 text-white shadow-sm">
            <Sprout className="h-5 w-5" />
          </div>
          <div>
            <p className="text-base font-bold tracking-tight text-[#17231A] sm:text-lg">
              AI Agronomist
            </p>
            <p className="text-xs font-medium text-agro-700">
              Telangana Agricultural Advisory
            </p>
          </div>
        </a>

        <nav className="hidden items-center gap-6 text-sm font-medium text-stone-600 md:flex">
          <a href="#overview" className="transition hover:text-agro-700">
            Overview
          </a>
          <a href="#crops" className="transition hover:text-agro-700">
            Crops
          </a>
          <a href="#ask" className="transition hover:text-agro-700">
            Ask Advisory
          </a>
        </nav>

        <div className="flex flex-wrap items-center gap-2">
          <span className="hidden items-center gap-1 rounded-full border border-soil-200 bg-soil-50 px-2.5 py-1 text-xs font-medium text-soil-600 sm:inline-flex">
            <MapPin className="h-3.5 w-3.5 text-agro-600" />
            {activeState}
          </span>
          <span className="hidden items-center gap-1 rounded-full border border-soil-200 bg-soil-50 px-2.5 py-1 text-xs font-medium text-soil-600 sm:inline-flex">
            <Languages className="h-3.5 w-3.5 text-agro-600" />
            {activeLanguage}
          </span>
          {statusBadge()}
        </div>
      </div>
    </header>
  );
}
