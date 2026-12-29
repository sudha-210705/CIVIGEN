import * as mocks from "./mocks.js";

const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";
const USE_MOCKS = import.meta.env.VITE_USE_MOCKS === "true";

async function post(path, body, timeout) {
  let response;
  try {
    response = await fetch(BASE + path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(timeout),
    });
  } catch {
    throw new Error("networkError");
  }
  if (!response.ok) throw new Error("serverError");
  return response;
}

/** Errors carry a key of TEXT ("networkError" or "serverError") as their message. */
export async function sendChat(message, language, profile) {
  if (USE_MOCKS) return mocks.sendChat(message, language, profile);
  return (await post("/api/chat", { message, language, profile }, 40000)).json();
}

export async function getSpeech(text, language) {
  if (USE_MOCKS) throw new Error("serverError");
  return (await post("/api/tts", { text: text.slice(0, 2000), language }, 60000)).blob();
}
