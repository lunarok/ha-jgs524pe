"""Constants for the Netgear JGS524PE integration."""

from datetime import timedelta
from typing import Final

DOMAIN: Final = "jgs524pe"
MANUFACTURER: Final = "Netgear"

CONF_SCAN_INTERVAL: Final = "scan_interval"
CONF_PROTECTED_PORTS: Final = "protected_ports"
CONF_TRAFFIC_PORTS: Final = "traffic_ports"
CONF_EXPECTED_SPEEDS: Final = "expected_speeds"

# Speeds (Mbit/s) a port can be expected to link at, fastest first.
EXPECTED_SPEEDS: Final = (1000, 100, 10)

DEFAULT_SCAN_INTERVAL: Final = 5  # minutes
MIN_SCAN_INTERVAL: Final = 1
MAX_SCAN_INTERVAL: Final = 60

# Entities stay available during a login pause if the last reading is recent.
STALE_AFTER: Final = timedelta(minutes=15)
# Refused logins in a row before Home Assistant asks for the password again.
REAUTH_AFTER_FAILURES: Final = 3

ISSUE_LOGIN_PAUSED: Final = "login_paused"

# Last counters kept on disk, so that rates survive a reload or a restart.
STORAGE_VERSION: Final = 1
# Counters older than this are not used to compute rates after a restart.
MAX_RESTORED_AGE: Final = timedelta(hours=1)

ATTR_PORTS: Final = "ports"
ATTR_ENABLED: Final = "enabled"
ATTR_DEVICE_ID: Final = "device_id"

SERVICE_SET_PORT_STATE: Final = "set_port_state"
SERVICE_GET_PORTS: Final = "get_ports"

# Port sensors enabled by default only on the "traffic ports" of the options.
TRAFFIC_KEYS: Final = ("rx_rate", "tx_rate", "total_rate")
