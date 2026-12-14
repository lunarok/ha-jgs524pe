import type { PortData } from "./types";

export type PortState = "ok" | "slow" | "missing" | "empty" | "disabled" | "unknown";

export const PORT_STATES: PortState[] = ["ok", "slow", "missing", "empty", "disabled"];

/** Classify a port the way the dashboard colours it. */
export function portState(port: PortData): PortState {
  if (port.enabled === false) return "disabled";
  if (port.link === null) return "unknown";
  const expected = port.expected_speed ?? 0;
  if (!port.link) return expected > 0 ? "missing" : "empty";
  if (expected > 0 && (port.speed ?? 0) < expected) return "slow";
  return "ok";
}

/** 1000 -> "1 Gbit/s", 100 -> "100 Mbit/s". */
export function formatSpeed(mbps: number | null | undefined): string {
  if (!mbps) return "-";
  return mbps >= 1000 ? `${mbps / 1000} Gbit/s` : `${mbps} Mbit/s`;
}

export function formatRate(mbps: number | null | undefined, locale?: string): string {
  if (mbps === null || mbps === undefined) return "-";
  const digits = mbps >= 100 ? 0 : mbps >= 10 ? 1 : 2;
  return `${mbps.toLocaleString(locale, { maximumFractionDigits: digits })} Mbit/s`;
}

/** Ports in front-panel order: odd ports on the top row, even ports below. */
export function frontRows(count: number): [number[], number[]] {
  const top: number[] = [];
  const bottom: number[] = [];
  for (let port = 1; port <= count; port++) (port % 2 ? top : bottom).push(port);
  return [top, bottom];
}
