import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import App from "./App.jsx";
import { getSpeech, sendChat } from "./api.js";
import * as mocks from "./mocks.js";

vi.mock("./api.js", () => ({ sendChat: vi.fn(), getSpeech: vi.fn() }));

beforeEach(() => {
  sendChat.mockImplementation(mocks.sendChat);
});
afterEach(() => {
  cleanup();
  vi.clearAllMocks();
  delete window.SpeechRecognition;
});

const box = () => screen.getByRole("textbox", { name: "Type your question" });

it("asks for missing details and resends the same question", async () => {
  const user = userEvent.setup();
  render(<App />);
  await user.type(box(), "help for farmers{Enter}");
  await user.click(await screen.findByRole("button", { name: "Telangana" }));
  await user.type(await screen.findByRole("textbox", { name: "What is your age?" }), "30{Enter}");

  await waitFor(() => expect(screen.getByText("Meets checked conditions")).toBeInTheDocument());
  expect(screen.getAllByRole("article")).toHaveLength(1); // earlier checks are hidden
  expect(sendChat).toHaveBeenLastCalledWith("help for farmers", "en", {
    state: "TG", age: 30, occupation: null, annual_income: null,
  });
});

it("accepts the reply in the main box", async () => {
  const user = userEvent.setup();
  render(<App />);
  await user.type(box(), "farmers{Enter}");
  await screen.findByRole("button", { name: "Telangana" });
  await user.type(box(), "telangana{Enter}");
  await waitFor(() => expect(sendChat).toHaveBeenCalledTimes(2));
  expect(sendChat.mock.calls[1][0]).toBe("farmers");
  expect(sendChat.mock.calls[1][2].state).toBe("TG");
});

it("always shows the demo label and unchecked conditions", async () => {
  const user = userEvent.setup();
  render(<App />);
  await user.type(box(), "farmers{Enter}");
  expect(await screen.findByText("Demo data")).toBeVisible();
  expect(screen.getByText("Also confirm these conditions")).toBeVisible();
});

it("changes to Telugu", async () => {
  const user = userEvent.setup();
  render(<App />);
  await user.click(screen.getByRole("button", { name: "తెలుగు" }));
  expect(document.documentElement.lang).toBe("te");
  await user.click(screen.getByRole("button", { name: "వృద్ధులకు పెన్షన్" }));
  await waitFor(() => expect(sendChat.mock.calls[0][1]).toBe("te"));
});

it("rejects a bad age in the details form", async () => {
  const user = userEvent.setup();
  render(<App />);
  await user.type(screen.getByLabelText("Age"), "500");
  await user.click(screen.getByRole("button", { name: "Save details" }));
  expect(screen.getByRole("alert")).toHaveTextContent("0 to 120");
});

it("shows an error and can try again", async () => {
  const user = userEvent.setup();
  sendChat.mockRejectedValueOnce(new Error("networkError"));
  render(<App />);
  await user.type(box(), "farmers{Enter}");
  await user.click(await screen.findByRole("button", { name: "Try again" }));
  expect(await screen.findByRole("article")).toBeInTheDocument();
});

it("explains when voice typing is missing", async () => {
  const user = userEvent.setup();
  render(<App />);
  await user.click(screen.getByRole("button", { name: "Speak" }));
  expect(screen.getByText(/does not work in this browser/)).toBeInTheDocument();
});

it("puts spoken words in the box, in the chosen language", async () => {
  let recognition;
  window.SpeechRecognition = class {
    constructor() { recognition = this; }
    start() {}
    stop() {}
    abort() {}
  };
  const user = userEvent.setup();
  render(<App />);
  await user.click(screen.getByRole("button", { name: "తెలుగు" }));
  await user.click(screen.getByRole("button", { name: "మాట్లాడండి" }));
  expect(recognition.lang).toBe("te-IN");
  recognition.onresult({ results: [[{ transcript: "పెన్షన్" }]] });
  await waitFor(() => expect(screen.getByDisplayValue("పెన్షన్")).toBeInTheDocument());
});

it("says when audio is not available", async () => {
  const user = userEvent.setup();
  getSpeech.mockRejectedValue(new Error("serverError"));
  render(<App />);
  await user.type(box(), "farmers{Enter}");
  await user.click(await screen.findByRole("button", { name: "Listen" }));
  expect(await screen.findByText("Audio is not available now.")).toBeInTheDocument();
});
