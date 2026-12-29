import { useEffect, useRef, useState } from "react";
import { sendChat } from "./api.js";
import FollowUp from "./components/FollowUp.jsx";
import ListenButton from "./components/ListenButton.jsx";
import ProfileForm from "./components/ProfileForm.jsx";
import SchemeCard from "./components/SchemeCard.jsx";
import { TEXT } from "./i18n.js";
import { EMPTY_PROFILE, matchFollowUp } from "./profile.js";
import { useSpeechInput } from "./useSpeechInput.js";

export default function App() {
  const [language, setLanguage] = useState("en");
  const [profile, setProfile] = useState(EMPTY_PROFILE);
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(null); // { error, question, profile }
  const [notice, setNotice] = useState(null);
  const [showDetails, setShowDetails] = useState(false);
  const nextId = useRef(1);
  const newest = useRef(null);
  const chatNumber = useRef(0);
  const t = TEXT[language];
  const speech = useSpeechInput(language, setDraft, setNotice);

  const last = messages.at(-1);
  const lastResult = messages.findLast((message) => message.result);
  const followUp = last?.result?.follow_up ?? null;
  const question = messages.findLast((message) => message.question)?.question;

  useEffect(() => {
    document.documentElement.lang = language;
  }, [language]);

  useEffect(() => {
    newest.current?.scrollIntoView?.({ behavior: "smooth", block: "start" });
  }, [messages.length, loading, failed]);

  const add = (message) =>
    setMessages((current) => [...current, { id: nextId.current++, language, ...message }]);

  async function ask(text, details) {
    const chat = chatNumber.current;
    setLoading(true);
    setFailed(null);
    setNotice(null);
    try {
      const result = await sendChat(text, language, details);
      if (chat === chatNumber.current) add({ result });
    } catch (error) {
      if (chat === chatNumber.current) setFailed({ error: error.message, question: text, profile: details });
    } finally {
      if (chat === chatNumber.current) setLoading(false);
    }
  }

  function askQuestion(text) {
    add({ text, question: text });
    ask(text, profile);
  }

  function answerFollowUp(value, label) {
    const details = { ...profile, [followUp.field]: value };
    setProfile(details);
    add({ text: label });
    ask(question, details);
  }

  function submit(event) {
    event.preventDefault();
    const text = draft.trim();
    if (!text || loading) return;
    speech.stop();
    setDraft("");
    const reply = matchFollowUp(followUp, text);
    if (reply) answerFollowUp(reply.value, reply.label);
    else askQuestion(text);
  }

  function saveProfile(details) {
    setProfile(details);
    setShowDetails(false);
    if (question) ask(question, details);
  }

  function newChat() {
    chatNumber.current += 1;
    setMessages([]);
    setProfile(EMPTY_PROFILE);
    setFailed(null);
    setLoading(false);
    setDraft("");
  }

  return (
    <div className="app">
      <header className="top">
        <div>
          <h1>CIVIGEN</h1>
          <p>{t.tagline}</p>
        </div>
        <div className="languages" role="group" aria-label="Language / భాష">
          <button type="button" lang="en" aria-pressed={language === "en"} onClick={() => setLanguage("en")}>
            English
          </button>
          <button type="button" lang="te" aria-pressed={language === "te"} onClick={() => setLanguage("te")}>
            తెలుగు
          </button>
        </div>
      </header>

      <aside className={showDetails ? "open" : ""}>
        <h2>
          <button
            type="button"
            className="details-toggle"
            aria-expanded={showDetails}
            onClick={() => setShowDetails(!showDetails)}
          >
            {t.details}
          </button>
          <span className="details-title">{t.details}</span>
        </h2>
        <ProfileForm
          key={JSON.stringify(profile)}
          profile={profile}
          language={language}
          canCheck={Boolean(question)}
          disabled={loading}
          onSave={saveProfile}
        />
      </aside>

      <main>
        <div className="messages" role="log" aria-live="polite">
          {messages.length === 0 && (
            <section className="welcome">
              <h2>{t.welcome}</h2>
              <p>{t.intro}</p>
              <ul>
                {t.examples.map((example) => (
                  <li key={example}>
                    <button type="button" disabled={loading} onClick={() => askQuestion(example)}>{example}</button>
                  </li>
                ))}
              </ul>
            </section>
          )}

          {messages.map((message) => (
            <div key={message.id} ref={message === last ? newest : null} className={message.result ? "reply" : "mine"}>
              {message.result ? (
                <>
                  <p className="answer" lang={message.language}>{message.result.answer}</p>
                  <ListenButton text={message.result.answer} language={message.language} />
                  {message === last && followUp && (
                    <FollowUp
                      followUp={followUp}
                      language={message.language}
                      disabled={loading}
                      onAnswer={answerFollowUp}
                    />
                  )}
                  {/* A follow-up answer replaces the earlier check, so old cards are hidden. */}
                  {message.result.schemes.length > 0 && (message === lastResult || !message.result.follow_up) && (
                    <div className="schemes">
                      {message.result.schemes.map((scheme) => (
                        <SchemeCard key={scheme.id} scheme={scheme} language={message.language} />
                      ))}
                    </div>
                  )}
                </>
              ) : (
                <p lang={message.language}>{message.text}</p>
              )}
            </div>
          ))}

          {loading && <p className="thinking" ref={newest}>{t.thinking}</p>}
          {failed && (
            <div className="failed" role="alert" ref={newest}>
              <p>{t[failed.error] ?? t.serverError}</p>
              <button type="button" onClick={() => ask(failed.question, failed.profile)}>{t.retry}</button>
            </div>
          )}
        </div>

        <form className="composer" onSubmit={submit}>
          <p className="notice" role="status">{speech.listening ? t.listening : notice && t[notice]}</p>
          <div className="row">
            <button
              type="button"
              className={speech.listening ? "mic on" : "mic"}
              aria-pressed={speech.listening}
              onClick={() => {
                setNotice(null);
                speech.toggle();
              }}
            >
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <rect x="9" y="3" width="6" height="11" rx="3" />
                <path d="M5 11a7 7 0 0 0 14 0M12 18v3" />
              </svg>
              <span>{t.speak}</span>
            </button>
            <input
              aria-label={t.placeholder}
              placeholder={t.placeholder}
              maxLength={500}
              autoComplete="off"
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
            />
            <button className="primary" disabled={loading || !draft.trim()}>{t.send}</button>
          </div>
          <p className="note">
            {t.privacy}
            {messages.length > 0 && (
              <button type="button" className="quiet" onClick={newChat}>{t.newChat}</button>
            )}
          </p>
        </form>
      </main>
    </div>
  );
}
