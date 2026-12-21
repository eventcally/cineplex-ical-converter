export interface Boot {
  bffBase: string;
  defaultCity: string;
}

/** The JSON the Flask shell hands to the app (`project/presentation/web/boot.py`). */
export function readBoot(): Boot {
  const el = document.getElementById("boot");
  if (!el?.textContent) throw new Error("Missing #boot data");
  return JSON.parse(el.textContent) as Boot;
}
