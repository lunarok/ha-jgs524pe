# Lovelace card

🇫🇷 [Version française](../fr/card.md)

The integration ships its own card. It is **loaded automatically**: there is
no Lovelace resource to add, and the browser fetches the new version after
every update of the integration (reload the page once if the card is missing
right after an update).

## Add the card

Edit a dashboard, choose **Add card**, then search for **Netgear JGS524PE**.
Every option can be set in the visual editor. In YAML:

```yaml
type: custom:jgs524pe-card
title: Office switch
view: both
traffic_ports: [1, 20, 21]
show_legend: true
compact: false
```

## Options

| Option | Default | Description |
|---|---|---|
| `entry` | first switch | The switch (config entry) to show. Leave it out when you have one switch. |
| `title` | switch name | Card title. Set `""` to hide it. |
| `view` | `both` | `front` (front panel), `list` (port list) or `both`. |
| `traffic_ports` | none | Ports drawn on the 24-hour traffic chart (up to 8). |
| `show_legend` | `true` | Show the colour legend. |
| `compact` | `false` | Smaller margins and text. |

## What it shows

- **Front panel**: the 24 ports laid out like the switch (odd ports on top,
  even ports below, PoE ports 1 to 12 marked with a yellow square). Each port
  is coloured by its state:

  | Colour | State |
  |---|---|
  | Green | Link up (normal) |
  | Orange | Slower than the expected speed |
  | Red | Expected device without link |
  | Grey | Nothing connected |
  | Striped | Port disabled |

  The orange and red states need an expected speed per port (integration
  options, **Expected speeds**). A red dot on a port means CRC errors.
- **Port details**: select a port (on the front panel or in the list) to see
  its name, speed, setting, CRC errors and traffic, with a button to disable
  or enable it after a confirmation. The button is hidden for protected ports.
  Select the port name to open its link entity.
- **Port list**: port, device (the name of the port device in Home
  Assistant), link and CRC errors.
- **Traffic chart**: received plus sent traffic of the chosen ports over the
  last 24 hours, read from the history of the **Total rate** sensors. Those
  sensors are disabled by default: tick the ports in the integration options
  (**Traffic ports**) or enable the sensors by hand.

The card follows the Home Assistant theme (light and dark) and language
(English and French).

## How it works

The card receives the port list through the `jgs524pe/subscribe_ports`
websocket command, sent again after every reading and every command. It does
not need any entity to be enabled, except the traffic sensors for the chart.
Port names come from the port devices: rename a port device in Home Assistant
to change its name in the card.
