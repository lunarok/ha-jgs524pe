# Configuration

🇬🇧 [English version](../en/configuration.md) · [Sommaire](README.md)

## Ajouter le switch

1. Allez dans **Paramètres > Appareils et services > Ajouter une intégration**
   et choisissez **Netgear JGS524PE**.
2. Saisissez l'**hôte** (adresse IP du switch, par exemple `192.0.2.10`) et le
   **mot de passe** de son interface web.
3. Home Assistant se connecte, lit les informations du switch et se déconnecte.
   Le switch est identifié par son adresse MAC : il ne peut pas être ajouté deux
   fois.

Erreurs possibles :

| Erreur | Que faire |
|---|---|
| Le switch ne répond pas | Vérifiez l'adresse, et que Home Assistant peut joindre le switch en HTTP. |
| Le switch a refusé la connexion | Vérifiez le mot de passe. Fermez aussi la page web du switch dans votre navigateur : le switch n'accepte **qu'une session d'administration à la fois**. |
| Modèle non pris en charge | Seul le JGS524PE est pris en charge pour l'instant. |

> **Une seule session d'administration à la fois.** Chaque relevé ouvre la
> session d'administration du switch quelques secondes. Si vous êtes connecté à
> l'interface web à ce moment, l'une des deux sessions est déconnectée.
> Déconnectez-vous de l'interface web quand vous avez fini.

## Options

Ouvrez l'intégration et choisissez **Configurer**.

| Option | Par défaut | Description |
|---|---|---|
| Intervalle de relevé | 5 min | Minutes entre deux relevés (1 à 60). Un intervalle court vous déconnecte plus souvent de l'interface web. |
| Ports protégés | aucun | Ports qu'on ne peut jamais couper depuis Home Assistant. Choisissez au moins celui du serveur Home Assistant et celui de votre routeur : les couper isolerait Home Assistant du réseau. Ils n'ont pas d'interrupteur, et l'action `set_port_state` les refuse. |
| Ports avec débits | aucun | Ports dont les capteurs de débit (reçu, envoyé, total) sont activés. Ceux des autres ports existent mais sont désactivés ; vous pouvez en activer à la main. |
| Vitesses attendues | aucune | Dans la section repliable **Vitesses attendues** : les ports dont l'appareil doit se connecter à 1 Gbit/s, 100 Mbit/s ou 10 Mbit/s. Chaque port listé reçoit un capteur **Lien dégradé**, et la carte le colore en orange (plus lent que prévu) ou en rouge (sans lien). Un port ne peut être que dans une liste. |

L'intégration se recharge à l'enregistrement des options.

## Noms des ports

Chaque port est un appareil nommé **Port N**, ou du libellé du port saisi dans
le switch. Pour nommer un port, ouvrez son appareil et renommez-le (par exemple
« Salon »). Ce nom est aussi renvoyé par l'action
[`get_ports`](actions.md#lire-les-ports).

## Changement de mot de passe

Si le mot de passe du switch change, les relevés sont refusés. Après trois refus
de suite (à une heure d'intervalle), Home Assistant demande le nouveau mot de
passe. Vous pouvez aussi changer l'adresse ou le mot de passe à tout moment avec
**Reconfigurer** dans le menu de l'intégration.

## Supprimer

Supprimez l'intégration dans **Paramètres > Appareils et services**. Rien n'est
modifié sur le switch : les ports coupés le restent.

Suite : [entités](entities.md).
