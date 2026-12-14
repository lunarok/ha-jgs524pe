# Carte Lovelace

🇬🇧 [English version](../en/card.md)

L'intégration fournit sa propre carte. Elle est **chargée automatiquement** :
aucune ressource Lovelace à ajouter, et le navigateur récupère la nouvelle
version après chaque mise à jour de l'intégration (rechargez la page une fois si
la carte manque juste après une mise à jour).

## Ajouter la carte

Modifiez un tableau de bord, choisissez **Ajouter une carte**, puis cherchez
**Netgear JGS524PE**. Toutes les options se règlent dans l'éditeur visuel. En
YAML :

```yaml
type: custom:jgs524pe-card
title: Switch du bureau
view: both
traffic_ports: [1, 20, 21]
show_legend: true
compact: false
```

## Options

| Option | Par défaut | Description |
|---|---|---|
| `entry` | premier switch | Le switch (entrée de configuration) à afficher. Inutile avec un seul switch. |
| `title` | nom du switch | Titre de la carte. `""` pour le masquer. |
| `view` | `both` | `front` (face avant), `list` (liste des ports) ou `both` (les deux). |
| `traffic_ports` | aucun | Ports tracés sur le graphique des débits sur 24 h (8 au plus). |
| `show_legend` | `true` | Afficher la légende des couleurs. |
| `compact` | `false` | Marges et textes plus petits. |

## Ce qu'elle affiche

- **Face avant** : les 24 ports disposés comme sur le switch (impairs en haut,
  pairs en bas, ports PoE 1 à 12 repérés par un carré jaune). Chaque port est
  coloré selon son état :

  | Couleur | État |
  |---|---|
  | Vert | Lien établi (normal) |
  | Orange | Plus lent que la vitesse attendue |
  | Rouge | Appareil attendu sans lien |
  | Gris | Rien de branché |
  | Hachuré | Port désactivé |

  Les états orange et rouge demandent une vitesse attendue par port (options de
  l'intégration, **Vitesses attendues**). Une pastille rouge sur un port signale des erreurs CRC.
- **Détail d'un port** : sélectionnez un port (sur la face avant ou dans la
  liste) pour voir son nom, sa vitesse, son réglage, ses erreurs CRC et ses
  débits, avec un bouton pour le couper ou l'activer après confirmation. Le
  bouton est masqué pour les ports protégés. Sélectionnez le nom du port pour
  ouvrir son entité de lien.
- **Liste des ports** : port, appareil (le nom de l'appareil du port dans Home
  Assistant), lien et erreurs CRC.
- **Graphique des débits** : débit reçu plus envoyé des ports choisis sur les
  dernières 24 h, lu dans l'historique des capteurs **Débit total**. Ces
  capteurs sont désactivés par défaut : cochez les ports dans les options de
  l'intégration (**Ports avec débits**) ou activez les capteurs à la main.

La carte suit le thème (clair et sombre) et la langue (anglais et français) de
Home Assistant.

## Fonctionnement

La carte reçoit la liste des ports par la commande websocket
`jgs524pe/subscribe_ports`, renvoyée après chaque relevé et chaque commande.
Elle n'a besoin d'aucune entité activée, sauf les capteurs de débit pour le
graphique. Les noms viennent des appareils des ports : renommez l'appareil d'un
port dans Home Assistant pour changer son nom dans la carte.
