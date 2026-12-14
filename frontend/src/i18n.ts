import type { HomeAssistant } from "./types";

const EN = {
  "card.name": "Netgear JGS524PE",
  "card.description": "Front panel, port list and traffic of a Netgear JGS524PE switch.",
  "error.no_entry": "No Netgear JGS524PE switch found. Add the integration first.",
  "error.not_loaded": "The switch is not loaded. Check the integration.",
  "error.not_found": "Unknown switch. Choose it again in the card options.",
  "error.generic": "Error: {error}",
  "status.offline": "Switch unreachable, last data shown",
  "state.ok": "Normal",
  "state.slow": "Slower than expected",
  "state.missing": "Expected device without link",
  "state.empty": "Nothing connected",
  "state.disabled": "Port disabled",
  "state.unknown": "Unknown",
  "port.port": "Port",
  "port.name": "Device",
  "port.link": "Link",
  "port.speed": "Speed",
  "port.expected": "Expected",
  "port.setting": "Setting",
  "port.crc": "CRC errors",
  "port.rx": "Received",
  "port.tx": "Sent",
  "port.poe": "PoE",
  "port.protected": "Protected port: it cannot be disabled from Home Assistant.",
  "port.no_link": "No link",
  "action.disable": "Disable",
  "action.enable": "Enable",
  "action.confirm_disable": "Disable port {port}?",
  "action.confirm_enable": "Enable port {port}?",
  "action.cancel": "Cancel",
  "action.close": "Close",
  "action.details": "Details",
  "traffic.title": "Traffic (24 h)",
  "traffic.missing": "Enable the \"Total rate\" sensor of port {port} to see its traffic.",
  "traffic.empty": "No traffic data yet.",
  "editor.entry": "Switch",
  "editor.title": "Title",
  "editor.view": "Display",
  "editor.view_front": "Front panel",
  "editor.view_list": "Port list",
  "editor.view_both": "Front panel and list",
  "editor.traffic_ports": "Traffic graph ports",
  "editor.show_legend": "Show the legend",
  "editor.compact": "Compact",
};

type Key = keyof typeof EN;

const FR: Record<Key, string> = {
  "card.name": "Netgear JGS524PE",
  "card.description": "Face avant, liste des ports et débits d'un switch Netgear JGS524PE.",
  "error.no_entry": "Aucun switch Netgear JGS524PE trouvé. Ajoutez d'abord l'intégration.",
  "error.not_loaded": "Le switch n'est pas chargé. Vérifiez l'intégration.",
  "error.not_found": "Switch inconnu. Choisissez-le à nouveau dans les options de la carte.",
  "error.generic": "Erreur : {error}",
  "status.offline": "Switch injoignable, dernières données affichées",
  "state.ok": "Normal",
  "state.slow": "Plus lent que prévu",
  "state.missing": "Appareil attendu sans lien",
  "state.empty": "Rien de branché",
  "state.disabled": "Port désactivé",
  "state.unknown": "Inconnu",
  "port.port": "Port",
  "port.name": "Appareil",
  "port.link": "Lien",
  "port.speed": "Vitesse",
  "port.expected": "Attendue",
  "port.setting": "Réglage",
  "port.crc": "Erreurs CRC",
  "port.rx": "Reçu",
  "port.tx": "Envoyé",
  "port.poe": "PoE",
  "port.protected": "Port protégé : il ne peut pas être coupé depuis Home Assistant.",
  "port.no_link": "Pas de lien",
  "action.disable": "Couper",
  "action.enable": "Activer",
  "action.confirm_disable": "Couper le port {port} ?",
  "action.confirm_enable": "Activer le port {port} ?",
  "action.cancel": "Annuler",
  "action.close": "Fermer",
  "action.details": "Détails",
  "traffic.title": "Débits (24 h)",
  "traffic.missing": "Activez le capteur « Débit total » du port {port} pour voir ses débits.",
  "traffic.empty": "Pas encore de données de débit.",
  "editor.entry": "Switch",
  "editor.title": "Titre",
  "editor.view": "Affichage",
  "editor.view_front": "Face avant",
  "editor.view_list": "Liste des ports",
  "editor.view_both": "Face avant et liste",
  "editor.traffic_ports": "Ports du graphique des débits",
  "editor.show_legend": "Afficher la légende",
  "editor.compact": "Compact",
};

const LANGUAGES: Record<string, Record<Key, string>> = { en: EN, fr: FR };

export function language(hass?: HomeAssistant): string {
  const lang = (hass?.locale?.language ?? hass?.language ?? navigator.language ?? "en")
    .split("-")[0]
    .toLowerCase();
  return lang in LANGUAGES ? lang : "en";
}

export function localize(
  hass: HomeAssistant | undefined,
  key: Key,
  values: Record<string, string | number> = {},
): string {
  const text = LANGUAGES[language(hass)][key] ?? EN[key];
  return text.replace(/\{(\w+)\}/g, (_, name: string) => String(values[name] ?? ""));
}

export type { Key as TranslationKey };
