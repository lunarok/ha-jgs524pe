# Installation

🇫🇷 [Version française](../fr/installation.md) · [Documentation index](README.md)

## Requirements

- Home Assistant 2026.10 or later.
- A Netgear **JGS524PE** switch (firmware 2.6.0.43 tested) reachable over HTTP
  from Home Assistant, and the password of its web interface.

## With HACS (recommended)

1. In HACS, open the menu ⋮ > **Custom repositories**.
2. Add `https://github.com/lunarok/ha-jgs524pe` with the type **Integration**.
3. Search for **Netgear JGS524PE** in HACS and download it.
4. Restart Home Assistant.

## By hand

1. Download `jgs524pe.zip` from the
   [latest release](https://github.com/lunarok/ha-jgs524pe/releases/latest).
2. Unzip it into `config/custom_components/jgs524pe/` (the folder must contain
   `manifest.json`).
3. Restart Home Assistant.

## Next step

[Add the switch](configuration.md).
