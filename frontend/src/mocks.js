/** Sample answers in the shape of docs/API.md, for work without the backend. */
import { STATES } from "./i18n.js";

const t = (language, en, te) => (language === "te" ? te : en);

export async function sendChat(_message, language, profile) {
  const age = profile.age ?? null;
  const reasons = [
    {
      field: "state",
      passed: profile.state ? profile.state === "TG" : null,
      text: t(language, "State: Telangana", "రాష్ట్రం: తెలంగాణ"),
    },
    {
      field: "age",
      passed: age === null ? null : age >= 18,
      text: t(language, "Age: 18 or older", "వయస్సు: కనీసం 18 సంవత్సరాలు"),
    },
  ];
  const missing = reasons.filter((r) => r.passed === null).map((r) => r.field);
  const status = reasons.some((r) => r.passed === false)
    ? "not_eligible"
    : missing.length
      ? "need_more_info"
      : "eligible";

  let followUp = null;
  if (status === "need_more_info" && missing[0] === "state") {
    followUp = {
      field: "state",
      question: t(language, "Which state do you live in?", "మీరు ఏ రాష్ట్రంలో నివసిస్తున్నారు?"),
      input_type: "choice",
      options: Object.entries(STATES).map(([value, label]) => ({ value, label: label[language] })),
    };
  } else if (status === "need_more_info") {
    followUp = {
      field: "age",
      question: t(language, "What is your age?", "మీ వయస్సు ఎంత?"),
      input_type: "number",
      options: [],
    };
  }

  return {
    answer: t(language, "Matching schemes found: 1.", "కనుగొన్న పథకాలు: 1."),
    answer_source: "template",
    schemes: [
      {
        id: "demo-tg-farmer",
        name: t(language, "DEMO Farmer Support (Telangana)", "డెమో రైతు సహాయం (తెలంగాణ)"),
        state: "TG",
        summary: t(language, "Sample scheme for farmers.", "రైతుల కోసం నమూనా పథకం."),
        benefits: [t(language, "DEMO: money for farming costs", "డెమో: వ్యవసాయ ఖర్చులకు డబ్బు")],
        documents: [t(language, "DEMO: identity proof", "డెమో: గుర్తింపు పత్రం")],
        application_steps: [t(language, "DEMO: fill in the form", "డెమో: దరఖాస్తు ఫారం నింపండి")],
        other_conditions: [
          t(language, "DEMO: other official conditions would appear here", "డెమో: ఇతర అధికారిక షరతులు ఇక్కడ కనిపిస్తాయి"),
        ],
        source: { title: "Demo data, not an official document", url: null },
        is_demo: true,
        eligibility: { status, reasons, missing_fields: missing },
      },
    ],
    follow_up: followUp,
  };
}
