# Entities

🇫🇷 [Version française](../fr/entities.md) · [Documentation index](README.md)

The integration creates one device for the switch and one device per port
(linked to the switch). The entity names below are prefixed with the device name.

## Per port

| Entity | Type | Enabled by default | Notes |
|---|---|---|---|
| Link | Binary sensor (connectivity) | yes | Attributes `speed` (Mbit/s) and `setting` (`Auto`, `Disable`…). |
| Degraded link | Binary sensor (problem) | ports with an expected speed only | On when the port has no link or links slower than its expected speed (see the options). Off for a disabled port. Attributes `expected_speed` and `speed`. |
| Speed | Sensor, Mbit/s | yes | Negotiated speed: 10, 100 or 1000; 0 without link. |
| Port enabled | Switch (configuration) | yes | Off = port disabled (`Disable`), on = `Auto`. Not created for protected ports. Disabling a port does not cut its PoE power. |
| CRC errors | Sensor (diagnostic), total increasing | yes | Counter of the switch; it goes back to 0 when the switch restarts. |
| Received rate, Sent rate, Total rate | Sensor, Mbit/s | traffic ports only | Computed between two readings. The last counters are kept on disk, so rates are known right after a reload or a restart of Home Assistant (if the last reading is less than one hour old). Unknown on the very first reading and after a counter reset. |
| Received data, Sent data | Sensor, data size, total increasing | no | Byte counters of the switch, for statistics or the energy-style dashboards. |

## Switch

| Entity | Type | Notes |
|---|---|---|
| Connected ports | Sensor | Number of ports with a link. |
| CRC errors | Sensor, total increasing | Sum of all ports; attribute `ports_with_errors`. |
| Connection | Binary sensor (diagnostic) | On when the last reading worked. |
| Last error | Sensor (diagnostic) | `none`, `cannot_connect`, `invalid_auth`, `invalid_response`, `paused`, `unknown`. |
| Next login attempt | Timestamp (diagnostic) | Set during the one-hour pause after a refused login. |
| Read now | Button | Reads the switch at once. |

## Availability

- A failed reading keeps the last values for 15 minutes, then the entities
  become unavailable until the next successful reading.
- After a refused login, the integration waits **one hour** before logging in
  again, so that the switch does not lock the account. A repair in
  **Settings > System > Repairs** explains the pause and when it ends.

Next: [actions](actions.md).
