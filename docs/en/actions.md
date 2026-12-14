# Actions

🇫🇷 [Version française](../fr/actions.md) · [Documentation index](README.md)

Both actions take the switch device (or one of its port devices) as `device_id`.

## Set port state

`jgs524pe.set_port_state` enables (`Auto`) or disables ports in **one request**,
then reads the page again to check the result.

| Field | Description |
|---|---|
| `device_id` | The switch. |
| `ports` | Port numbers, for example `[5, 8]`. |
| `enabled` | `true` to enable, `false` to disable. |

Protected ports cannot be disabled: the action fails with an explicit message
and sends nothing.

```yaml
action: jgs524pe.set_port_state
data:
  device_id: 0123456789abcdef0123456789abcdef
  ports: [16, 17, 18]
  enabled: false
```

## Get ports

`jgs524pe.get_ports` returns the ports from the last reading (no new login). It
only returns a response: use it in a script with `response_variable`.

```yaml
action: jgs524pe.get_ports
data:
  device_id: 0123456789abcdef0123456789abcdef
response_variable: switch
```

Response:

```yaml
ports:
  - port: 1
    name: Living room
    link: true
    speed: 1000
    setting: Auto
    enabled: true
    protected: false
    expected_speed: 1000
    degraded: false
    crc: 0
    rx_mbps: 1.25
    tx_mbps: 0.4
```

`expected_speed` is the expected speed set in the options (`null` without one)
and `degraded` the state of the **Degraded link** sensor (`null` without an
expected speed).

Example: a template sensor counting ports slower than 1 Gbit/s, refreshed every
5 minutes.

```yaml
template:
  - trigger:
      - trigger: time_pattern
        minutes: /5
    action:
      - action: jgs524pe.get_ports
        data:
          device_id: 0123456789abcdef0123456789abcdef
        response_variable: switch
    sensor:
      - name: Slow ports
        state: >
          {{ switch.ports | selectattr('link') | selectattr('speed', 'lt', 1000) | list | count }}
        attributes:
          ports: "{{ switch.ports }}"
```

Next: [troubleshooting](troubleshooting.md).
