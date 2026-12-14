# Installation

🇬🇧 [English version](../en/installation.md) · [Sommaire](README.md)

## Prérequis

- Home Assistant 2026.10 ou plus récent.
- Un switch Netgear **JGS524PE** (firmware 2.6.0.43 testé) joignable en HTTP
  depuis Home Assistant, et le mot de passe de son interface web.

## Avec HACS (recommandé)

1. Dans HACS, ouvrez le menu ⋮ > **Dépôts personnalisés**.
2. Ajoutez `https://github.com/lunarok/ha-jgs524pe` avec le type **Intégration**.
3. Cherchez **Netgear JGS524PE** dans HACS et téléchargez-la.
4. Redémarrez Home Assistant.

## À la main

1. Téléchargez `jgs524pe.zip` depuis la
   [dernière version](https://github.com/lunarok/ha-jgs524pe/releases/latest).
2. Décompressez-le dans `config/custom_components/jgs524pe/` (le dossier doit
   contenir `manifest.json`).
3. Redémarrez Home Assistant.

## Étape suivante

[Ajouter le switch](configuration.md).
