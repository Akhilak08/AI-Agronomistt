export default function Footer() {
  return (
    <footer className="mt-10 border-t border-agro-200/70 bg-white">
      <div className="mx-auto flex max-w-6xl flex-col items-start justify-between gap-2 px-4 py-6 text-xs text-stone-500 sm:flex-row sm:items-center sm:px-6">
        <div>
          <span className="font-semibold text-[#17231A]">
            AI Agronomist — Telangana Edition
          </span>
          <span className="mx-2 text-stone-300">•</span>
          <span>Agricultural Knowledge Assistant</span>
        </div>
        <div>
          Powered by RAG • FAISS • Sentence Transformers • Google Gemini • FastAPI + React
        </div>
      </div>
    </footer>
  );
}
