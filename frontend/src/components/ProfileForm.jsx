import { useState } from "react";
import { OCCUPATIONS, STATES, TEXT } from "../i18n.js";
import { EMPTY_PROFILE, readField } from "../profile.js";

const FIELDS = ["state", "occupation", "age", "annual_income"];
const CHOICES = { state: STATES, occupation: OCCUPATIONS };

const toText = (profile) =>
  Object.fromEntries(FIELDS.map((field) => [field, profile[field] === null ? "" : String(profile[field])]));

/** Give this a new `key` when the profile changes elsewhere, so the boxes show the new values. */
export default function ProfileForm({ profile, language, canCheck, disabled, onSave }) {
  const t = TEXT[language];
  const [draft, setDraft] = useState(() => toText(profile));
  const [errors, setErrors] = useState({});

  function submit(event) {
    event.preventDefault();
    const next = { ...EMPTY_PROFILE };
    const problems = {};
    for (const field of FIELDS) {
      if (draft[field].trim() === "") continue;
      if (CHOICES[field]) {
        next[field] = draft[field];
        continue;
      }
      const result = readField(field, draft[field]);
      if (result.error) problems[field] = result.error;
      else next[field] = result.value;
    }
    setErrors(problems);
    if (Object.keys(problems).length === 0) onSave(next);
  }

  const change = (field) => (event) => setDraft({ ...draft, [field]: event.target.value });

  return (
    <form className="profile" onSubmit={submit} noValidate>
      {FIELDS.map((field) => (
        <div key={field} className="field">
          <label htmlFor={field}>{t[field]}</label>
          {CHOICES[field] ? (
            <select id={field} value={draft[field]} onChange={change(field)}>
              <option value="">{t.notSet}</option>
              {Object.entries(CHOICES[field]).map(([value, label]) => (
                <option key={value} value={value}>{label[language]}</option>
              ))}
            </select>
          ) : (
            <input
              id={field}
              inputMode="numeric"
              autoComplete="off"
              placeholder={t.notSet}
              value={draft[field]}
              onChange={change(field)}
              aria-invalid={Boolean(errors[field])}
              aria-describedby={errors[field] ? `${field}-error` : undefined}
            />
          )}
          {errors[field] && <p className="error" id={`${field}-error`} role="alert">{t[errors[field]]}</p>}
        </div>
      ))}
      <button className="primary" disabled={disabled}>{canCheck ? t.saveAndCheck : t.save}</button>
      <button
        type="button"
        className="quiet"
        onClick={() => {
          setDraft(toText(EMPTY_PROFILE));
          setErrors({});
        }}
      >
        {t.clear}
      </button>
      <p className="note">{t.detailsNote}</p>
    </form>
  );
}
