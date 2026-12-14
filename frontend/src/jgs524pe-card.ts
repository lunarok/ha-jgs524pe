import { LitElement, css, html, nothing } from "lit";
import { localize, type TranslationKey } from "./i18n";
import { PORT_STATES, formatRate, formatSpeed, frontRows, portState, type PortState } from "./status";
import "./traffic";
import "./editor";
import type { CardConfig, CardView, HomeAssistant, PortData, SwitchPayload } from "./types";

export const CARD_TYPE = "jgs524pe-card";
const DOMAIN = "jgs524pe";
const VIEWS: CardView[] = ["front", "list", "both"];

const STATE_ICONS: Partial<Record<PortState, string>> = {
  slow: "mdi:speedometer-slow",
  missing: "mdi:alert-circle-outline",
  disabled: "mdi:cancel",
};

function shortSpeed(port: PortData): string {
  if (!port.link || !port.speed) return "";
  return port.speed >= 1000 ? `${port.speed / 1000}G` : `${port.speed}M`;
}

export class Jgs524peCard extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
    _data: { state: true },
    _error: { state: true },
    _selected: { state: true },
    _confirm: { state: true },
    _busy: { state: true },
    _actionError: { state: true },
  };

  hass?: HomeAssistant;
  _config?: CardConfig;
  _data?: SwitchPayload;
  _error?: string;
  _selected: number | null = null;
  _confirm = false;
  _busy = false;
  _actionError?: string;
  private _unsubscribe?: Promise<() => void>;
  private _resolving = false;

  static getConfigElement(): HTMLElement {
    return document.createElement("jgs524pe-card-editor");
  }

  static getStubConfig(): CardConfig {
    return { type: `custom:${CARD_TYPE}` };
  }

  setConfig(config: CardConfig): void {
    if (!config) throw new Error("Invalid configuration");
    if (config.view && !VIEWS.includes(config.view)) {
      throw new Error(`view must be one of ${VIEWS.join(", ")}`);
    }
    if (config.traffic_ports && !Array.isArray(config.traffic_ports)) {
      throw new Error("traffic_ports must be a list of port numbers");
    }
    if (this._config?.entry !== config.entry) this._unsubscribeAll();
    this._config = config;
  }

  getCardSize(): number {
    const view = this._config?.view ?? "both";
    return (view === "list" ? 0 : 3) + (view === "front" ? 0 : 6) + (this._config?.traffic_ports?.length ? 4 : 0);
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  connectedCallback(): void {
    super.connectedCallback();
    this._subscribe();
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    this._unsubscribeAll();
  }

  protected updated(): void {
    this._subscribe();
  }

  private _unsubscribeAll(): void {
    const pending = this._unsubscribe;
    this._unsubscribe = undefined;
    pending?.then((unsub) => unsub()).catch(() => undefined);
  }

  private async _subscribe(): Promise<void> {
    if (!this.hass || !this._config || !this.isConnected || this._unsubscribe || this._resolving) return;
    let entry = this._config.entry;
    if (!entry) {
      this._resolving = true;
      try {
        const entries = await this.hass.callWS<{ entry_id: string; state: string }[]>({
          type: "config_entries/get",
          domain: DOMAIN,
        });
        entry = (entries.find((e) => e.state === "loaded") ?? entries[0])?.entry_id;
      } catch {
        entry = undefined;
      } finally {
        this._resolving = false;
      }
      if (!entry) {
        this._error = localize(this.hass, "error.no_entry");
        return;
      }
      if (this._unsubscribe || !this.isConnected) return;
    }
    this._error = undefined;
    this._unsubscribe = this.hass.connection.subscribeMessage<SwitchPayload>(
      (data) => {
        this._data = data;
        this._error = undefined;
      },
      { type: `${DOMAIN}/subscribe_ports`, entry_id: entry },
    );
    this._unsubscribe.catch((err: { code?: string; message?: string }) => {
      this._unsubscribe = undefined;
      const key = `error.${err?.code}` as TranslationKey;
      this._error = ["not_loaded", "not_found"].includes(err?.code ?? "")
        ? localize(this.hass, key)
        : localize(this.hass, "error.generic", { error: err?.message ?? String(err) });
    });
  }

  private _t(key: TranslationKey, values?: Record<string, string | number>): string {
    return localize(this.hass, key, values);
  }

  render() {
    if (!this._config) return nothing;
    const config = this._config;
    const data = this._data;
    const title = config.title ?? data?.title ?? "";
    const view = config.view ?? "both";
    const selected = data?.ports.find((p) => p.port === this._selected);
    return html`
      <ha-card class=${config.compact ? "compact" : ""}>
        ${title ? html`<h1 class="card-header">${title}</h1>` : nothing}
        <div class="content">
          ${this._error ? html`<div class="error">${this._error}</div>` : nothing}
          ${data && !data.connected ? html`<div class="warning">${this._t("status.offline")}</div>` : nothing}
          ${data && view !== "list" ? this._renderFront(data) : nothing}
          ${selected ? this._renderDetails(selected) : nothing}
          ${data && view !== "front" ? this._renderList(data) : nothing}
          ${data && config.show_legend !== false ? this._renderLegend(data) : nothing}
          ${data && config.traffic_ports?.length
            ? html`<jgs524pe-traffic
                .hass=${this.hass}
                .ports=${config.traffic_ports
                  .map((n) => data.ports.find((p) => p.port === Number(n)))
                  .filter((p): p is PortData => !!p)}
              ></jgs524pe-traffic>`
            : nothing}
        </div>
      </ha-card>
    `;
  }

  private _renderFront(data: SwitchPayload) {
    const byNumber = new Map(data.ports.map((p) => [p.port, p]));
    const rows = frontRows(data.port_count);
    const half = Math.ceil(rows[0].length / 2);
    return html`
      <div class="panel" role="group" aria-label=${data.model ?? "JGS524PE"}>
        ${rows.map(
          (row, rowIndex) => html`<div class="row ${rowIndex ? "bottom" : "top"}">
            ${row.map((number, i) => {
              const port = byNumber.get(number);
              return html`${i === half ? html`<span class="gap"></span>` : nothing}${port
                ? this._renderPort(port)
                : html`<span class="port unknown"></span>`}`;
            })}
          </div>`,
        )}
      </div>
    `;
  }

  private _renderPort(port: PortData) {
    const state = portState(port);
    const icon = STATE_ICONS[state];
    const label = `${this._t("port.port")} ${port.port} · ${port.name} · ${this._t(`state.${state}`)}`;
    return html`<button
      class="port ${state} ${this._selected === port.port ? "selected" : ""}"
      title=${label}
      aria-label=${label}
      aria-pressed=${this._selected === port.port}
      @click=${() => this._select(port.port)}
    >
      <span class="number">${port.port}</span>
      ${icon ? html`<ha-icon class="state-icon" .icon=${icon}></ha-icon>` : html`<span class="speed">${shortSpeed(port)}</span>`}
      ${port.poe ? html`<span class="poe" aria-hidden="true"></span>` : nothing}
      ${port.crc ? html`<span class="crc" title="${this._t("port.crc")}: ${port.crc}"></span>` : nothing}
    </button>`;
  }

  private _select(port: number): void {
    this._selected = this._selected === port ? null : port;
    this._confirm = false;
    this._actionError = undefined;
  }

  private _renderDetails(port: PortData) {
    const state = portState(port);
    const lang = this.hass?.locale?.language;
    const canToggle = port.enabled !== null && !(port.enabled && port.protected) && !!this._data?.device_id;
    const verb = port.enabled ? "disable" : "enable";
    return html`
      <div class="details ${state}">
        <div class="details-header">
          <span class="dot ${state}"></span>
          <button class="link name" @click=${() => this._moreInfo(port.link_entity)}>
            ${this._t("port.port")} ${port.port} · ${port.name}
          </button>
          <button class="icon-button" aria-label=${this._t("action.close")} @click=${() => this._select(port.port)}>×</button>
        </div>
        <dl>
          <dt>${this._t("port.link")}</dt>
          <dd>${this._t(`state.${state}`)}${port.poe ? html` · ${this._t("port.poe")}` : nothing}</dd>
          <dt>${this._t("port.speed")}</dt>
          <dd>${port.link ? formatSpeed(port.speed) : this._t("port.no_link")}</dd>
          ${port.expected_speed
            ? html`<dt>${this._t("port.expected")}</dt>
                <dd>${formatSpeed(port.expected_speed)}</dd>`
            : nothing}
          <dt>${this._t("port.setting")}</dt>
          <dd>${port.setting ?? "-"}</dd>
          <dt>${this._t("port.crc")}</dt>
          <dd>${port.crc ?? "-"}</dd>
          <dt>${this._t("port.rx")}</dt>
          <dd>${formatRate(port.rx_mbps, lang)}</dd>
          <dt>${this._t("port.tx")}</dt>
          <dd>${formatRate(port.tx_mbps, lang)}</dd>
        </dl>
        ${port.enabled && port.protected ? html`<div class="note">${this._t("port.protected")}</div>` : nothing}
        ${canToggle
          ? html`<div class="actions">
              ${this._confirm
                ? html`<span class="confirm">${this._t(`action.confirm_${verb}`, { port: port.port })}</span>
                    <button class="button" @click=${() => (this._confirm = false)} ?disabled=${this._busy}>
                      ${this._t("action.cancel")}
                    </button>
                    <button class="button primary ${verb}" @click=${() => this._toggle(port)} ?disabled=${this._busy}>
                      ${this._t(`action.${verb}`)}
                    </button>`
                : html`<button class="button ${verb}" @click=${() => (this._confirm = true)}>${this._t(`action.${verb}`)}</button>`}
            </div>`
          : nothing}
        ${this._actionError ? html`<div class="error">${this._actionError}</div>` : nothing}
      </div>
    `;
  }

  private async _toggle(port: PortData): Promise<void> {
    if (!this.hass || !this._data?.device_id) return;
    this._busy = true;
    this._actionError = undefined;
    try {
      await this.hass.callService(DOMAIN, "set_port_state", {
        device_id: this._data.device_id,
        ports: [port.port],
        enabled: !port.enabled,
      });
      this._confirm = false;
    } catch (err) {
      this._actionError = (err as { message?: string })?.message ?? String(err);
    } finally {
      this._busy = false;
    }
  }

  private _moreInfo(entityId: string | null): void {
    if (!entityId) return;
    this.dispatchEvent(
      new CustomEvent("hass-more-info", { detail: { entityId }, bubbles: true, composed: true }),
    );
  }

  private _renderList(data: SwitchPayload) {
    return html`
      <table class="list">
        <thead>
          <tr>
            <th class="num">${this._t("port.port")}</th>
            <th>${this._t("port.name")}</th>
            <th>${this._t("port.link")}</th>
            <th class="num">${this._t("port.crc")}</th>
          </tr>
        </thead>
        <tbody>
          ${data.ports.map((port) => {
            const state = portState(port);
            return html`<tr
              class=${this._selected === port.port ? "selected" : ""}
              @click=${() => this._select(port.port)}
            >
              <td class="num">${port.port}</td>
              <td class="name">${port.name}</td>
              <td>
                <span class="dot ${state}"></span>
                ${state === "disabled"
                  ? this._t("state.disabled")
                  : port.link
                    ? formatSpeed(port.speed)
                    : this._t(state === "missing" ? "state.missing" : "port.no_link")}
              </td>
              <td class="num ${port.crc ? "has-crc" : ""}">${port.crc ?? "-"}</td>
            </tr>`;
          })}
        </tbody>
      </table>
    `;
  }

  private _renderLegend(data: SwitchPayload) {
    const hasExpected = data.ports.some((p) => p.expected_speed);
    const states = PORT_STATES.filter((s) => hasExpected || (s !== "slow" && s !== "missing"));
    return html`<div class="legend">
      ${states.map((s) => html`<span class="item"><span class="dot ${s}"></span>${this._t(`state.${s}`)}</span>`)}
      <span class="item"><span class="crc-dot"></span>${this._t("port.crc")}</span>
      <span class="item"><span class="poe-mark"></span>${this._t("port.poe")}</span>
    </div>`;
  }

  static styles = css`
    :host {
      --jgs-ok: var(--success-color, #43a047);
      --jgs-slow: var(--warning-color, #ffa600);
      --jgs-missing: var(--error-color, #db4437);
      --jgs-empty: color-mix(in srgb, var(--primary-text-color, #212121) 14%, transparent);
      --jgs-disabled: #3c3c3c;
      --jgs-panel: color-mix(in srgb, var(--primary-text-color, #212121) 6%, var(--card-background-color, #fff));
      display: block;
    }
    .content {
      padding: 0 16px 16px;
    }
    ha-card:not(:has(.card-header)) .content {
      padding-top: 16px;
    }
    .compact .content {
      padding: 0 8px 8px;
    }
    .error,
    .warning {
      padding: 8px;
      border-radius: 6px;
      margin-bottom: 8px;
      color: var(--primary-text-color);
    }
    .error {
      background: color-mix(in srgb, var(--jgs-missing) 18%, transparent);
    }
    .warning {
      background: color-mix(in srgb, var(--jgs-slow) 20%, transparent);
    }
    .panel {
      background: var(--jgs-panel);
      border-radius: 8px;
      padding: 8px;
      display: grid;
      gap: 6px;
      overflow-x: auto;
    }
    .row {
      display: grid;
      grid-template-columns: repeat(6, minmax(24px, 1fr)) 10px repeat(6, minmax(24px, 1fr));
      gap: 4px;
    }
    .port {
      position: relative;
      aspect-ratio: 1 / 0.9;
      border: none;
      border-radius: 4px;
      padding: 0;
      cursor: pointer;
      font: inherit;
      font-size: 11px;
      line-height: 1.1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: #fff;
      background: var(--jgs-empty);
      outline-offset: 2px;
      clip-path: polygon(0 0, 100% 0, 100% 78%, 72% 78%, 72% 100%, 28% 100%, 28% 78%, 0 78%);
    }
    .row.bottom .port {
      clip-path: polygon(0 22%, 28% 22%, 28% 0, 72% 0, 72% 22%, 100% 22%, 100% 100%, 0 100%);
    }
    .compact .port {
      font-size: 10px;
    }
    .port.ok {
      background: var(--jgs-ok);
    }
    .port.slow {
      background: var(--jgs-slow);
    }
    .port.missing {
      background: var(--jgs-missing);
    }
    .port.empty,
    .port.unknown {
      color: var(--primary-text-color);
    }
    .port.disabled {
      background: repeating-linear-gradient(135deg, var(--jgs-disabled) 0 4px, #555 4px 8px);
    }
    .port.selected {
      outline: 2px solid var(--primary-color);
    }
    .port:focus-visible {
      outline: 2px solid var(--primary-color);
    }
    .port .number {
      font-weight: 600;
    }
    .row.bottom .port .number {
      margin-top: 18%;
    }
    .row.top .port .number {
      margin-top: -18%;
    }
    .port .speed {
      font-size: 9px;
      opacity: 0.9;
    }
    .state-icon {
      --mdc-icon-size: 14px;
    }
    .port .poe {
      position: absolute;
      left: 3px;
      width: 5px;
      height: 5px;
      border-radius: 1px;
      background: #ffd54f;
      box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.35);
    }
    .row.top .port .poe {
      top: 3px;
    }
    .row.bottom .port .poe {
      bottom: 3px;
    }
    .port .crc,
    .crc-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--jgs-missing);
      box-shadow: 0 0 0 1.5px #fff;
    }
    .port .crc {
      position: absolute;
      right: 3px;
    }
    .row.top .port .crc {
      top: 3px;
    }
    .row.bottom .port .crc {
      bottom: 3px;
    }
    .gap {
      display: block;
    }
    .details {
      margin-top: 8px;
      border: 1px solid var(--divider-color);
      border-radius: 8px;
      padding: 8px 12px;
    }
    .details-header {
      display: flex;
      align-items: center;
      gap: 8px;
      font-weight: 500;
    }
    .details dl {
      display: grid;
      grid-template-columns: max-content 1fr;
      gap: 2px 12px;
      margin: 8px 0;
      font-size: 14px;
    }
    .details dt {
      color: var(--secondary-text-color);
    }
    .details dd {
      margin: 0;
    }
    .link,
    .icon-button {
      background: none;
      border: none;
      color: inherit;
      font: inherit;
      cursor: pointer;
      padding: 0;
      text-align: left;
    }
    .icon-button {
      margin-left: auto;
      font-size: 20px;
      line-height: 1;
      color: var(--secondary-text-color);
    }
    .actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .confirm {
      flex: 1 1 auto;
    }
    .button {
      border: 1px solid var(--divider-color);
      border-radius: 18px;
      padding: 6px 14px;
      background: none;
      color: var(--primary-text-color);
      font: inherit;
      cursor: pointer;
    }
    .button.primary.disable {
      background: var(--jgs-missing);
      border-color: var(--jgs-missing);
      color: #fff;
    }
    .button.primary.enable {
      background: var(--primary-color);
      border-color: var(--primary-color);
      color: var(--text-primary-color, #fff);
    }
    .button[disabled] {
      opacity: 0.5;
      cursor: default;
    }
    .note {
      font-size: 12px;
      color: var(--secondary-text-color);
    }
    .list {
      width: 100%;
      border-collapse: collapse;
      margin-top: 8px;
      font-size: 14px;
    }
    .compact .list {
      font-size: 12px;
    }
    .list th {
      text-align: left;
      font-weight: 500;
      color: var(--secondary-text-color);
      border-bottom: 1px solid var(--divider-color);
      padding: 4px;
    }
    .list td {
      padding: 3px 4px;
      border-bottom: 1px solid color-mix(in srgb, var(--divider-color) 50%, transparent);
    }
    .list tr {
      cursor: pointer;
    }
    .list tr.selected td {
      background: color-mix(in srgb, var(--primary-color) 12%, transparent);
    }
    .list .num {
      text-align: right;
      font-variant-numeric: tabular-nums;
      width: 1%;
      white-space: nowrap;
    }
    .list .name {
      overflow-wrap: anywhere;
    }
    .list .has-crc {
      color: var(--jgs-missing);
      font-weight: 600;
    }
    .dot {
      display: inline-block;
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--jgs-empty);
      vertical-align: baseline;
      margin-right: 4px;
      flex: none;
    }
    .dot.ok {
      background: var(--jgs-ok);
    }
    .dot.slow {
      background: var(--jgs-slow);
    }
    .dot.missing {
      background: var(--jgs-missing);
    }
    .dot.disabled {
      background: repeating-linear-gradient(135deg, var(--jgs-disabled) 0 2px, #777 2px 4px);
    }
    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 4px 12px;
      margin-top: 8px;
      font-size: 12px;
      color: var(--secondary-text-color);
    }
    .legend .item {
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }
    .legend .dot {
      margin-right: 0;
    }
    .poe-mark {
      width: 6px;
      height: 6px;
      border-radius: 1px;
      background: #ffd54f;
      box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.35);
    }
  `;
}

if (!customElements.get(CARD_TYPE)) {
  customElements.define(CARD_TYPE, Jgs524peCard);
}

declare global {
  interface Window {
    customCards?: { type: string; name: string; description: string; preview?: boolean }[];
  }
}

window.customCards = window.customCards ?? [];
if (!window.customCards.some((c) => c.type === CARD_TYPE)) {
  window.customCards.push({
    type: CARD_TYPE,
    name: localize(undefined, "card.name"),
    description: localize(undefined, "card.description"),
    preview: true,
  });
}
