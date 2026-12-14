<p align="center"><img src="custom_components/jgs524pe/brand/logo.png" alt="JGS524PE pour Home Assistant" width="320"></p>

# Netgear JGS524PE pour Home Assistant

🇬🇧 [Read in English](README.md)

Intégration personnalisée (HACS) pour le switch **Netgear JGS524PE** (24 ports
Gigabit, dont 12 PoE), pilotée par son interface web, sans cloud.

- Lien, vitesse et erreurs CRC de chaque port ; débits par port en Mbit/s.
- Vitesse attendue par port, avec un capteur de **lien dégradé** quand un
  appareil se connecte moins vite que prévu ou pas du tout.
- Activation ou coupure d'un port depuis Home Assistant, avec des **ports
  protégés** qu'on ne peut jamais couper (celui de Home Assistant, du routeur…).
- Actions pour commander plusieurs ports d'un coup et obtenir la liste des ports
  dans les modèles et les scripts.
- Respect du switch : une seule session d'administration à la fois, toujours
  déconnectée, pause d'une heure après un refus de connexion pour ne jamais
  bloquer le compte.
- Une carte Lovelace, chargée automatiquement : face avant du switch, liste
  des ports et graphique des débits sur 24 h.
- Configuration depuis l'interface, en anglais et en français.

Ce projet n'est ni affilié à NETGEAR, ni approuvé ou soutenu par NETGEAR.

## Documentation

1. [Installation](docs/fr/installation.md)
2. [Configuration](docs/fr/configuration.md)
3. [Entités](docs/fr/entities.md)
4. [Actions](docs/fr/actions.md)
5. [Carte Lovelace](docs/fr/card.md)
6. [Dépannage et FAQ](docs/fr/troubleshooting.md)

## Feuille de route

1. **0.1** : client du switch, configuration depuis l'interface, entités des
   ports et du switch, interrupteurs de port avec ports protégés, actions,
   diagnostics, icône, traductions et documentation.
2. **0.2** : carte Lovelace (face avant, liste des ports, graphique des débits).
3. **0.3** : vitesse attendue par port et capteur de lien dégradé.
4. **1.0** : première version stable.
5. **Ensuite** : effacement des compteurs, redémarrage du switch et écriture des
   noms de port, une fois leurs formulaires confirmés sur le switch ; autres
   modèles de la famille.

## Contribuer

Une pull request = une release : montez la version dans
`custom_components/jgs524pe/manifest.json` et remplissez les notes de version en
anglais et en français du modèle de pull request. Les règles du projet sont dans
[CLAUDE.md](CLAUDE.md).

## Licence

[GPL-3.0](LICENSE)
