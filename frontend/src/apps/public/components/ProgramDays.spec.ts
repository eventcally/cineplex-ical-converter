import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";
import ProgramDays from "./ProgramDays.vue";

describe("ProgramDays", () => {
  it("renders a section per day with movies and times", () => {
    const wrapper = mount(ProgramDays, {
      props: {
        days: [
          {
            date: "2026-11-20",
            movies: [
              { name: "Avatar", times: ["20:15"] },
              { name: "Zoomania 2", times: ["17:00", "20:00"] },
            ],
          },
          { date: "2026-11-21", movies: [{ name: "Avatar", times: ["00:30"] }] },
        ],
      },
    });

    const days = wrapper.findAll('[data-test="day"]');
    expect(days).toHaveLength(2);
    expect(days[0].find("h2").text()).toBe("Freitag, 20. November");
    const movies = days[0].findAll('[data-test="movie"]');
    expect(movies.map((m) => m.find(".fw-semibold").text())).toEqual(["Avatar", "Zoomania 2"]);
    expect(movies[1].findAll(".badge").map((b) => b.text())).toEqual(["17:00", "20:00"]);
    expect(wrapper.find('[data-test="empty"]').exists()).toBe(false);
  });

  it("says so when there are no showtimes", () => {
    const wrapper = mount(ProgramDays, { props: { days: [] } });

    expect(wrapper.find('[data-test="empty"]').exists()).toBe(true);
  });
});
