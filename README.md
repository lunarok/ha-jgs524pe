# Netgear JGS524PE for Home Assistant

🇫🇷 [Lire en français](README.fr.md)

Custom integration (HACS) for the **Netgear JGS524PE** switch (24 Gigabit ports,
12 PoE), driven through its web interface: link and speed of each port, CRC
errors, traffic, enabling or disabling a port, with a Lovelace card.

> ⚠️ **Work in progress.** The current releases only set up the repository and its
> CI. The first usable version will be **0.1.0**.

This project is not affiliated with, endorsed by or sponsored by NETGEAR.

## Roadmap

1. **0.1**: switch client, configuration from the UI, port and switch entities,
   port switches with protected ports, `set_port_state` and `get_ports` actions,
   diagnostics, icon, translations (en, fr) and documentation.
2. **0.2**: Lovelace card (front panel, port list, traffic chart).
3. **0.3**: degraded link sensor, byte counters, clear counters, restart, port name.

## Contributing

One pull request = one release: bump the version in
`custom_components/jgs524pe/manifest.json` and fill in the English and French
release notes of the pull request template. See [CLAUDE.md](CLAUDE.md) for the
project rules.

## License

[GPL-3.0](LICENSE)
