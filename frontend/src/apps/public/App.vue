<script setup lang="ts">
import { onMounted, ref } from "vue";
import { api, type Program } from "@/shared/api";
import ProgramDays from "./components/ProgramDays.vue";
import SubscribeCard from "./components/SubscribeCard.vue";
import { toCitySlug } from "./format";

const props = defineProps<{ defaultCity: string }>();

// The city lives in the hash (`/#goslar`): `/?city=` is the legacy feed URL.
const city = ref(decodeURIComponent(location.hash.slice(1)) || props.defaultCity);
const program = ref<Program | null>(null);
const loading = ref(false);
const error = ref<string | null>(null);

function errorText(status: number, slug: string): string {
  if (status === 404) return `Für „${slug}“ wurde kein Cineplex-Kino gefunden.`;
  if (status === 422) return "Bitte einen gültigen Ort eingeben, zum Beispiel „goslar“.";
  return "Das Programm konnte gerade nicht geladen werden. Bitte später erneut versuchen.";
}

async function load() {
  const slug = toCitySlug(city.value);
  loading.value = true;
  error.value = null;

  try {
    const { data, response } = await api.GET("/bff/program", {
      params: { query: { city: slug } },
    });
    if (data) {
      program.value = data;
      city.value = data.city;
      history.replaceState(null, "", `#${data.city}`);
    } else {
      program.value = null;
      error.value = errorText(response.status, slug);
    }
  } catch {
    program.value = null;
    error.value = errorText(0, slug);
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<template>
  <main class="container py-4" style="max-width: 720px">
    <h1 class="h3 mb-1">Cineplex Kinoprogramm als Kalender</h1>
    <p class="text-body-secondary">
      Das Programm eines Cineplex-Kinos als abonnierbarer Kalender (iCalendar).
    </p>

    <form class="row g-2 mb-4" @submit.prevent="load">
      <div class="col">
        <label class="visually-hidden" for="city">Ort</label>
        <input
          id="city"
          v-model="city"
          class="form-control"
          type="text"
          placeholder="Ort, z. B. goslar"
          autocomplete="off"
          autocapitalize="none"
          spellcheck="false"
          required
        />
      </div>
      <div class="col-auto">
        <button class="btn btn-primary" type="submit" :disabled="loading">
          <span
            v-if="loading"
            class="spinner-border spinner-border-sm me-1"
            aria-hidden="true"
          ></span>
          Programm laden
        </button>
      </div>
    </form>

    <div v-if="error" class="alert alert-warning" role="alert" data-test="error">{{ error }}</div>

    <template v-if="program">
      <SubscribeCard :ical-url="program.ical_url" />
      <ProgramDays :days="program.days" />
      <p class="small text-body-secondary">
        Offizielles Programm:
        <a :href="program.url" target="_blank" rel="noopener">{{ program.url }}</a>
      </p>
    </template>
  </main>
</template>
