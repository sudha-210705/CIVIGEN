import { useState } from "react";
import { TEXT } from "../i18n.js";
import { readField } from "../profile.js";

export default function FollowUp({ followUp, language, disabled, onAnswer }) {
  const t = TEXT[language];
  const [text, setText] = useState("");
  const [error, setError] = useState(null);

  function submit(event) {
    event.preventDefault();
    const result = readField(followUp.field, text);
    if (result.error) setError(result.error);
    else onAnswer(result.value, text.trim());
  }

  return (
    <section className="follow-up" lang={language}>
      <h3 id="follow-up-question">{followUp.question}</h3>
      {followUp.input_type === "choice" ? (
        <div className="choices" role="group" aria-labelledby="follow-up-question">
          {followUp.options.map((option) => (
            <button
              key={option.value}
              type="button"
              disabled={disabled}
              onClick={() => onAnswer(option.value, option.label)}
            >
              {option.label}
            </button>
          ))}
        </div>
      ) : (
        <form onSubmit={submit} noValidate>
          <input
            aria-labelledby="follow-up-question"
            aria-invalid={Boolean(error)}
            inputMode="numeric"
            autoComplete="off"
            value={text}
            onChange={(event) => {
              setText(event.target.value);
              setError(null);
            }}
          />
          <button className="primary" disabled={disabled}>{t.answer}</button>
          {error && <p className="error" role="alert">{t[error]}</p>}
        </form>
      )}
    </section>
  );
}
