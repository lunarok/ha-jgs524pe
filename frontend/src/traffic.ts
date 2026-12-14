import { LitElement, css, html, nothing, svg } from "lit";
import { localize } from "./i18n";
import { formatRate } from "./status";
import type { HomeAssistant, PortData } from "./types";

/** Categorical slots (fixed order), light and dark steps. */
const SERIES_LIGHT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"];
const SERIES_DARK = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"];

const PERIOD_MS = 24 * 3600 * 1000;
const REFRESH_MS = 5 * 60 * 1000;
const WIDTH = 600;
const HEIGHT = 170;
const PAD = { left: 44, right: 8, top: 8, bottom: 20 };

export interface Point {
  t: number;
  v: number;
}

interface HistoryState {
  s: string;
  lu: number;
}

/** Turn a minimal history response into numeric points (ms, value). */
export function toPoints(states: HistoryState[] | undefined): Point[] {
  const points: Point[] = [];
  for (const state of states ?? []) {
    const value = Number.parseFloat(state.s);
    if (Number.isFinite(value)) points.push({ t: state.lu * 1000, v: value });
  }
  return points;
}

/** 0, then a round maximum above the largest value. */
export function niceMax(value: number): number {
  if (!(value > 0)) return 1;
  const power = 10 ** Math.floor(Math.log10(value));
  for (const step of [1, 2, 2.5, 5, 10]) {
    if (value <= step * power) return step * power;
  }
  return 10 * power;
}

/** Value of a step series at time t (last value at or before t). */
export function valueAt(points: Point[], t: number): number | null {
  let found: number | null = null;
  for (const point of points) {
    if (point.t > t) break;
    found = point.v;
  }
  return found;
}

export class Jgs524peTraffic extends LitElement {
  static properties = {
    hass: { attribute: false },
    ports: { attribute: false },
    _series: { state: true },
    _hover: { state: true },
  };

  hass?: HomeAssistant;
  ports: PortData[] = [];
  _series: Record<string, Point[]> = {};
  _hover: number | null = null;
  private _fetchedKey = "";
  private _fetchedAt = 0;
  private _end = Date.now();

  protected updated(): void {
    const ids = this._entityIds();
    const key = ids.join(",");
    if (!this.hass || !ids.length) return;
    if (key !== this._fetchedKey || Date.now() - this._fetchedAt > REFRESH_MS) {
      this._fetchedKey = key;
      this._fetchedAt = Date.now();
      void this._fetch(ids);
    }
  }

  private _entityIds(): string[] {
    return this.ports.map((p) => p.total_entity).filter((id): id is string => !!id);
  }

  private async _fetch(ids: string[]): Promise<void> {
    if (!this.hass) return;
    const end = new Date();
    const start = new Date(end.getTime() - PERIOD_MS);
    try {
      const result = await this.hass.callWS<Record<string, HistoryState[]>>({
        type: "history/history_during_period",
        start_time: start.toISOString(),
        end_time: end.toISOString(),
        entity_ids: ids,
        minimal_response: true,
        no_attributes: true,
        significant_changes_only: false,
      });
      const series: Record<string, Point[]> = {};
      for (const id of ids) series[id] = toPoints(result[id]);
      this._end = end.getTime();
      this._series = series;
    } catch {
      this._series = {};
    }
  }

  render() {
    const dark = !!this.hass?.themes?.darkMode;
    const palette = dark ? SERIES_DARK : SERIES_LIGHT;
    const shown = this.ports.slice(0, palette.length);
    const missing = shown.filter((p) => !p.total_entity);
    const lines = shown
      .map((port, index) => ({ port, color: palette[index], points: this._series[port.total_entity ?? ""] ?? [] }))
      .filter((line) => line.port.total_entity);
    const end = this._end;
    const start = end - PERIOD_MS;
    const max = niceMax(Math.max(0, ...lines.flatMap((l) => l.points.map((p) => p.v))));
    const plotW = WIDTH - PAD.left - PAD.right;
    const plotH = HEIGHT - PAD.top - PAD.bottom;
    const x = (t: number) => PAD.left + ((Math.max(t, start) - start) / PERIOD_MS) * plotW;
    const y = (v: number) => PAD.top + plotH - (v / max) * plotH;
    const path = (points: Point[]) => {
      if (!points.length) return "";
      let d = "";
      let last: Point | null = null;
      for (const point of points) {
        if (point.t < start) {
          last = point;
          continue;
        }
        if (!d) d = `M${x(last ? start : point.t)},${y(last ? last.v : point.v)}`;
        d += ` H${x(point.t)} V${y(point.v)}`;
        last = point;
      }
      if (!d && last) d = `M${x(start)},${y(last.v)}`;
      if (last) d += ` H${x(end)}`;
      return d;
    };
    const hasData = lines.some((l) => l.points.length);
    const time = (t: number) =>
      new Date(t).toLocaleTimeString(this.hass?.locale?.language, { hour: "2-digit", minute: "2-digit" });
    const hoverX = this._hover;
    const hoverT = hoverX === null ? null : start + ((hoverX - PAD.left) / plotW) * PERIOD_MS;

    return html`
      <div class="title">${localize(this.hass, "traffic.title")}</div>
      ${lines.length
        ? html`<div class="chart">
            <svg
              viewBox="0 0 ${WIDTH} ${HEIGHT}"
              role="img"
              aria-label=${localize(this.hass, "traffic.title")}
              @pointermove=${this._onMove}
              @pointerleave=${() => (this._hover = null)}
            >
              ${[0, 0.5, 1].map(
                (f) => svg`<line class="grid" x1=${PAD.left} x2=${WIDTH - PAD.right} y1=${y(max * f)} y2=${y(max * f)}></line>
                  <text class="axis" x=${PAD.left - 4} y=${y(max * f) + 3} text-anchor="end">${max * f}</text>`,
              )}
              ${[start, start + PERIOD_MS / 2, end].map(
                (t, i) => svg`<text class="axis" x=${x(t)} y=${HEIGHT - 4}
                  text-anchor=${i === 0 ? "start" : i === 2 ? "end" : "middle"}>${time(t)}</text>`,
              )}
              ${lines.map((l) => svg`<path class="line" d=${path(l.points)} stroke=${l.color}></path>`)}
              ${hoverX !== null && hoverT !== null
                ? svg`<line class="cross" x1=${hoverX} x2=${hoverX} y1=${PAD.top} y2=${PAD.top + plotH}></line>`
                : nothing}
            </svg>
            ${hoverT !== null && hasData
              ? html`<div class="tooltip" style="left:${(Math.min(hoverX!, WIDTH - 150) / WIDTH) * 100}%">
                  <div class="time">${time(hoverT)}</div>
                  ${lines.map(
                    (l) => html`<div class="row">
                      <span class="swatch" style="background:${l.color}"></span>
                      <span class="name">${l.port.port} · ${l.port.name}</span>
                      <span class="value">${formatRate(valueAt(l.points, hoverT), this.hass?.locale?.language)}</span>
                    </div>`,
                  )}
                </div>`
              : nothing}
          </div>`
        : nothing}
      ${lines.length && !hasData ? html`<div class="note">${localize(this.hass, "traffic.empty")}</div>` : nothing}
      ${lines.length > 1
        ? html`<div class="legend">
            ${lines.map(
              (l) => html`<span class="item"><span class="swatch" style="background:${l.color}"></span>${l.port.port} · ${l.port.name}</span>`,
            )}
          </div>`
        : nothing}
      ${missing.map((p) => html`<div class="note">${localize(this.hass, "traffic.missing", { port: p.port })}</div>`)}
    `;
  }

  private _onMove(event: PointerEvent): void {
    const svgEl = event.currentTarget as SVGSVGElement;
    const rect = svgEl.getBoundingClientRect();
    if (!rect.width) return;
    const px = ((event.clientX - rect.left) / rect.width) * WIDTH;
    this._hover = Math.min(Math.max(px, PAD.left), WIDTH - PAD.right);
  }

  static styles = css`
    :host {
      display: block;
    }
    .title {
      font-weight: 500;
      margin: 8px 0 4px;
      color: var(--primary-text-color);
    }
    .chart {
      position: relative;
    }
    svg {
      width: 100%;
      height: auto;
      display: block;
      touch-action: pan-y;
    }
    .grid {
      stroke: var(--divider-color, rgba(127, 127, 127, 0.25));
      stroke-width: 1;
    }
    .axis {
      fill: var(--secondary-text-color);
      font-size: 10px;
    }
    .line {
      fill: none;
      stroke-width: 2;
      stroke-linejoin: round;
    }
    .cross {
      stroke: var(--secondary-text-color);
      stroke-width: 1;
      stroke-dasharray: 3 3;
    }
    .tooltip {
      position: absolute;
      top: 0;
      pointer-events: none;
      background: var(--card-background-color, #fff);
      color: var(--primary-text-color);
      border: 1px solid var(--divider-color);
      border-radius: 6px;
      padding: 4px 8px;
      font-size: 12px;
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
      max-width: 60%;
    }
    .tooltip .time {
      color: var(--secondary-text-color);
    }
    .row,
    .item {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .row .value {
      margin-left: auto;
      padding-left: 8px;
      font-variant-numeric: tabular-nums;
    }
    .swatch {
      width: 10px;
      height: 10px;
      border-radius: 2px;
      flex: none;
    }
    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 4px 12px;
      font-size: 12px;
      color: var(--secondary-text-color);
      margin-top: 4px;
    }
    .note {
      font-size: 12px;
      color: var(--secondary-text-color);
      margin-top: 4px;
    }
  `;
}

if (!customElements.get("jgs524pe-traffic")) {
  customElements.define("jgs524pe-traffic", Jgs524peTraffic);
}
