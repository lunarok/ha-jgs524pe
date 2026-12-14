import { afterEach, describe, expect, it } from "vitest";
import "../src/jgs524pe-card";
import type { Jgs524peCard } from "../src/jgs524pe-card";
import { formatSpeed, frontRows, portState } from "../src/status";
import { niceMax, toPoints, valueAt } from "../src/traffic";
import { fakeHass, payload, port } from "./fixtures";

async function mount(config: Record<string, unknown>, language = "en") {
  const card = document.createElement("jgs524pe-card") as Jgs524peCard;
  card.setConfig({ type: "custom:jgs524pe-card", ...config });
  const hass = fakeHass(payload(), language);
  card.hass = hass;
  document.body.appendChild(card);
  for (let i = 0; i < 5; i++) {
    await new Promise((resolve) => setTimeout(resolve, 0));
    await card.updateComplete;
  }
  return { card, hass, root: card.shadowRoot! };
}

afterEach(() => {
  document.body.innerHTML = "";
});

describe("port state", () => {
  it("classifies the ports like the dashboard", () => {
    expect(portState(port(1, { link: true, speed: 1000 }))).toBe("ok");
    expect(portState(port(1, { link: true, speed: 100, expected_speed: 1000 }))).toBe("slow");
    expect(portState(port(1, { link: false, expected_speed: 100 }))).toBe("missing");
    expect(portState(port(1, { link: false }))).toBe("empty");
    expect(portState(port(1, { enabled: false, link: false }))).toBe("disabled");
    expect(portState(port(1, { link: null }))).toBe("unknown");
  });

  it("puts odd ports on top and even ports below", () => {
    const [top, bottom] = frontRows(24);
    expect(top.slice(0, 3)).toEqual([1, 3, 5]);
    expect(bottom.slice(-2)).toEqual([22, 24]);
  });

  it("formats speeds", () => {
    expect(formatSpeed(1000)).toBe("1 Gbit/s");
    expect(formatSpeed(100)).toBe("100 Mbit/s");
    expect(formatSpeed(0)).toBe("-");
  });
});

describe("traffic helpers", () => {
  it("parses history and finds values", () => {
    const points = toPoints([
      { s: "1.5", lu: 10 },
      { s: "unavailable", lu: 20 },
      { s: "3", lu: 30 },
    ]);
    expect(points).toEqual([
      { t: 10000, v: 1.5 },
      { t: 30000, v: 3 },
    ]);
    expect(valueAt(points, 20000)).toBe(1.5);
    expect(valueAt(points, 5000)).toBeNull();
    expect(niceMax(3.2)).toBe(5);
    expect(niceMax(0)).toBe(1);
  });
});

describe("card", () => {
  it("finds the switch and draws the front panel and the list", async () => {
    const { root, hass } = await mount({});
    expect(hass.messages).toContainEqual({ type: "jgs524pe/subscribe_ports", entry_id: "entry1" });
    const ports = root.querySelectorAll(".panel .port");
    expect(ports.length).toBe(24);
    const top = root.querySelector(".row.top")!.querySelectorAll(".port");
    expect(top[0].textContent).toContain("1");
    expect(top[0].classList.contains("ok")).toBe(true);
    const bottom = root.querySelector(".row.bottom")!.querySelectorAll(".port");
    expect(bottom[0].classList.contains("slow")).toBe(true);
    expect(bottom[0].querySelector(".crc")).not.toBeNull();
    expect(top[1].classList.contains("missing")).toBe(true);
    expect(top[2].classList.contains("disabled")).toBe(true);
    expect(root.querySelectorAll(".list tbody tr").length).toBe(24);
    expect(root.querySelector(".card-header")!.textContent).toBe("Office switch");
    expect(root.querySelector(".legend")!.textContent).toContain("Slower than expected");
  });

  it("speaks French", async () => {
    const { root } = await mount({ entry: "entry1", view: "list" }, "fr");
    expect(root.querySelector(".panel")).toBeNull();
    expect(root.querySelector(".list th:nth-child(2)")!.textContent).toBe("Appareil");
    expect(root.querySelector(".legend")!.textContent).toContain("Rien de branché");
  });

  it("disables a port after a confirmation", async () => {
    const { card, root, hass } = await mount({ entry: "entry1", view: "front" });
    (root.querySelector(".row.top .port") as HTMLButtonElement).click();
    await card.updateComplete;
    expect(root.querySelector(".details")!.textContent).toContain("Living room");
    (root.querySelector(".details .button.disable") as HTMLButtonElement).click();
    await card.updateComplete;
    expect(hass.calls).toEqual([]);
    (root.querySelector(".details .button.primary") as HTMLButtonElement).click();
    await card.updateComplete;
    expect(hass.calls).toEqual([
      { domain: "jgs524pe", service: "set_port_state", data: { device_id: "device1", ports: [1], enabled: false } },
    ]);
  });

  it("hides the button of a protected port", async () => {
    const { card, root } = await mount({ entry: "entry1", view: "list" });
    (root.querySelectorAll(".list tbody tr")[19] as HTMLElement).click();
    await card.updateComplete;
    expect(root.querySelector(".details .button")).toBeNull();
    expect(root.querySelector(".details .note")!.textContent).toContain("Protected port");
  });

  it("is listed in the card picker", () => {
    expect(window.customCards?.some((c) => c.type === "jgs524pe-card")).toBe(true);
  });
});
