import { MapPin, Lock } from "lucide-react";

export default function StateSelector({ states, selectedState, onSelectState }) {
  return (
    <div className="rounded-2xl border border-stone-200/90 bg-white p-5 shadow-xs">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-agro-100 text-agro-700">
            <MapPin className="h-4 w-4" />
          </div>
          <div>
            <h2 className="text-sm font-semibold text-[#17231A]">Region / State</h2>
            <p className="text-xs text-stone-500">Regional advisory coverage</p>
          </div>
        </div>
        <span className="rounded-full bg-agro-100 px-2.5 py-0.5 text-xs font-semibold text-agro-800">
          Telangana Active
        </span>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-2 sm:grid-cols-2">
        {states.map((stateItem) => {
          const isSelected = stateItem.name === selectedState;
          return (
            <button
              key={stateItem.id}
              type="button"
              disabled={!stateItem.enabled}
              onClick={() => stateItem.enabled && onSelectState(stateItem.name)}
              className={`flex items-center justify-between rounded-xl border px-3.5 py-2.5 text-left text-sm transition ${
                stateItem.enabled
                  ? isSelected
                    ? "border-agro-600 bg-agro-50 font-semibold text-agro-800 shadow-2xs"
                    : "border-stone-200 bg-white text-stone-700 hover:border-agro-300"
                  : "cursor-not-allowed border-stone-200/70 bg-stone-50 text-stone-400"
              }`}
            >
              <span>{stateItem.name}</span>
              {stateItem.enabled ? (
                <span className="rounded-full bg-agro-600 px-2 py-0.5 text-[11px] font-medium text-white">
                  {stateItem.status_label}
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 rounded-full bg-stone-200/70 px-2 py-0.5 text-[11px] font-medium text-stone-500">
                  <Lock className="h-3 w-3" />
                  {stateItem.status_label}
                </span>
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
}
