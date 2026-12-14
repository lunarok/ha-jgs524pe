# Troubleshooting and FAQ

🇫🇷 [Version française](../fr/troubleshooting.md) · [Documentation index](README.md)

## I am logged out of the switch web interface

The switch accepts one admin session at a time, and every reading of Home
Assistant uses it for a few seconds. Increase the reading interval while you
work in the web interface, or log out of it when you are done.

## The entities are unavailable and a repair says the login is paused

The switch refused the login, usually because the web interface was open in a
browser, or because the password changed. Home Assistant waits one hour before
trying again, so that the switch does not lock the account. Close the web page
and wait; if the password changed, use **Reconfigure** in the menu of the
integration. **Read now** does not shorten the pause.

## A port switch goes back on (or off) by itself

The switch reads the page again after each command. If the switch did not
apply the change, the action fails with a message and the entity shows the real
state. Check that nobody changed the port in the web interface at the same time.

## Traffic sensors are unknown

Rates are computed between two readings: they are unknown on the first reading
and after a counter reset (switch restart or "Clear counters").

## Does disabling a port cut PoE?

No. The `Disable` setting stops the data link, not the PoE power. The firmware
has no PoE page, so the integration cannot read or control PoE.

## Is HTTPS supported?

No: firmware 2.6.0.43 only offers HTTP. Keep the switch on a trusted network.

## Diagnostics and logs

- **Download diagnostics** from the device page: the password, MAC address,
  serial number, addresses and port names are redacted.
- To get debug logs, add to `configuration.yaml`:

  ```yaml
  logger:
    logs:
      custom_components.jgs524pe: debug
  ```

  The password is never written in the logs.

## Replace command line sensors and switches

If you used `command_line` scripts to read the switch:

1. Remove (or comment out) the scripts first: two clients would fight for the
   single admin session.
2. Add the integration, set the protected ports and the traffic ports.
3. Rename the port devices as in your old table.
4. Replace templates that read an attribute list of ports with the
   [`get_ports`](actions.md#get-ports) action or with the port entities.
