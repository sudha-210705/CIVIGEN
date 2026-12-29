import { useEffect, useRef, useState } from "react";

const PROBLEMS = {
  "not-allowed": "micBlocked",
  "service-not-allowed": "micBlocked",
  "language-not-supported": "noVoice",
  network: "networkError",
};

/** Browser voice typing. onText gets the words; onProblem gets a key of TEXT. */
export function useSpeechInput(language, onText, onProblem) {
  const [listening, setListening] = useState(false);
  const current = useRef(null);

  // Stop the microphone when the language changes or the page closes.
  useEffect(() => () => current.current?.abort(), [language]);

  function toggle() {
    if (listening) {
      current.current?.stop();
      return;
    }
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
      onProblem("noVoice");
      return;
    }
    const recognition = new Recognition();
    recognition.lang = language === "te" ? "te-IN" : "en-IN";
    recognition.interimResults = true;
    recognition.onresult = (event) =>
      onText(Array.from(event.results, (result) => result[0].transcript).join(" "));
    recognition.onerror = (event) => {
      if (event.error !== "aborted") onProblem(PROBLEMS[event.error] ?? "notHeard");
    };
    recognition.onend = () => setListening(false);
    current.current = recognition;
    try {
      recognition.start();
      setListening(true);
    } catch {
      onProblem("notHeard");
    }
  }

  return { listening, toggle, stop: () => current.current?.abort() };
}
