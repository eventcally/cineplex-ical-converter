import { describe, expect, it } from "vitest";
import { formatDay, toCitySlug, webcalUrl } from "./format";

describe("formatDay", () => {
  it("formats an ISO date as a German weekday and date", () => {
    expect(formatDay("2026-11-20")).toBe("Freitag, 20. November");
  });
});

describe("webcalUrl", () => {
  it("replaces the http(s) scheme", () => {
    expect(webcalUrl("https://example.org/ical?city=goslar")).toBe(
      "webcal://example.org/ical?city=goslar",
    );
    expect(webcalUrl("http://localhost:5003/ical")).toBe("webcal://localhost:5003/ical");
  });
});

describe("toCitySlug", () => {
  it("lowercases, transliterates umlauts and hyphenates", () => {
    expect(toCitySlug("  Goslar ")).toBe("goslar");
    expect(toCitySlug("Bad Kreuznach")).toBe("bad-kreuznach");
    expect(toCitySlug("Münster")).toBe("muenster");
  });
});
