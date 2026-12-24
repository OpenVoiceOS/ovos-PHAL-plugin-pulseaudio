# Bus messages
<!-- agent-hint
covers: each bus message that the plugin handles, its data, its defaults and its reply
source: ovos_PHAL_plugin_pulseaudio/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: sinks.md
-->

This page lists the messages that the plugin handles. Use it to control the volume from your own code.

## Messages

The meaning of `percent` depends on the message:

- In `set` and `set.gui`, it is the level, from 0 to 1.
- In `increase` and `decrease`, it is the change of the level. A value of `0.10` is 10 percent of the full volume.
- In a reply, it is the level. A value of `1` is 100 percent.

A reply can be above 1. This occurs when the sink is above 100 percent at the load of the plugin. The reply stays above 1 until the plugin sets a level.

`play_sound` asks for the volume sound and must be a boolean.

| Message | `percent` | `play_sound` | Reply |
| :--- | :--- | :--- | :--- |
| `mycroft.volume.get` | not used | not used | `mycroft.volume.get.response` |
| `mycroft.volume.get.sliding.panel` | not used | not used | `mycroft.volume.get.sliding.panel.response` |
| `mycroft.volume.set` | required | `true` | `mycroft.volume.get.response` |
| `mycroft.volume.set.gui` | required | `true` | none |
| `mycroft.volume.increase` | `0.10` | `true` | `mycroft.volume.get.response` |
| `mycroft.volume.decrease` | `-0.10` | `true` | `mycroft.volume.get.response` |
| `mycroft.volume.mute` | not used | not used | `mycroft.volume.get.response` |
| `mycroft.volume.unmute` | not used | not used | `mycroft.volume.get.response` |
| `mycroft.volume.mute.toggle` | not used | not used | `mycroft.volume.get.response` |

- The plugin writes levels from 0 to 100 percent.
- A negative `percent` in `increase` lowers the volume.
- `decrease` lowers the volume for a positive and for a negative `percent`.
- A `percent` of 0 in `increase` or `decrease` gives a step of 15 percent.
- `set.gui` is for a user interface that shows the value that it sends.

## Replies

A reply holds one field, `percent`. It does not tell you if the sink is muted.

- After `mute`, the reply holds 0.
- After `mute.toggle`, the reply holds 0 when the sink is muted, and the level when it is not.
- `get` gives the level also when the sink is muted.

The replies to `get` and `get.sliding.panel` carry the context of the request, with `source` and `destination` swapped. The other replies do not carry the context of the request.

## Sound

When `play_sound` is true, the plugin sends `mycroft.audio.play_sound` with this data:

```json
{"uri": "snd/blop-mark-diangelo.wav"}
```

---
[← Prev](sinks.md) · [Home](index.md)
