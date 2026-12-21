<script setup lang="ts">
import { computed, ref } from "vue";
import { webcalUrl } from "../format";

const props = defineProps<{ icalUrl: string }>();

const copied = ref(false);
const webcal = computed(() => webcalUrl(props.icalUrl));

async function copy() {
  await navigator.clipboard.writeText(props.icalUrl);
  copied.value = true;
  setTimeout(() => (copied.value = false), 2000);
}
</script>

<template>
  <div class="card mb-4">
    <div class="card-body">
      <h2 class="h5 card-title">Kalender abonnieren</h2>
      <p class="card-text text-body-secondary">
        Diese Adresse im Kalenderprogramm als Abonnement hinzufügen. Der Kalender enthält pro Tag
        einen ganztägigen Termin „Kinoprogramm“ mit allen Filmen und Uhrzeiten.
      </p>
      <div class="input-group mb-3">
        <input
          class="form-control font-monospace"
          type="text"
          readonly
          aria-label="Kalender-Adresse"
          :value="icalUrl"
          data-test="ical-url"
          @focus="($event.target as HTMLInputElement).select()"
        />
        <button class="btn btn-outline-secondary" type="button" data-test="copy" @click="copy">
          {{ copied ? "Kopiert" : "Kopieren" }}
        </button>
      </div>
      <a class="btn btn-primary me-2" :href="webcal" data-test="subscribe">Im Kalender öffnen</a>
      <a class="btn btn-link" :href="icalUrl" data-test="download">Als Datei herunterladen</a>
    </div>
  </div>
</template>
