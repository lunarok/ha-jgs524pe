# Dépannage et FAQ

🇬🇧 [English version](../en/troubleshooting.md) · [Sommaire](README.md)

## Je suis déconnecté de l'interface web du switch

Le switch n'accepte qu'une session d'administration à la fois, et chaque relevé
de Home Assistant l'utilise quelques secondes. Augmentez l'intervalle de relevé
pendant que vous travaillez dans l'interface web, ou déconnectez-vous-en quand
vous avez fini.

## Les entités sont indisponibles et une réparation indique une pause de connexion

Le switch a refusé la connexion, en général parce que l'interface web était
ouverte dans un navigateur, ou parce que le mot de passe a changé. Home
Assistant attend une heure avant de réessayer, pour que le switch ne bloque pas
le compte. Fermez la page web et patientez ; si le mot de passe a changé,
utilisez **Reconfigurer** dans le menu de l'intégration. **Relire maintenant**
ne raccourcit pas la pause.

## Un interrupteur de port revient tout seul

Le switch relit la page après chaque commande. Si le switch n'a pas appliqué le
changement, l'action échoue avec un message et l'entité montre l'état réel.
Vérifiez que personne n'a modifié le port dans l'interface web au même moment.

## Les capteurs de débit sont inconnus

Les débits sont calculés entre deux relevés : ils sont inconnus au premier
relevé et après une remise à zéro des compteurs (redémarrage du switch ou
« Clear counters »).

## Couper un port coupe-t-il le PoE ?

Non. Le réglage `Disable` arrête la liaison de données, pas l'alimentation PoE.
Le firmware n'a pas de page PoE : l'intégration ne peut ni lire ni commander le
PoE.

## HTTPS est-il pris en charge ?

Non : le firmware 2.6.0.43 ne propose que HTTP. Gardez le switch sur un réseau
de confiance.

## Diagnostics et journal

- **Télécharger les diagnostics** depuis la page de l'appareil : le mot de
  passe, l'adresse MAC, le numéro de série, les adresses et les noms de ports
  sont masqués.
- Pour un journal détaillé, ajoutez dans `configuration.yaml` :

  ```yaml
  logger:
    logs:
      custom_components.jgs524pe: debug
  ```

  Le mot de passe n'est jamais écrit dans le journal.

## Remplacer des capteurs et interrupteurs command_line

Si vous lisiez le switch avec des scripts `command_line` :

1. Retirez (ou commentez) d'abord les scripts : deux clients se disputeraient
   l'unique session d'administration.
2. Ajoutez l'intégration, réglez les ports protégés et les ports avec débits.
3. Renommez les appareils des ports comme dans votre ancien tableau.
4. Remplacez les modèles qui lisaient une liste de ports en attribut par
   l'action [`get_ports`](actions.md#lire-les-ports) ou par les entités des
   ports.
