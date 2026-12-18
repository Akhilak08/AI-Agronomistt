import { Check, Leaf } from "lucide-react";

export default function CropSelector({ crops, selectedCrop, onSelectCrop }) {
  return (
    <section id="crops" className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="flex items-center gap-2 text-lg font-bold text-[#17231A] sm:text-xl">
            <Leaf className="h-5 w-5 text-agro-600" />
            Select a Supported Crop
          </h2>
          <p className="text-sm text-stone-600">
            Choose a crop to focus your advisory question, or leave unselected for automatic detection.
          </p>
        </div>

        <button
          type="button"
          onClick={() => onSelectCrop(null)}
          className={`rounded-xl border px-3.5 py-1.5 text-xs font-semibold transition ${
            selectedCrop === null
              ? "border-agro-600 bg-agro-600 text-white"
              : "border-stone-300 bg-white text-stone-700 hover:border-agro-400"
          }`}
        >
          All Crops (Auto-detect)
        </button>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5">
        {crops.map((crop) => {
          const isSelected = selectedCrop === crop.id;
          return (
            <button
              key={crop.id}
              type="button"
              onClick={() => onSelectCrop(isSelected ? null : crop.id)}
              aria-pressed={isSelected}
              className={`group relative flex flex-col items-start rounded-2xl border p-4 text-left transition ${
                isSelected
                  ? "border-agro-600 bg-agro-50 shadow-sm ring-1 ring-agro-500/30"
                  : "border-stone-200 bg-white hover:border-agro-300 hover:bg-agro-50/30"
              }`}
            >
              <div className="flex w-full items-center justify-between">
                <span className="text-2xl" role="img" aria-label={crop.name}>
                  {crop.emoji}
                </span>
                {isSelected && (
                  <span className="flex h-5 w-5 items-center justify-center rounded-full bg-agro-600 text-white">
                    <Check className="h-3 w-3" />
                  </span>
                )}
              </div>
              <h3 className="mt-3 text-base font-bold text-[#17231A]">
                {crop.name}
              </h3>
              <p className="mt-1 text-xs leading-relaxed text-stone-600">
                {crop.description}
              </p>
            </button>
          );
        })}
      </div>
    </section>
  );
}
