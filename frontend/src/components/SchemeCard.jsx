import { TEXT } from "../i18n.js";

function List({ items, ordered }) {
  const Tag = ordered ? "ol" : "ul";
  return (
    <Tag>
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </Tag>
  );
}

const isWebLink = (url) => /^https?:\/\//i.test(url ?? "");

export default function SchemeCard({ scheme, language }) {
  const t = TEXT[language];
  const { status, reasons } = scheme.eligibility;
  const mark = (passed) =>
    passed === null ? ["?", t.unknown, "unknown"] : passed ? ["✓", t.met, "met"] : ["✕", t.notMet, "failed"];

  return (
    <article className={`scheme ${status}`} lang={language}>
      <header>
        <p className="status">{t[status]}</p>
        {scheme.is_demo && (
          <p className="demo">
            <strong>{t.demo}</strong> {t.demoNote}
          </p>
        )}
      </header>
      <h3>{scheme.name}</h3>
      <p>{scheme.summary}</p>

      <h4>{t.benefits}</h4>
      <List items={scheme.benefits} />

      <h4>{t.conditions}</h4>
      <ul className="checks">
        {reasons.map((reason) => {
          const [symbol, label, kind] = mark(reason.passed);
          return (
            <li key={reason.text} className={kind}>
              <span className="mark" aria-hidden="true">{symbol}</span>
              <span>
                {reason.text} <span className="check-label">{label}</span>
              </span>
            </li>
          );
        })}
      </ul>

      {scheme.other_conditions.length > 0 && (
        <div className="confirm">
          <h4>{t.other}</h4>
          <List items={scheme.other_conditions} />
        </div>
      )}

      <details>
        <summary>{t.documents}</summary>
        <List items={scheme.documents} />
      </details>
      <details>
        <summary>{t.steps}</summary>
        <List items={scheme.application_steps} ordered />
      </details>

      <p className="source">
        {t.source}:{" "}
        {isWebLink(scheme.source.url) ? (
          <a href={scheme.source.url} target="_blank" rel="noreferrer">{scheme.source.title}</a>
        ) : (
          scheme.source.title
        )}
      </p>
    </article>
  );
}
