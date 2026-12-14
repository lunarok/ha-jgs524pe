# Actions

🇬🇧 [English version](../en/actions.md) · [Sommaire](README.md)

Les deux actions prennent l'appareil du switch (ou d'un de ses ports) comme
`device_id`.

## Activer ou couper des ports

`jgs524pe.set_port_state` active (`Auto`) ou coupe des ports en **un seul
envoi**, puis relit la page pour vérifier le résultat.

| Champ | Description |
|---|---|
| `device_id` | Le switch. |
| `ports` | Numéros des ports, par exemple `[5, 8]`. |
| `enabled` | `true` pour activer, `false` pour couper. |

Les ports protégés ne peuvent pas être coupés : l'action échoue avec un message
explicite et n'envoie rien.

```yaml
action: jgs524pe.set_port_state
data:
  device_id: 0123456789abcdef0123456789abcdef
  ports: [16, 17, 18]
  enabled: false
```

## Lire les ports

`jgs524pe.get_ports` renvoie les ports du dernier relevé (sans nouvelle
connexion). Elle ne fait que renvoyer une réponse : utilisez-la dans un script
avec `response_variable`.

```yaml
action: jgs524pe.get_ports
data:
  device_id: 0123456789abcdef0123456789abcdef
response_variable: switch
```

Réponse :

```yaml
ports:
  - port: 1
    name: Salon
    link: true
    speed: 1000
    setting: Auto
    enabled: true
    protected: false
    expected_speed: 1000
    degraded: false
    crc: 0
    rx_mbps: 1.25
    tx_mbps: 0.4
```

`expected_speed` est la vitesse attendue réglée dans les options (`null` sans
vitesse attendue) et `degraded` l'état du capteur **Lien dégradé** (`null` sans
vitesse attendue).

Exemple : un capteur modèle qui compte les ports plus lents que 1 Gbit/s,
rafraîchi toutes les 5 minutes.

```yaml
template:
  - trigger:
      - trigger: time_pattern
        minutes: /5
    action:
      - action: jgs524pe.get_ports
        data:
          device_id: 0123456789abcdef0123456789abcdef
        response_variable: switch
    sensor:
      - name: Ports lents
        state: >
          {{ switch.ports | selectattr('link') | selectattr('speed', 'lt', 1000) | list | count }}
        attributes:
          ports: "{{ switch.ports }}"
```

Suite : [dépannage](troubleshooting.md).
