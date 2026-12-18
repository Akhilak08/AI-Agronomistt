
import { useState, useRef, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import {
  Send,
  Loader2,
  AlertTriangle,
  Sparkles,
  MessageSquareText,
  RotateCcw,
  Plus,
  User,
  Sprout,
  Mic,
  ImagePlus,
  X,
  Volume2,
  Pause,
  Play,
  Square,
} from "lucide-react";
import SourceCitations from "./SourceCitations";
import { SAMPLE_QUESTIONS_BY_CROP } from "../data/crops";

const TEXT = {
  te: {
    title: "AI వ్యవసాయ సహాయకుడిని అడగండి",
    subtitle: "మీ వ్యవసాయ ప్రశ్నను తెలుగులో అడగండి. ఆధారాలతో కూడిన వ్యవసాయ సలహాలను పొందండి.",
    sampleTitle: "ఉదాహరణ ప్రశ్నలు",
    questionLabel: "వ్యవసాయ ప్రశ్న",
    placeholder: "ఉదాహరణ: తెలంగాణలో వరి నారుమడిని ఎలా సిద్ధం చేయాలి?",
    autoDetect: "ఆటోమేటిక్‌గా గుర్తించు",
    state: "ప్రాంతం",
    crop: "పంట",
    language: "భాష",
    characters: "అక్షరాలు",
    clear: "తొలగించు",
    submit: "పంపండి",
    loadingButton: "విశ్లేషిస్తోంది...",
    loadingMessage: "సంబంధిత వ్యవసాయ సమాచారాన్ని సేకరిస్తోంది...",
    errorTitle: "సలహా పొందడం సాధ్యం కాలేదు",
    detectedCrop: "గుర్తించిన పంట",
    region: "ప్రాంతం",
    newChat: "కొత్త చాట్",
    user: "మీ ప్రశ్న",
    assistant: "AI వ్యవసాయ సహాయకుడు",
    welcome: "మీ వ్యవసాయ ప్రశ్నను అడగండి. నేను అందుబాటులో ఉన్న వ్యవసాయ పత్రాల ఆధారంగా సమాధానం ఇస్తాను.",
    microphone: "మాట్లాడండి",
    listening: "వింటోంది...",
    uploadImage: "పంట చిత్రాన్ని అప్‌లోడ్ చేయండి",
    removeImage: "చిత్రాన్ని తొలగించండి",
    imageSelected: "చిత్రం ఎంపికైంది",
    imageError: "దయచేసి JPG లేదా PNG చిత్రాన్ని ఎంచుకోండి.",
    imageSizeError: "చిత్ర పరిమాణం 5 MB కంటే తక్కువగా ఉండాలి.",
    voiceError: "ఈ బ్రౌజర్‌లో వాయిస్ గుర్తింపు అందుబాటులో లేదు. Chrome ఉపయోగించండి.",
    voicePermissionError: "మైక్రోఫోన్‌ను ఉపయోగించడానికి అనుమతి ఇవ్వండి.",
    voiceGenericError: "వాయిస్ గుర్తించడంలో సమస్య వచ్చింది. మళ్లీ ప్రయత్నించండి.",
    imageOnlyQuestion: "దయచేసి ఈ పంట చిత్రాన్ని విశ్లేషించండి.",
    speak: "సమాధానం వినండి",
    pause: "ఆపండి",
    resume: "కొనసాగించండి",
    stop: "మాట్లాడటం ఆపండి",
    speechError: "ఈ బ్రౌజర్‌లో వాయిస్ అందుబాటులో లేదు.",
  },
  en: {
    title: "Ask AI Agronomist",
    subtitle: "Ask your farming question in English to receive agricultural advice with document references.",
    sampleTitle: "Sample Questions",
    questionLabel: "Agricultural Question",
    placeholder: "Example: How should I prepare a rice nursery in Telangana?",
    autoDetect: "Auto-detect",
    state: "State",
    crop: "Crop",
    language: "Language",
    characters: "characters",
    clear: "Clear",
    submit: "Send",
    loadingButton: "Analyzing...",
    loadingMessage: "Retrieving relevant agricultural information...",
    errorTitle: "Unable to get advisory response",
    detectedCrop: "Detected crop",
    region: "Region",
    newChat: "New Chat",
    user: "You",
    assistant: "AI Agronomist",
    welcome: "Ask your agricultural question. I will answer using the available agricultural documents.",
    microphone: "Speak",
    listening: "Listening...",
    uploadImage: "Upload Crop Image",
    removeImage: "Remove image",
    imageSelected: "Image selected",
    imageError: "Please select a JPG or PNG image.",
    imageSizeError: "Image size must be less than 5 MB.",
    voiceError: "Speech recognition is not supported in this browser. Please use Chrome.",
    voicePermissionError: "Please allow microphone access in your browser.",
    voiceGenericError: "Speech recognition failed. Please try again.",
    imageOnlyQuestion: "Please analyze this crop image.",
    speak: "Listen to answer",
    pause: "Pause",
    resume: "Resume",
    stop: "Stop speaking",
    speechError: "Speech playback is not supported in this browser.",
  },
};

export default function QueryPanel({
  selectedCrop,
  selectedState,
  selectedLanguage,
  onSubmitQuestion,
  loading,
  error,
  messages = [],
  onClearChat,
  onClearError,
}) {
  const [question, setQuestion] = useState("");
  const [selectedImage, setSelectedImage] = useState(null);
  const [imagePreview, setImagePreview] = useState("");
  const [isListening, setIsListening] = useState(false);

  const [currentSpeechId, setCurrentSpeechId] = useState(null);
  const [speechStatus, setSpeechStatus] = useState("idle");

  const recognitionRef = useRef(null);
  const fileInputRef = useRef(null);
  const utteranceRef = useRef(null);
  const speechTimerRef = useRef(null);
  const speechRunRef = useRef(0);

  const language = selectedLanguage === "te" ? "te" : "en";
  const t = TEXT[language];

  const sampleKey = selectedCrop || "all";

  const sampleQuestions =
    SAMPLE_QUESTIONS_BY_CROP[language]?.[sampleKey] ||
    SAMPLE_QUESTIONS_BY_CROP[language]?.all ||
    [];

  const getAnswerText = (message) => {
    if (typeof message.response?.answer === "string") {
      return message.response.answer;
    }

    if (typeof message.response?.answer?.answer === "string") {
      return message.response.answer.answer;
    }

    if (typeof message.response?.answer?.content === "string") {
      return message.response.answer.content;
    }

    if (typeof message.content === "string") {
      return message.content;
    }

    return "";
  };

  const cleanTextForSpeech = (text) => {
    return text
      .replace(/```[\s\S]*?```/g, " ")
      .replace(/!\[.*?\]\(.*?\)/g, " ")
      .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
      .replace(/^#{1,6}\s+/gm, "")
      .replace(/[*_~`]/g, "")
      .replace(/^\s*[-+]\s+/gm, "")
      .replace(/^\s*\d+\.\s+/gm, "")
      .replace(/\s+/g, " ")
      .trim();
  };

  // Stop speech safely and invalidate previous playback.
  const stopSpeaking = () => {
    speechRunRef.current += 1;

    if (speechTimerRef.current) {
      window.clearTimeout(speechTimerRef.current);
      speechTimerRef.current = null;
    }

    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }

    utteranceRef.current = null;
    setCurrentSpeechId(null);
    setSpeechStatus("idle");
  };

  // Choose the best installed voice for the selected language.
  const chooseVoice = (voices, speechLanguage) => {
    const matchingVoice = voices.find(
      (voice) =>
        voice.lang.toLowerCase() === speechLanguage.toLowerCase()
    );

    if (matchingVoice) return matchingVoice;

    if (speechLanguage === "en-IN") {
      return voices.find((voice) =>
        voice.lang.toLowerCase().startsWith("en-in")
      ) || null;
    }

    if (speechLanguage === "te-IN") {
      return voices.find((voice) =>
        voice.lang.toLowerCase().startsWith("te")
      ) || null;
    }

    return null;
  };

  // Speak an AI answer.
  const speakAnswer = (messageId, answerText) => {
    if (!("speechSynthesis" in window)) {
      alert(t.speechError);
      return;
    }

    const cleanText = cleanTextForSpeech(answerText);
    if (!cleanText) return;

    const speechId = String(messageId);

    // Invalidate and cancel previous speech.
    speechRunRef.current += 1;
    const currentRun = speechRunRef.current;

    if (speechTimerRef.current) {
      window.clearTimeout(speechTimerRef.current);
      speechTimerRef.current = null;
    }

    window.speechSynthesis.cancel();

    utteranceRef.current = null;
    setCurrentSpeechId(speechId);
    setSpeechStatus("starting");

    // A short delay prevents Chrome cancellation/start conflicts.
    speechTimerRef.current = window.setTimeout(() => {
      speechTimerRef.current = null;

      if (currentRun !== speechRunRef.current) return;

      const utterance = new SpeechSynthesisUtterance(cleanText);

      const speechLanguage = language === "te" ? "te-IN" : "en-IN";

      utterance.lang = speechLanguage;
      utterance.rate = 0.9;
      utterance.pitch = 1;
      utterance.volume = 1;

      const voices = window.speechSynthesis.getVoices();
      const selectedVoice = chooseVoice(voices, speechLanguage);

      // Prefer Indian English. If unavailable, retain en-IN locale
      // and let the browser choose its available fallback voice.
      utterance.voice = selectedVoice;

      utterance.onstart = () => {
        if (currentRun !== speechRunRef.current) return;

        setCurrentSpeechId(speechId);
        setSpeechStatus("speaking");
      };

      utterance.onend = () => {
        if (currentRun !== speechRunRef.current) return;

        utteranceRef.current = null;
        setCurrentSpeechId(null);
        setSpeechStatus("idle");
      };

      utterance.onerror = (event) => {
        if (currentRun !== speechRunRef.current) return;

        // Ignore normal cancellation/interruption events.
        if (
          event.error === "interrupted" ||
          event.error === "canceled"
        ) {
          return;
        }

        console.error("Speech playback error:", event.error);

        utteranceRef.current = null;
        setCurrentSpeechId(null);
        setSpeechStatus("idle");
      };

      utteranceRef.current = utterance;

      try {
        window.speechSynthesis.speak(utterance);
      } catch (err) {
        if (currentRun !== speechRunRef.current) return;

        console.error("Unable to start speech:", err);
        utteranceRef.current = null;
        setCurrentSpeechId(null);
        setSpeechStatus("idle");
      }
    }, 200);
  };

  const toggleSpeech = () => {
    if (!("speechSynthesis" in window)) return;

    if (window.speechSynthesis.paused) {
      window.speechSynthesis.resume();
      setSpeechStatus("speaking");
    } else if (window.speechSynthesis.speaking) {
      window.speechSynthesis.pause();
      setSpeechStatus("paused");
    }
  };

  useEffect(() => {
    return () => {
      speechRunRef.current += 1;

      if (speechTimerRef.current) {
        window.clearTimeout(speechTimerRef.current);
      }

      if (recognitionRef.current) {
        recognitionRef.current.onend = null;
        recognitionRef.current.stop();
      }

      if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  // Microphone input.
  const startVoiceInput = () => {
    if (loading || isListening) return;

    stopSpeaking();

    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      alert(t.voiceError);
      return;
    }

    try {
      const recognition = new SpeechRecognition();

      recognition.lang = language === "te" ? "te-IN" : "en-IN";
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.maxAlternatives = 1;

      recognition.onstart = () => {
        setIsListening(true);
      };

      recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;

        setQuestion((previous) =>
          previous.trim()
            ? `${previous.trim()} ${transcript}`
            : transcript
        );

        if (onClearError) onClearError();
      };

      recognition.onerror = (event) => {
        console.error("Speech recognition error:", event.error);

        if (event.error === "not-allowed") {
          alert(t.voicePermissionError);
        } else if (
          event.error !== "no-speech" &&
          event.error !== "aborted"
        ) {
          alert(t.voiceGenericError);
        }
      };

      recognition.onend = () => {
        setIsListening(false);
        recognitionRef.current = null;
      };

      recognitionRef.current = recognition;
      recognition.start();
    } catch (err) {
      console.error("Unable to start speech recognition:", err);
      setIsListening(false);
      alert(t.voiceGenericError);
    }
  };

  const stopVoiceInput = () => {
    if (recognitionRef.current) {
      recognitionRef.current.stop();
      recognitionRef.current = null;
    }

    setIsListening(false);
  };

  // Image upload and preview.
  const handleImageUpload = (event) => {
    const file = event.target.files?.[0];

    if (!file) return;

    const allowedTypes = ["image/jpeg", "image/png"];

    if (!allowedTypes.includes(file.type)) {
      alert(t.imageError);
      event.target.value = "";
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      alert(t.imageSizeError);
      event.target.value = "";
      return;
    }

    if (imagePreview) {
      URL.revokeObjectURL(imagePreview);
    }

    setSelectedImage(file);
    setImagePreview(URL.createObjectURL(file));

    if (onClearError) onClearError();
  };

  const removeImage = () => {
    if (imagePreview) {
      URL.revokeObjectURL(imagePreview);
    }

    setSelectedImage(null);
    setImagePreview("");

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    const trimmedQuestion = question.trim();

    if ((!trimmedQuestion && !selectedImage) || loading) return;

    const finalQuestion = trimmedQuestion || t.imageOnlyQuestion;
    const imageToSubmit = selectedImage;

    if (isListening) stopVoiceInput();

    stopSpeaking();

    if (onClearError) onClearError();

    try {
      await onSubmitQuestion(finalQuestion, imageToSubmit);

      setQuestion("");
      removeImage();
    } catch (err) {
      console.error("Question submission failed:", err);
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      event.currentTarget.form?.requestSubmit();
    }
  };

  const handleSampleClick = async (sampleText) => {
    if (loading) return;

    stopSpeaking();
    setQuestion("");

    if (onClearError) onClearError();

    try {
      await onSubmitQuestion(sampleText);
    } catch (err) {
      console.error("Sample question submission failed:", err);
    }
  };

  const handleNewChat = () => {
    if (loading) return;

    stopSpeaking();

    setQuestion("");
    removeImage();

    if (isListening) stopVoiceInput();

    if (onClearError) onClearError();

    if (onClearChat) onClearChat();
  };

  return (
    <section id="ask" className="space-y-5">
      <div className="rounded-2xl border border-stone-200/90 bg-white p-5 shadow-xs sm:p-6">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 className="flex items-center gap-2 text-lg font-bold text-[#17231A] sm:text-xl">
              <MessageSquareText className="h-5 w-5 text-agro-600" />
              {t.title}
            </h2>

            <p className="mt-1 text-sm text-stone-600">
              {t.subtitle}
            </p>
          </div>

          <button
            type="button"
            onClick={handleNewChat}
            disabled={loading || messages.length === 0}
            className="inline-flex items-center gap-2 rounded-xl border border-agro-200 bg-agro-50 px-3.5 py-2 text-xs font-semibold text-agro-800 transition hover:bg-agro-100 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Plus className="h-4 w-4" />
            {t.newChat}
          </button>
        </div>

        <div className="mt-4 flex flex-wrap items-center gap-2 text-xs">
          <span className="rounded-full border border-agro-200 bg-agro-50 px-3 py-1 font-medium text-agro-800">
            {t.state}: {selectedState}
          </span>

          <span className="rounded-full border border-soil-200 bg-soil-50 px-3 py-1 font-medium text-soil-600">
            {t.crop}:{" "}
            {selectedCrop
              ? selectedCrop.charAt(0).toUpperCase() + selectedCrop.slice(1)
              : t.autoDetect}
          </span>

          <span className="rounded-full border border-stone-200 bg-stone-50 px-3 py-1 font-medium text-stone-700">
            {t.language}: {language === "te" ? "తెలుగు" : "English"}
          </span>
        </div>

        <div className="mt-5">
          <p className="mb-2 flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-stone-500">
            <Sparkles className="h-3.5 w-3.5 text-agro-600" />
            {t.sampleTitle}
          </p>

          <div className="flex flex-wrap gap-2">
            {sampleQuestions.map((sample) => (
              <button
                key={sample}
                type="button"
                disabled={loading}
                onClick={() => handleSampleClick(sample)}
                className="rounded-full border border-agro-200 bg-agro-50/70 px-3 py-1.5 text-left text-xs font-medium text-agro-800 transition hover:border-agro-400 hover:bg-agro-100 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {sample}
              </button>
            ))}
          </div>
        </div>

        <form onSubmit={handleSubmit} className="mt-5 space-y-3">
          <label htmlFor="agronomist-question" className="sr-only">
            {t.questionLabel}
          </label>

          <textarea
            id="agronomist-question"
            rows={3}
            maxLength={2000}
            value={question}
            onKeyDown={handleKeyDown}
            onChange={(e) => {
              setQuestion(e.target.value);
              if (error && onClearError) onClearError();
            }}
            placeholder={t.placeholder}
            disabled={loading}
            className="w-full resize-y rounded-xl border border-stone-300 bg-[#FAFBF9] px-4 py-3 text-sm text-[#17231A] placeholder:text-stone-400 focus:border-agro-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-agro-500/20 disabled:opacity-60"
          />

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={isListening ? stopVoiceInput : startVoiceInput}
              disabled={loading}
              className={`inline-flex items-center gap-2 rounded-xl border px-3.5 py-2 text-xs font-semibold transition disabled:opacity-50 ${
                isListening
                  ? "border-red-300 bg-red-50 text-red-700"
                  : "border-agro-200 bg-agro-50 text-agro-800 hover:bg-agro-100"
              }`}
            >
              <Mic className="h-4 w-4" />
              {isListening ? t.listening : t.microphone}
            </button>

            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-xl border border-soil-200 bg-soil-50 px-3.5 py-2 text-xs font-semibold text-soil-700 transition hover:bg-soil-100 disabled:opacity-50"
            >
              <ImagePlus className="h-4 w-4" />
              {t.uploadImage}
            </button>

            <input
              ref={fileInputRef}
              type="file"
              accept="image/jpeg,image/png"
              onChange={handleImageUpload}
              className="hidden"
              disabled={loading}
            />
          </div>

          {imagePreview && (
            <div className="rounded-xl border border-agro-200 bg-agro-50/40 p-3">
              <div className="mb-2 flex items-center justify-between gap-2">
                <span className="text-xs font-semibold text-agro-800">
                  {t.imageSelected}: {selectedImage?.name}
                </span>

                <button
                  type="button"
                  onClick={removeImage}
                  disabled={loading}
                  aria-label={t.removeImage}
                  title={t.removeImage}
                  className="rounded-lg p-1.5 text-red-600 transition hover:bg-red-50 disabled:opacity-50"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>

              <img
                src={imagePreview}
                alt="Selected crop"
                className="max-h-56 max-w-full rounded-lg border border-stone-200 object-contain"
              />
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs text-stone-500">
              {question.length}/2000 {t.characters}
              <span className="ml-2 hidden sm:inline">
                Enter to send · Shift + Enter for new line
              </span>
            </span>

            <div className="flex items-center gap-2">
              {(question || selectedImage) && (
                <button
                  type="button"
                  disabled={loading}
                  onClick={() => {
                    setQuestion("");
                    removeImage();
                    if (onClearError) onClearError();
                  }}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-stone-200 bg-white px-3.5 py-2 text-xs font-semibold text-stone-600 transition hover:bg-stone-50 disabled:opacity-50"
                >
                  <RotateCcw className="h-3.5 w-3.5" />
                  {t.clear}
                </button>
              )}

              <button
                type="submit"
                disabled={loading || (!question.trim() && !selectedImage)}
                className="inline-flex items-center gap-2 rounded-xl bg-agro-600 px-5 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-agro-700 disabled:cursor-not-allowed disabled:bg-agro-600/50"
              >
                {loading ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    {t.loadingButton}
                  </>
                ) : (
                  <>
                    <Send className="h-4 w-4" />
                    {t.submit}
                  </>
                )}
              </button>
            </div>
          </div>
        </form>

        {error && (
          <div
            role="alert"
            className="mt-4 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800"
          >
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-red-600" />

            <div>
              <p className="font-semibold">{t.errorTitle}</p>
              <p className="mt-0.5 text-xs sm:text-sm">{error}</p>
            </div>
          </div>
        )}
      </div>

      {messages.length > 0 && (
        <div className="space-y-4">
          {messages.map((message) => {
            const isUser = message.role === "user";
            const answerText = isUser ? "" : getAnswerText(message);
            const messageId = String(message.id);
            const isCurrentSpeech = currentSpeechId === messageId;

            return (
              <article
                key={message.id}
                className={`rounded-2xl border p-5 shadow-xs sm:p-6 ${
                  isUser
                    ? "border-stone-200 bg-[#FAFBF9]"
                    : "border-agro-200 bg-white"
                }`}
              >
                <div className="flex flex-wrap items-center gap-2 border-b border-stone-100 pb-3">
                  <div
                    className={`flex h-8 w-8 items-center justify-center rounded-full ${
                      isUser
                        ? "bg-stone-200 text-stone-700"
                        : "bg-agro-100 text-agro-700"
                    }`}
                  >
                    {isUser ? (
                      <User className="h-4 w-4" />
                    ) : (
                      <Sprout className="h-4 w-4" />
                    )}
                  </div>

                  <h3 className="text-sm font-bold text-[#17231A]">
                    {isUser ? t.user : t.assistant}
                  </h3>

                  {!isUser && message.response?.detected_crop && (
                    <span className="ml-auto rounded-full bg-agro-100 px-2.5 py-1 text-xs font-semibold capitalize text-agro-800">
                      {t.detectedCrop}: {message.response.detected_crop}
                    </span>
                  )}
                </div>

                {isUser ? (
                  <p className="mt-4 whitespace-pre-wrap text-sm leading-relaxed text-stone-700">
                    {message.content}
                  </p>
                ) : (
                  <>
                    <div className="mt-4 space-y-3 text-sm leading-relaxed text-stone-700 [&_h1]:text-lg [&_h1]:font-bold [&_h1]:text-[#17231A] [&_h2]:mt-4 [&_h2]:text-base [&_h2]:font-bold [&_h2]:text-[#17231A] [&_h3]:mt-3 [&_h3]:text-sm [&_h3]:font-bold [&_h3]:text-agro-800 [&_hr]:my-3 [&_hr]:border-stone-200 [&_li]:ml-5 [&_li]:list-disc [&_li]:py-0.5 [&_p]:leading-relaxed [&_strong]:font-semibold [&_strong]:text-[#17231A] [&_ul]:space-y-1">
                      <ReactMarkdown>{answerText}</ReactMarkdown>
                    </div>

                    {answerText && (
                      <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-stone-100 pt-3">
                        {!isCurrentSpeech && (
                          <button
                            type="button"
                            onClick={() => speakAnswer(message.id, answerText)}
                            className="inline-flex items-center gap-2 rounded-lg border border-agro-200 bg-agro-50 px-3 py-2 text-xs font-semibold text-agro-800 transition hover:bg-agro-100"
                            title={t.speak}
                          >
                            <Volume2 className="h-4 w-4" />
                            {t.speak}
                          </button>
                        )}

                        {isCurrentSpeech && (
                          <>
                            <button
                              type="button"
                              onClick={toggleSpeech}
                              disabled={speechStatus === "starting"}
                              className="inline-flex items-center gap-2 rounded-lg border border-agro-200 bg-agro-50 px-3 py-2 text-xs font-semibold text-agro-800 transition hover:bg-agro-100 disabled:opacity-60"
                            >
                              {speechStatus === "paused" ? (
                                <>
                                  <Play className="h-4 w-4" />
                                  {t.resume}
                                </>
                              ) : (
                                <>
                                  <Pause className="h-4 w-4" />
                                  {t.pause}
                                </>
                              )}
                            </button>

                            <button
                              type="button"
                              onClick={stopSpeaking}
                              className="inline-flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs font-semibold text-red-700 transition hover:bg-red-100"
                            >
                              <Square className="h-3.5 w-3.5" />
                              {t.stop}
                            </button>
                          </>
                        )}
                      </div>
                    )}

                    {message.response?.state && (
                      <p className="mt-3 text-xs text-stone-500">
                        {t.region}: {message.response.state}
                      </p>
                    )}

                    {message.response?.sources && (
                      <SourceCitations sources={message.response.sources} />
                    )}
                  </>
                )}
              </article>
            );
          })}
        </div>
      )}

      {messages.length === 0 && !loading && (
        <div className="rounded-2xl border border-dashed border-agro-200 bg-agro-50/40 p-6 text-center">
          <Sprout className="mx-auto h-8 w-8 text-agro-600" />

          <p className="mt-3 text-sm font-medium text-agro-900">
            {t.welcome}
          </p>
        </div>
      )}

      {loading && (
        <div className="rounded-2xl border border-agro-200 bg-white p-6 shadow-xs">
          <div className="flex items-center gap-3 text-sm font-medium text-agro-800">
            <Loader2 className="h-5 w-5 animate-spin text-agro-600" />
            {t.loadingMessage}
          </div>

          <div className="mt-4 animate-pulse space-y-2.5">
            <div className="h-3.5 w-3/4 rounded bg-stone-200" />
            <div className="h-3.5 w-full rounded bg-stone-100" />
            <div className="h-3.5 w-5/6 rounded bg-stone-100" />
          </div>
        </div>
      )}
    </section>
  );
}
