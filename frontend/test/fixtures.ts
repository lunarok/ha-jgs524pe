import type { HomeAssistant, PortData, SwitchPayload } from "../src/types";

export function port(number: number, extra: Partial<PortData> = {}): PortData {
  return {
    port: number,
    name: `Port ${number}`,
    link: false,
    speed: 0,
    setting: "Auto",
    enabled: true,
    protected: false,
    crc: 0,
    rx_mbps: null,
    tx_mbps: null,
    expected_speed: null,
    poe: number <= 12,
    link_entity: `binary_sensor.office_switch_port_${number}_link`,
    switch_entity: `switch.office_switch_port_${number}_port_enabled`,
    rx_entity: null,
    tx_entity: null,
    total_entity: null,
    ...extra,
  };
}

export function payload(): SwitchPayload {
  const ports = Array.from({ length: 24 }, (_, i) => port(i + 1));
  ports[0] = port(1, { name: "Living room", link: true, speed: 1000, rx_mbps: 1.5, tx_mbps: 0.25 });
  ports[1] = port(2, { name: "Bedroom", link: true, speed: 100, expected_speed: 1000, crc: 3 });
  ports[2] = port(3, { name: "Camera", expected_speed: 100 });
  ports[4] = port(5, { setting: "Disable", enabled: false });
  ports[19] = port(20, { name: "Router", link: true, speed: 1000, protected: true });
  return {
    entry_id: "entry1",
    title: "Office switch",
    device_id: "device1",
    model: "JGS524PE",
    firmware: "V2.6.0.43",
    port_count: 24,
    connected: true,
    last_error: "none",
    last_update: "2026-01-01T00:00:00+00:00",
    ports,
  };
}

export interface FakeHass extends HomeAssistant {
  calls: { domain: string; service: string; data: Record<string, unknown> }[];
  messages: Record<string, unknown>[];
}

export function fakeHass(data: SwitchPayload, language = "en"): FakeHass {
  const hass: FakeHass = {
    language,
    locale: { language },
    themes: { darkMode: false },
    calls: [],
    messages: [],
    connection: {
      async subscribeMessage<T>(callback: (message: T) => void, message: Record<string, unknown>) {
        hass.messages.push(message);
        callback(data as unknown as T);
        return () => undefined;
      },
    },
    async callWS<T>(message: Record<string, unknown>): Promise<T> {
      hass.messages.push(message);
      if (message.type === "config_entries/get") {
        return [{ entry_id: "entry1", state: "loaded" }] as unknown as T;
      }
      return {} as T;
    },
    async callService(domain, service, data) {
      hass.calls.push({ domain, service, data });
      return undefined;
    },
  };
  return hass;
}
