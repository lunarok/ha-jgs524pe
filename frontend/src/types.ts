/** Data sent by the jgs524pe/subscribe_ports websocket command. */
export interface PortData {
  port: number;
  name: string;
  link: boolean | null;
  speed: number | null;
  setting: string | null;
  enabled: boolean | null;
  protected: boolean;
  crc: number | null;
  rx_mbps: number | null;
  tx_mbps: number | null;
  expected_speed?: number | null;
  poe: boolean;
  link_entity: string | null;
  switch_entity: string | null;
  rx_entity: string | null;
  tx_entity: string | null;
  total_entity: string | null;
}

export interface SwitchPayload {
  entry_id: string;
  title: string;
  device_id: string | null;
  model: string | null;
  firmware: string | null;
  port_count: number;
  connected: boolean;
  last_error: string;
  last_update: string | null;
  ports: PortData[];
}

export type CardView = "front" | "list" | "both";

export interface CardConfig {
  type: string;
  entry?: string;
  title?: string;
  view?: CardView;
  traffic_ports?: number[];
  show_legend?: boolean;
  compact?: boolean;
}

/** The small part of the Home Assistant frontend object the card uses. */
export interface HomeAssistant {
  language?: string;
  locale?: { language?: string };
  themes?: { darkMode?: boolean };
  connection: {
    subscribeMessage<T>(
      callback: (message: T) => void,
      message: Record<string, unknown>,
    ): Promise<() => void>;
  };
  callWS<T>(message: Record<string, unknown>): Promise<T>;
  callService(
    domain: string,
    service: string,
    data: Record<string, unknown>,
  ): Promise<unknown>;
}
