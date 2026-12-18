import { FileText, ChevronDown, ChevronUp } from "lucide-react";
import { useState } from "react";

export default function SourceCitations({ sources }) {
  const [expanded, setExpanded] = useState(true);

  if (!sources || sources.length === 0) {
    return null;
  }

  return (
    <div className="mt-5 rounded-xl border border-soil-200 bg-soil-50/80 p-4">
      <button
        type="button"
        onClick={() => setExpanded((prev) => !prev)}
        className="flex w-full items-center justify-between text-left"
      >
        <div className="flex items-center gap-2">
          <FileText className="h-4 w-4 text-agro-700" />
          <span className="text-sm font-semibold text-[#17231A]">
            Document Sources & Page References ({sources.length})
          </span>
        </div>
        {expanded ? (
          <ChevronUp className="h-4 w-4 text-stone-500" />
        ) : (
          <ChevronDown className="h-4 w-4 text-stone-500" />
        )}
      </button>

      {expanded && (
        <div className="mt-3 grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
          {sources.map((src, index) => (
            <div
              key={`${src.source}-${src.page}-${index}`}
              className="rounded-lg border border-soil-200 bg-white p-3 shadow-2xs"
            >
              <p className="line-clamp-2 text-xs font-semibold text-[#17231A]">
                {src.source || "Unknown Document"}
              </p>
              <div className="mt-2 flex flex-wrap items-center gap-1.5 text-[11px]">
                <span className="rounded-md bg-agro-100 px-2 py-0.5 font-semibold text-agro-800">
                  Page {src.page ?? "N/A"}
                </span>
                {src.state && (
                  <span className="rounded-md bg-stone-100 px-2 py-0.5 font-medium text-stone-700">
                    {src.state}
                  </span>
                )}
                {typeof src.similarity === "number" && (
                  <span className="rounded-md bg-soil-100 px-2 py-0.5 font-medium text-soil-600">
                    Match {(src.similarity * 100).toFixed(1)}%
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
