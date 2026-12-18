
const RAW_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export const API_BASE_URL = RAW_BASE_URL.replace(/\/+$/, "");

async function parseErrorMessage(response) {
  try {
    const data = await response.json();

    if (typeof data?.detail === "string") {
      return data.detail;
    }

    if (Array.isArray(data?.detail) && data.detail.length > 0) {
      return data.detail[0]?.msg || "Please check your question and try again.";
    }
  } catch {
    // Ignore non-JSON error bodies.
  }

  return `Request failed with status ${response.status}.`;
}

async function requestJson(path, options = {}) {
  let response;

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: {
        ...(options.headers || {}),
      },
    });
  } catch {
    throw new Error(
      `Unable to reach the AI Agronomist backend at ${API_BASE_URL}. Please ensure the FastAPI server is running.`
    );
  }

  if (!response.ok) {
    const message = await parseErrorMessage(response);
    throw new Error(message);
  }

  return response.json();
}

export function fetchHealth() {
  return requestJson("/api/health", {
    headers: {
      "Content-Type": "application/json",
    },
  });
}

export function fetchMetadata() {
  return requestJson("/api/metadata", {
    headers: {
      "Content-Type": "application/json",
    },
  });
}

export function askAgronomist({
  question,
  crop,
  state = "Telangana",
  language = "en",
  image = null,
}) {
  // Existing JSON request for text-only questions.
  if (!image) {
    return requestJson("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        question,
        crop: crop || null,
        state,
        language,
      }),
    });
  }

  // Multipart request when a crop image is included.
  const formData = new FormData();

  formData.append("question", question || "");
  formData.append("crop", crop || "");
  formData.append("state", state || "Telangana");
  formData.append("language", language || "en");
  formData.append("image", image);

  return requestJson("/api/chat/image", {
    method: "POST",
    body: formData,
  });
}
