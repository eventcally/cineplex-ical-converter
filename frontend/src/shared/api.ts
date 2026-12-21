import createClient from "openapi-fetch";
import type { components, paths } from "@/api/schema";

export type Program = components["schemas"]["ProgramResponse"];
export type ProgramDay = components["schemas"]["ProgramDay"];

export const api = createClient<paths>({ baseUrl: "" });
