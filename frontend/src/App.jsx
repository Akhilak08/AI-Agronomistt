
import { useEffect, useState } from "react";
import Navbar from "./components/Navbar";
import HeroSection from "./components/HeroSection";
import CropSelector from "./components/CropSelector";
import StateSelector from "./components/StateSelector";
import LanguageSelector from "./components/LanguageSelector";
import QueryPanel from "./components/QueryPanel";
import Footer from "./components/Footer";
import { askAgronomist, fetchHealth, fetchMetadata } from "./api/client";
import {
  FALLBACK_CROPS,
  FALLBACK_LANGUAGES,
  FALLBACK_STATES,
} from "./data/crops";

export default function App() {
  const [healthStatus, setHealthStatus] = useState("checking");
  const [metadataError, setMetadataError] = useState(null);

  const [crops, setCrops] = useState(FALLBACK_CROPS);
  const [states, setStates] = useState(FALLBACK_STATES);
  const [languages, setLanguages] = useState(FALLBACK_LANGUAGES);
  const [knowledgeBase, setKnowledgeBase] = useState([]);

  const [selectedCrop, setSelectedCrop] = useState(null);
  const [selectedState, setSelectedState] = useState("Telangana");
  const [selectedLanguage, setSelectedLanguage] = useState("te");

  const [loadingAnswer, setLoadingAnswer] = useState(false);
  const [chatError, setChatError] = useState(null);
  const [chatMessages, setChatMessages] = useState([]);

  useEffect(() => {
    let active = true;

    async function loadInitialData() {
      try {
        const [health, meta] = await Promise.all([
          fetchHealth(),
          fetchMetadata(),
        ]);

        if (!active) return;

        setHealthStatus(health?.status === "ok" ? "ok" : "offline");

        if (Array.isArray(meta?.crops) && meta.crops.length > 0) {
          setCrops(meta.crops);
        }

        if (Array.isArray(meta?.states) && meta.states.length > 0) {
          setStates(meta.states);
        }

        if (Array.isArray(meta?.languages) && meta.languages.length > 0) {
          setLanguages(meta.languages);
        }

        if (Array.isArray(meta?.knowledge_base)) {
          setKnowledgeBase(meta.knowledge_base);
        }

        if (meta?.default_state) {
          setSelectedState(meta.default_state);
        }

        setMetadataError(null);
      } catch (err) {
        if (!active) return;

        setHealthStatus("offline");
        setMetadataError(err.message);
      }
    }

    loadInitialData();

    return () => {
      active = false;
    };
  }, []);

  // Submit a text question with an optional crop image.
  const handleSubmitQuestion = async (questionText, imageFile = null) => {
    if (
      (!questionText?.trim() && !imageFile) ||
      loadingAnswer
    ) {
      return null;
    }

    setLoadingAnswer(true);
    setChatError(null);

    const userMessage = {
      role: "user",
      content: questionText.trim(),
      imageName: imageFile?.name || null,
      id: crypto.randomUUID(),
    };

    setChatMessages((previous) => [...previous, userMessage]);

    try {
      const data = await askAgronomist({
        question: questionText.trim(),
        crop: selectedCrop,
        state: selectedState,
        language: selectedLanguage,
        image: imageFile,
      });

      const assistantMessage = {
        role: "assistant",
        response: data,
        id: crypto.randomUUID(),
      };

      setChatMessages((previous) => [
        ...previous,
        assistantMessage,
      ]);

      return data;
    } catch (err) {
      setChatError(
        err.message || "Unable to fetch answer right now."
      );

      return null;
    } finally {
      setLoadingAnswer(false);
    }
  };

  // Clear the complete conversation.
  const handleClearChat = () => {
    if (loadingAnswer) return;

    setChatMessages([]);
    setChatError(null);
  };

  return (
    <div className="flex min-h-screen flex-col bg-[#F6F8F4]">
      <Navbar
        healthStatus={healthStatus}
        activeState={selectedState}
        activeLanguage={
          languages.find((l) => l.code === selectedLanguage)?.name ||
          "English"
        }
      />

      <main className="mx-auto w-full max-w-6xl flex-1 space-y-6 px-4 py-6 sm:px-6 sm:py-8">
        {metadataError && (
          <div
            role="status"
            className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-900 sm:text-sm"
          >
            <strong>Backend notice:</strong> {metadataError} Showing
            default Telangana crop and language configuration.
          </div>
        )}

        <HeroSection knowledgeBase={knowledgeBase} />

        <section className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <StateSelector
            states={states}
            selectedState={selectedState}
            onSelectState={setSelectedState}
          />

          <LanguageSelector
            languages={languages}
            selectedLanguage={selectedLanguage}
            onSelectLanguage={setSelectedLanguage}
          />
        </section>

        <CropSelector
          crops={crops}
          selectedCrop={selectedCrop}
          onSelectCrop={setSelectedCrop}
        />

        <QueryPanel
          selectedCrop={selectedCrop}
          selectedState={selectedState}
          selectedLanguage={selectedLanguage}
          onSubmitQuestion={handleSubmitQuestion}
          loading={loadingAnswer}
          error={chatError}
          messages={chatMessages}
          onClearChat={handleClearChat}
          onClearError={() => setChatError(null)}
        />
      </main>

      <Footer />
    </div>
  );
}
