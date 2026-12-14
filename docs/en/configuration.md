# Configuration

🇫🇷 [Version française](../fr/configuration.md) · [Documentation index](README.md)

## Add the switch

1. Go to **Settings > Devices & services > Add integration** and choose
   **Netgear JGS524PE**.
2. Enter the **host** (IP address of the switch, for example `192.0.2.10`) and
   the **password** of its web interface.
3. Home Assistant logs in, reads the switch information and logs out. The switch
   is identified by its MAC address, so it cannot be added twice.

Errors you may see:

| Error | What to do |
|---|---|
| The switch does not answer | Check the address, and that Home Assistant can reach the switch over HTTP. |
| The switch refused the login | Check the password. Also close the switch web page in your browser: the switch accepts **only one admin session at a time**. |
| Not a supported model | Only the JGS524PE is supported for now. |

> **One admin session at a time.** Each reading opens the admin session of the
> switch for a few seconds. If you are logged in to the web interface at that
> moment, one of the two sessions is logged out. Log out of the web interface
> when you are done.

## Options

Open the integration and choose **Configure**.

| Option | Default | Description |
|---|---|---|
| Reading interval | 5 min | Minutes between two readings (1 to 60). A short interval logs you out of the web interface more often. |
| Protected ports | none | Ports that can never be disabled from Home Assistant. Choose at least the port of the Home Assistant server and the port of your router: disabling them would cut Home Assistant off the network. They get no switch, and the `set_port_state` action refuses them. |
| Traffic ports | none | Ports whose traffic sensors (received, sent, total) are enabled. The traffic sensors of the other ports exist but are disabled; you can enable any of them by hand. |
| Expected speeds | none | In the collapsible **Expected speeds** section: the ports whose device should link at 1 Gbit/s, 100 Mbit/s or 10 Mbit/s. Each port listed gets a **Degraded link** sensor, and the card colours it orange (slower than expected) or red (no link). A port can only be in one list. |

The integration reloads when you save the options.

## Port names

Each port is a device named **Port N**, or the port description set in the
switch. To give a port a name, open its device and rename it (for example
"Living room"). The new name is also returned by the
[`get_ports`](actions.md#get-ports) action.

## Password change

If the password of the switch changes, the readings are refused. After three
refused logins in a row (one hour apart), Home Assistant asks for the new
password. You can also change the address or the password at any time with
**Reconfigure** in the menu of the integration.

## Remove

Delete the integration from **Settings > Devices & services**. Nothing is
changed on the switch: ports you disabled stay disabled.

Next: [entities](entities.md).
