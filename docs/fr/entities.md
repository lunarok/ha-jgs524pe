# Entités

🇬🇧 [English version](../en/entities.md) · [Sommaire](README.md)

L'intégration crée un appareil pour le switch et un appareil par port (rattaché
au switch). Les noms d'entités ci-dessous sont précédés du nom de l'appareil.

## Par port

| Entité | Type | Activée par défaut | Remarques |
|---|---|---|---|
| Lien | Capteur binaire (connectivité) | oui | Attributs `speed` (Mbit/s) et `setting` (`Auto`, `Disable`…). |
| Lien dégradé | Capteur binaire (problème) | ports avec une vitesse attendue seulement | Activé quand le port n'a pas de lien ou se connecte moins vite que sa vitesse attendue (voir les options). Désactivé pour un port coupé. Attributs `expected_speed` et `speed`. |
| Vitesse | Capteur, Mbit/s | oui | Vitesse négociée : 10, 100 ou 1000 ; 0 sans lien. |
| Port activé | Interrupteur (configuration) | oui | Éteint = port coupé (`Disable`), allumé = `Auto`. Absent pour les ports protégés. Couper un port ne coupe pas son alimentation PoE. |
| Erreurs CRC | Capteur (diagnostic), total croissant | oui | Compteur du switch ; il repart de 0 au redémarrage du switch. |
| Débit reçu, Débit envoyé, Débit total | Capteur, Mbit/s | ports avec débits seulement | Calculés entre deux relevés. Les derniers compteurs sont gardés sur disque : les débits sont connus dès un rechargement ou un redémarrage de Home Assistant (si le dernier relevé date de moins d'une heure). Inconnus au tout premier relevé et après une remise à zéro des compteurs. |
| Données reçues, Données envoyées | Capteur, taille de données, total croissant | non | Compteurs d'octets du switch, pour des statistiques longues. |

## Switch

| Entité | Type | Remarques |
|---|---|---|
| Ports connectés | Capteur | Nombre de ports avec un lien. |
| Erreurs CRC | Capteur, total croissant | Somme de tous les ports ; attribut `ports_with_errors`. |
| Connexion | Capteur binaire (diagnostic) | Allumé quand le dernier relevé a réussi. |
| Dernière erreur | Capteur (diagnostic) | `none`, `cannot_connect`, `invalid_auth`, `invalid_response`, `paused`, `unknown`. |
| Prochaine tentative de connexion | Horodatage (diagnostic) | Renseigné pendant la pause d'une heure après un refus de connexion. |
| Relire maintenant | Bouton | Relit le switch tout de suite. |

## Disponibilité

- Un relevé raté garde les dernières valeurs 15 minutes, puis les entités
  deviennent indisponibles jusqu'au prochain relevé réussi.
- Après un refus de connexion, l'intégration attend **une heure** avant de se
  reconnecter, pour que le switch ne bloque pas le compte. Une réparation dans
  **Paramètres > Système > Réparations** explique la pause et sa fin.

Suite : [actions](actions.md).
