import "bootstrap/dist/css/bootstrap.min.css";
import { createApp } from "vue";
import { readBoot } from "@/shared/boot";
import App from "./App.vue";

const boot = readBoot();

createApp(App, { defaultCity: boot.defaultCity }).mount("#app");
