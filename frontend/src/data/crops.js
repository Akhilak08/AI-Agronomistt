
export const FALLBACK_CROPS = [
  {
    id: "paddy",
    name: "Paddy",
    description: "Rice cultivation & nursery management",
    emoji: "🌾",
  },
  {
    id: "cotton",
    name: "Cotton",
    description: "Fibre crop & bollworm advisories",
    emoji: "🌱",
  },
  {
    id: "maize",
    name: "Maize",
    description: "Cereal crop cultivation & pest care",
    emoji: "🌽",
  },
  {
    id: "chilli",
    name: "Chilli",
    description: "Spice crop management & advisories",
    emoji: "🌶️",
  },
  {
    id: "turmeric",
    name: "Turmeric",
    description: "Rhizome crop cultivation practices",
    emoji: "🟠",
  },
];

export const FALLBACK_STATES = [
  { id: "telangana", name: "Telangana", enabled: true, status_label: "Active" },
  { id: "andhra_pradesh", name: "Andhra Pradesh", enabled: false, status_label: "Coming Soon" },
  { id: "karnataka", name: "Karnataka", enabled: false, status_label: "Coming Soon" },
  { id: "maharashtra", name: "Maharashtra", enabled: false, status_label: "Coming Soon" },
];

export const FALLBACK_LANGUAGES = [
  { code: "te", name: "Telugu", native_name: "తెలుగు", enabled: true, status_label: "Active" },
  { code: "en", name: "English", native_name: "English", enabled: true, status_label: "Active" },
  { code: "hi", name: "Hindi", native_name: "हिन्दी", enabled: false, status_label: "Coming Soon" },
];

export const SAMPLE_QUESTIONS_BY_CROP = {
  en: {
    all: [
      "What are the recommended paddy cultivation practices in Telangana?",
      "What Kharif advisories apply to cotton in Telangana?",
      "How should maize crop be managed during Kharif season?",
    ],
    paddy: [
      "What is the recommended nursery sowing window for paddy in Telangana?",
      "Which paddy varieties are advised for Telangana Kharif?",
      "How is direct seeded rice practiced in Telangana?",
    ],
    cotton: [
      "What are the cotton cultivation advisories for Telangana?",
      "How can farmers manage pink bollworm risk in cotton?",
    ],
    maize: [
      "What are the recommended Kharif maize practices in Telangana?",
      "What spacing and crop management practices are advised for maize?",
    ],
    chilli: [
      "What Kharif advisories are available for chilli in Telangana?",
      "What nursery and field management practices support healthy chilli crops?",
    ],
    turmeric: [
      "What turmeric cultivation practices are recommended for Telangana?",
      "How should turmeric rhizomes be managed during Kharif?",
    ],
  },

  te: {
    all: [
      "తెలంగాణలో వరి సాగుకు అనుసరించాల్సిన పద్ధతులు ఏమిటి?",
      "తెలంగాణలో పత్తి పంటకు ఎలాంటి సూచనలు ఉన్నాయి?",
      "ఖరీఫ్ సీజన్‌లో మొక్కజొన్న పంటను ఎలా నిర్వహించాలి?",
    ],
    paddy: [
      "తెలంగాణలో వరి నారుమడిని ఎప్పుడు సిద్ధం చేయాలి?",
      "తెలంగాణ ఖరీఫ్‌కు అనుకూలమైన వరి రకాలు ఏమిటి?",
      "వెదజల్లే పద్ధతిలో వరి సాగు ఎలా చేయాలి?",
    ],
    cotton: [
      "తెలంగాణలో పత్తి సాగుకు సంబంధించిన సూచనలు ఏమిటి?",
      "పత్తి పంటలో గులాబీ రంగు కాయతొలుచు పురుగు నివారణకు ఏ జాగ్రత్తలు తీసుకోవాలి?",
    ],
    maize: [
      "తెలంగాణలో ఖరీఫ్ మొక్కజొన్న సాగు పద్ధతులు ఏమిటి?",
      "మొక్కజొన్న పంటలో మొక్కల మధ్య దూరం ఎంత ఉండాలి?",
    ],
    chilli: [
      "తెలంగాణలో మిరప సాగుకు సంబంధించిన సూచనలు ఏమిటి?",
      "మిరప నారుమడి మరియు పొలం నిర్వహణ ఎలా చేయాలి?",
    ],
    turmeric: [
      "తెలంగాణలో పసుపు సాగు పద్ధతులు ఏమిటి?",
      "ఖరీఫ్ సమయంలో పసుపు విత్తన దుంపలను ఎలా నిర్వహించాలి?",
    ],
  },
};
