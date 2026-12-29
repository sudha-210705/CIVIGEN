import { useEffect, useRef, useState } from "react";
import { getSpeech } from "../api.js";
import { TEXT } from "../i18n.js";

let stopOther = null; // Only one answer plays at a time.

export default function ListenButton({ text, language }) {
  const t = TEXT[language];
  const [status, setStatus] = useState("idle");
  const audio = useRef(null);
  const url = useRef(null);
  const wanted = useRef(false);

  function stop() {
    wanted.current = false;
    audio.current?.pause();
    setStatus("idle");
  }

  useEffect(
    () => () => {
      wanted.current = false;
      audio.current?.pause();
      if (url.current) URL.revokeObjectURL(url.current);
    },
    [],
  );

  async function play() {
    if (stopOther && stopOther !== stop) stopOther();
    stopOther = stop;
    wanted.current = true;
    setStatus("loading");
    try {
      if (!url.current) url.current = URL.createObjectURL(await getSpeech(text, language));
      if (!wanted.current) return;
      audio.current = new Audio(url.current);
      audio.current.onended = () => setStatus("idle");
      await audio.current.play();
      setStatus("playing");
    } catch {
      if (wanted.current) setStatus("error");
    }
  }

  const busy = status === "loading" || status === "playing";
  return (
    <div className="listen">
      <button type="button" className="quiet" lang={language} onClick={busy ? stop : play}>
        {busy ? t.stop : t.listen}
      </button>
      <span role="status">
        {status === "loading" && t.loadingAudio}
        {status === "error" && t.audioError}
      </span>
    </div>
  );
}
