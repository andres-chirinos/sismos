import boliviaDepartments from "../data/geo/bolivia_departments.json";
import quadrantCountries from "../data/geo/quadrant_countries.json";

export const BOLIVIA_DEPARTMENTS = boliviaDepartments;
export const QUADRANT_COUNTRIES = quadrantCountries;

export function fmtInt(n) {
  if (n === null || n === undefined || Number.isNaN(n)) return "—";
  return new Intl.NumberFormat("es-BO", { maximumFractionDigits: 0 }).format(n);
}

export function fmtDec(n, digits = 1) {
  if (n === null || n === undefined || Number.isNaN(n)) return "—";
  return new Intl.NumberFormat("es-BO", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(n);
}

export function depthColor(regimen) {
  if (regimen === 0 || regimen === "Superficial") return "#B84A39";
  if (regimen === 1 || regimen === "Intermedia") return "#C27D2C";
  if (regimen === 2 || regimen === "Profunda") return "#1D4E6E";
  return "#848C94";
}

export function probColor(pct) {
  // Editorial muted warm-terracotta ramp (0% -> 99.9%), high contrast on #FAFAF8
  if (pct < 2) return "#F4F2EC";
  if (pct < 10) return "#E6DFD2";
  if (pct < 25) return "#E6C99E";
  if (pct < 50) return "#D99B58";
  if (pct < 75) return "#C96A43";
  if (pct < 90) return "#B84A39";
  return "#7F251B";
}

export function escapeHtml(str) {
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}
