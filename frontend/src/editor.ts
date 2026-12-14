import { LitElement, html, nothing } from "lit";
import { localize, type TranslationKey } from "./i18n";
import type { CardConfig, HomeAssistant } from "./types";

const PORTS = Array.from({ length: 24 }, (_, i) => String(i + 1));

export class Jgs524peCardEditor extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
  };

  hass?: HomeAssistant;
  _config?: CardConfig;

  setConfig(config: CardConfig): void {
    this._config = config;
  }

  private _schema() {
    const t = (key: TranslationKey) => localize(this.hass, key);
    return [
      { name: "entry", selector: { config_entry: { integration: "jgs524pe" } } },
      { name: "title", selector: { text: {} } },
      {
        name: "view",
        selector: {
          select: {
            mode: "dropdown",
            options: [
              { value: "both", label: t("editor.view_both") },
              { value: "front", label: t("editor.view_front") },
              { value: "list", label: t("editor.view_list") },
            ],
          },
        },
      },
      { name: "traffic_ports", selector: { select: { multiple: true, mode: "dropdown", options: PORTS } } },
      { name: "show_legend", selector: { boolean: {} } },
      { name: "compact", selector: { boolean: {} } },
    ];
  }

  render() {
    if (!this._config) return nothing;
    const data = {
      view: "both",
      show_legend: true,
      compact: false,
      ...this._config,
      traffic_ports: (this._config.traffic_ports ?? []).map(String),
    };
    return html`<ha-form
      .hass=${this.hass}
      .data=${data}
      .schema=${this._schema()}
      .computeLabel=${(field: { name: string }) => localize(this.hass, `editor.${field.name}` as TranslationKey)}
      @value-changed=${this._changed}
    ></ha-form>`;
  }

  private _changed(event: CustomEvent<{ value: Record<string, unknown> }>): void {
    event.stopPropagation();
    const value = { ...event.detail.value };
    const config: Record<string, unknown> = { type: this._config?.type ?? "custom:jgs524pe-card" };
    for (const [key, item] of Object.entries(value)) {
      if (key === "type") continue;
      if (item === "" || item === undefined || item === null) continue;
      if (key === "traffic_ports") {
        const ports = (item as string[]).map(Number).sort((a, b) => a - b);
        if (ports.length) config[key] = ports;
        continue;
      }
      config[key] = item;
    }
    this._config = config as unknown as CardConfig;
    this.dispatchEvent(new CustomEvent("config-changed", { detail: { config }, bubbles: true, composed: true }));
  }
}

if (!customElements.get("jgs524pe-card-editor")) {
  customElements.define("jgs524pe-card-editor", Jgs524peCardEditor);
}
