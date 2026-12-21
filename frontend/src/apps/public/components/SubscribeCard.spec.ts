import { mount } from "@vue/test-utils";
import { afterEach, describe, expect, it, vi } from "vitest";
import SubscribeCard from "./SubscribeCard.vue";

const icalUrl = "https://example.org/ical?city=goslar";

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe("SubscribeCard", () => {
  it("shows the feed URL with subscribe and download links", () => {
    const wrapper = mount(SubscribeCard, { props: { icalUrl } });

    expect((wrapper.find('[data-test="ical-url"]').element as HTMLInputElement).value).toBe(
      icalUrl,
    );
    expect(wrapper.find('[data-test="subscribe"]').attributes("href")).toBe(
      "webcal://example.org/ical?city=goslar",
    );
    expect(wrapper.find('[data-test="download"]').attributes("href")).toBe(icalUrl);
  });

  it("copies the feed URL and confirms it for a moment", async () => {
    vi.useFakeTimers();
    const writeText = vi.fn().mockResolvedValue(undefined);
    vi.stubGlobal("navigator", { clipboard: { writeText } });
    const wrapper = mount(SubscribeCard, { props: { icalUrl } });
    const button = wrapper.find('[data-test="copy"]');

    await button.trigger("click");
    await vi.waitFor(() => expect(button.text()).toBe("Kopiert"));
    expect(writeText).toHaveBeenCalledWith(icalUrl);

    await vi.advanceTimersByTimeAsync(2000);
    expect(button.text()).toBe("Kopieren");
  });
});
