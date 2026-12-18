
import { Languages, Clock } from "lucide-react";

export default function LanguageSelector({
  languages,
  selectedLanguage,
  onSelectLanguage,
}) {
  const activeLanguage = languages.find(
    (lang) => lang.code === selectedLanguage
  );

  return (
    <div className="rounded-2xl border border-stone-200/90 bg-white p-5 shadow-xs">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-soil-100 text-soil-600">
            <Languages className="h-4 w-4" />
          </div>

          <div>
            <h2 className="text-sm font-semibold text-[#17231A]">
              Advisory Language
            </h2>
            <p className="text-xs text-stone-500">
              Choose your preferred language
            </p>
          </div>
        </div>

        {activeLanguage && (
          <span className="rounded-full bg-agro-100 px-2.5 py-0.5 text-xs font-semibold text-agro-800">
            {activeLanguage.name} Active
          </span>
        )}
      </div>

      <div className="mt-4 grid grid-cols-1 gap-2 sm:grid-cols-3">
        {languages.map((lang) => {
          const isSelected = lang.code === selectedLanguage;

          return (
            <button
              key={lang.code}
              type="button"
              disabled={!lang.enabled}
              aria-pressed={isSelected}
              onClick={() =>
                lang.enabled && onSelectLanguage(lang.code)
              }
              className={`flex flex-col items-start justify-between gap-1 rounded-xl border px-3.5 py-2.5 text-left transition ${
                lang.enabled
                  ? isSelected
                    ? "border-agro-600 bg-agro-50 text-agro-900 shadow-2xs"
                    : "border-stone-200 bg-white text-stone-700 hover:border-agro-300"
                  : "cursor-not-allowed border-stone-200/70 bg-stone-50 text-stone-400"
              }`}
            >
              <div className="flex w-full items-center justify-between gap-1">
                <span className="text-sm font-semibold">
                  {lang.name}
                </span>

                {!lang.enabled && (
                  <Clock className="h-3.5 w-3.5 text-stone-400" />
                )}
              </div>

              <div className="flex w-full items-center justify-between gap-1">
                <span className="text-xs opacity-80">
                  {lang.native_name}
                </span>

                <span
                  className={`rounded-full px-2 py-0.5 text-[10px] font-medium ${
                    lang.enabled
                      ? isSelected
                        ? "bg-agro-600 text-white"
                        : "bg-agro-100 text-agro-800"
                      : "bg-stone-200/70 text-stone-500"
                  }`}
                >
                  {lang.status_label}
                </span>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
