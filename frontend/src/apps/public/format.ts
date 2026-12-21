const dayFormat = new Intl.DateTimeFormat("de-DE", {
  weekday: "long",
  day: "numeric",
  month: "long",
});

/** "2026-11-20" -> "Freitag, 20. November" */
export function formatDay(isoDate: string): string {
  const [year, month, day] = isoDate.split("-").map(Number);
  return dayFormat.format(new Date(year, month - 1, day));
}

/** The feed URL with the webcal scheme, which opens the calendar app's subscribe dialog. */
export function webcalUrl(icalUrl: string): string {
  return icalUrl.replace(/^https?:/, "webcal:");
}

/** User input -> city slug as the BFF expects it ("Bad Kreuznach" -> "bad-kreuznach"). */
export function toCitySlug(input: string): string {
  return input
    .trim()
    .toLowerCase()
    .replace(/ä/g, "ae")
    .replace(/ö/g, "oe")
    .replace(/ü/g, "ue")
    .replace(/ß/g, "ss")
    .replace(/\s+/g, "-");
}
