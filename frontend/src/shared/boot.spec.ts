import { afterEach, describe, expect, it } from "vitest";
import { readBoot } from "./boot";

afterEach(() => {
  document.body.innerHTML = "";
});

describe("readBoot", () => {
  it("parses the #boot JSON", () => {
    document.body.innerHTML =
      '<script id="boot" type="application/json">{"bffBase": "/bff", "defaultCity": "goslar"}</script>';

    expect(readBoot()).toEqual({ bffBase: "/bff", defaultCity: "goslar" });
  });

  it("throws when the shell provided none", () => {
    expect(() => readBoot()).toThrow("Missing #boot data");
  });
});
