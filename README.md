<p align="center"><img src="custom_components/jgs524pe/brand/logo.png" alt="JGS524PE for Home Assistant" width="320"></p>

# Netgear JGS524PE for Home Assistant

🇫🇷 [Lire en français](README.fr.md)

Custom integration (HACS) for the **Netgear JGS524PE** switch (24 Gigabit ports,
12 PoE), driven through its web interface, without any cloud.

- Link, speed and CRC errors of every port; traffic per port in Mbit/s.
- Expected speed per port, with a **degraded link** sensor when a device links
  slower than expected or not at all.
- Enable or disable a port from Home Assistant, with **protected ports** that
  can never be disabled (the port of Home Assistant, of the router…).
- Actions to switch several ports at once and to get the port list for
  templates and scripts.
- Respects the switch: one admin session at a time, always logged out, one-hour
  pause after a refused login so that the account is never locked.
- A Lovelace card, loaded automatically: front panel of the switch, port list
  and 24-hour traffic chart.
- Configuration from the UI, English and French.

This project is not affiliated with, endorsed by or sponsored by NETGEAR.

## Documentation

1. [Installation](docs/en/installation.md)
2. [Configuration](docs/en/configuration.md)
3. [Entities](docs/en/entities.md)
4. [Actions](docs/en/actions.md)
5. [Lovelace card](docs/en/card.md)
6. [Troubleshooting and FAQ](docs/en/troubleshooting.md)

## Roadmap

1. **0.1**: switch client, configuration from the UI, port and switch entities,
   port switches with protected ports, actions, diagnostics, icon, translations
   and documentation.
2. **0.2**: Lovelace card (front panel, port list, traffic chart).
3. **0.3**: expected speed per port and degraded link sensor.
4. **1.0**: first stable release.
5. **Next**: clear the counters, restart the switch and write port names, once
   their forms are confirmed on the switch; other models of the family.

## Contributing

One pull request = one release: bump the version in
`custom_components/jgs524pe/manifest.json` and fill in the English and French
release notes of the pull request template. See [CLAUDE.md](CLAUDE.md) for the
project rules.

## License

[GPL-3.0](LICENSE)
