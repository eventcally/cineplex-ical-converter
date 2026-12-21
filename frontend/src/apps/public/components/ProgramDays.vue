<script setup lang="ts">
import type { ProgramDay } from "@/shared/api";
import { formatDay } from "../format";

defineProps<{ days: ProgramDay[] }>();
</script>

<template>
  <p v-if="days.length === 0" class="text-body-secondary" data-test="empty">
    Für dieses Kino sind aktuell keine Vorstellungen eingetragen.
  </p>
  <section v-for="day in days" :key="day.date" class="mb-4" data-test="day">
    <h2 class="h5 border-bottom pb-2">{{ formatDay(day.date) }}</h2>
    <ul class="list-unstyled mb-0">
      <li
        v-for="movie in day.movies"
        :key="movie.name"
        class="d-flex flex-wrap align-items-baseline gap-2 py-1"
        data-test="movie"
      >
        <span class="fw-semibold me-auto">{{ movie.name }}</span>
        <span
          v-for="time in movie.times"
          :key="time"
          class="badge text-bg-light border fw-normal"
          >{{ time }}</span
        >
      </li>
    </ul>
  </section>
</template>
