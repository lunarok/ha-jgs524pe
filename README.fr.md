# Netgear JGS524PE pour Home Assistant

🇬🇧 [Read in English](README.md)

Intégration personnalisée (HACS) pour le switch **Netgear JGS524PE** (24 ports
Gigabit, dont 12 PoE), pilotée par son interface web : lien et vitesse de chaque
port, erreurs CRC, débits, activation ou coupure d'un port, avec une carte
Lovelace.

> ⚠️ **En cours de développement.** Les versions actuelles ne mettent en place que
> le dépôt et sa CI. La première version utilisable sera la **0.1.0**.

Ce projet n'est ni affilié à NETGEAR, ni approuvé ou soutenu par NETGEAR.

## Feuille de route

1. **0.1** : client du switch, configuration depuis l'interface, entités des ports
   et du switch, interrupteurs de port avec ports protégés, actions
   `set_port_state` et `get_ports`, diagnostics, icône, traductions (en, fr) et
   documentation.
2. **0.2** : carte Lovelace (face avant, liste des ports, graphique des débits).
3. **0.3** : capteur de lien dégradé, compteurs d'octets, effacement des
   compteurs, redémarrage, nom de port.

## Contribuer

Une pull request = une release : montez la version dans
`custom_components/jgs524pe/manifest.json` et remplissez les notes de version en
anglais et en français du modèle de pull request. Les règles du projet sont dans
[CLAUDE.md](CLAUDE.md).

## Licence

[GPL-3.0](LICENSE)
