import { describe, expect, it } from "vitest";
import { TEXT } from "./i18n.js";
import { matchFollowUp, parseNumber, readField } from "./profile.js";

describe("numbers", () => {
  it.each([["35", 35], ["2,50,000", 250000], ["₹ 300", 300], ["౩౫", 35], ["0", 0]])("reads %s", (text, value) => {
    expect(parseNumber(text)).toBe(value);
  });
  it.each(["", "abc", "-5", "12.5", "35 years"])("rejects %s", (text) => {
    expect(parseNumber(text)).toBeNull();
  });
  it("limits age but not income", () => {
    expect(readField("age", "121")).toEqual({ error: "badAge" });
    expect(readField("annual_income", "121")).toEqual({ value: 121 });
  });
});

it("matches a typed reply to the open question", () => {
  const choice = { field: "state", input_type: "choice", options: [{ value: "TG", label: "Telangana" }] };
  expect(matchFollowUp(choice, " telangana ").value).toBe("TG");
  expect(matchFollowUp(choice, "pension for farmers")).toBeNull();
  expect(matchFollowUp({ field: "age", input_type: "number", options: [] }, "35").value).toBe(35);
});

it("has the same texts in both languages", () => {
  expect(Object.keys(TEXT.te)).toEqual(Object.keys(TEXT.en));
});
