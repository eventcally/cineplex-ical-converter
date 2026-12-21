import { flushPromises, mount } from "@vue/test-utils";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { api } from "@/shared/api";
import App from "./App.vue";

vi.mock("@/shared/api", () => ({ api: { GET: vi.fn() } }));

const GET = vi.mocked(api.GET);

const program = {
  city: "goslar",
  url: "https://www.cineplex.de/goslar/programm",
  ical_url: "https://example.org/ical?city=goslar",
  days: [{ date: "2026-11-20", movies: [{ name: "Avatar", times: ["20:15"] }] }],
};

function answer(status: number, data?: unknown) {
  return { data, response: { status } } as never;
}

beforeEach(() => {
  GET.mockReset();
  history.replaceState(null, "", "/");
});

describe("App", () => {
  it("loads the default city and shows feed and programme", async () => {
    GET.mockResolvedValue(answer(200, program));

    const wrapper = mount(App, { props: { defaultCity: "goslar" } });
    await flushPromises();

    expect(GET).toHaveBeenCalledWith("/bff/program", { params: { query: { city: "goslar" } } });
    expect((wrapper.find('[data-test="ical-url"]').element as HTMLInputElement).value).toBe(
      program.ical_url,
    );
    expect(wrapper.findAll('[data-test="day"]')).toHaveLength(1);
    expect(wrapper.find('[data-test="error"]').exists()).toBe(false);
    expect(location.hash).toBe("#goslar");
  });

  it("starts with the city from the hash", async () => {
    history.replaceState(null, "", "/#hameln");
    GET.mockResolvedValue(answer(200, { ...program, city: "hameln" }));

    mount(App, { props: { defaultCity: "goslar" } });
    await flushPromises();

    expect(GET).toHaveBeenCalledWith("/bff/program", { params: { query: { city: "hameln" } } });
  });

  it("submits the entered city as a slug", async () => {
    GET.mockResolvedValue(answer(200, program));
    const wrapper = mount(App, { props: { defaultCity: "goslar" } });
    await flushPromises();

    GET.mockResolvedValue(answer(200, { ...program, city: "bad-kreuznach" }));
    await wrapper.find("#city").setValue("Bad Kreuznach");
    await wrapper.find("form").trigger("submit");
    await flushPromises();

    expect(GET).toHaveBeenLastCalledWith("/bff/program", {
      params: { query: { city: "bad-kreuznach" } },
    });
    expect((wrapper.find("#city").element as HTMLInputElement).value).toBe("bad-kreuznach");
    expect(location.hash).toBe("#bad-kreuznach");
  });

  it.each([
    [404, "kein Cineplex-Kino gefunden"],
    [422, "gültigen Ort"],
    [502, "konnte gerade nicht geladen werden"],
  ])("explains a %i answer and hides the old programme", async (status, text) => {
    GET.mockResolvedValue(answer(200, program));
    const wrapper = mount(App, { props: { defaultCity: "goslar" } });
    await flushPromises();

    GET.mockResolvedValue(answer(status));
    await wrapper.find("form").trigger("submit");
    await flushPromises();

    expect(wrapper.find('[data-test="error"]').text()).toContain(text);
    expect(wrapper.find('[data-test="ical-url"]').exists()).toBe(false);
  });

  it("explains a network error", async () => {
    GET.mockRejectedValue(new TypeError("Failed to fetch"));

    const wrapper = mount(App, { props: { defaultCity: "goslar" } });
    await flushPromises();

    expect(wrapper.find('[data-test="error"]').text()).toContain("nicht geladen werden");
  });
});
