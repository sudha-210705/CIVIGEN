export const EMPTY_PROFILE = { state: null, age: null, occupation: null, annual_income: null };

/** Read "2,50,000", "₹300" or Telugu digits. Returns null if it is not a whole number. */
export function parseNumber(text) {
  const plain = String(text)
    .replace(/[౦-౯]/g, (digit) => digit.charCodeAt(0) - 0x0c66)
    .replace(/[₹,\s]/g, "");
  if (!/^\d{1,12}$/.test(plain)) return null;
  return Number(plain);
}

/** Returns { value } or { error }, where error is a key of TEXT. */
export function readField(field, text) {
  const value = parseNumber(text);
  if (value === null) return { error: "badNumber" };
  if (field === "age" && value > 120) return { error: "badAge" };
  return { value };
}

/** A reply typed or spoken in the main box can also answer the open question. */
export function matchFollowUp(followUp, text) {
  if (!followUp) return null;
  if (followUp.input_type === "number") {
    const { value } = readField(followUp.field, text);
    return value === undefined ? null : { value, label: text.trim() };
  }
  const reply = text.trim().toLowerCase();
  return followUp.options.find((option) => option.label.toLowerCase() === reply) ?? null;
}
