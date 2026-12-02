import { defineConfig, triggers } from "cf/config";

export default defineConfig({
  worker: {
    name: "research-presented",
    compatibilityDate: "2026-12-01",
    entrypoint: "./src/index.js",
    triggers: [
      triggers.fetch({ pattern: "omshankar.app/research/presented*", zone: "omshankar.app" }),
    ],
    workersDev: false,
  },
});
