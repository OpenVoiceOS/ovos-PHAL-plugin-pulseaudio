# Load and sinks
<!-- agent-hint
covers: the load check, the first start, the sinks that each message changes, and the limits
source: ovos_PHAL_plugin_pulseaudio/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md
-->

This page tells you when the plugin loads and which PulseAudio sinks it changes. Read it when the volume does not change as you expect.

## Load

```mermaid
flowchart TD
    A{enabled is false?} -->|yes| N[no load]
    A -->|no| B{pulseaudio executable or process?}
    B -->|no| N
    B -->|yes| C[run pacmd dump]
    C --> D{first start?}
    D -->|yes| E[set the volume to 50 percent]
    D -->|no| F[ready]
    E --> F
```

The check looks for a `pulseaudio` executable on the `PATH`. It also looks for a process line that contains `pulseaudio`. It does not check which audio server plays the sound.

The load fails in these conditions:

- The `pacmd` command is not on the device.
- At the first start, `pacmd dump` lists no sink volume.

At a later start, the plugin loads even when `pacmd dump` lists no sink. Then the volume messages fail.

## First start

At the first start, the plugin sets the volume to 50 percent and asks for the volume sound. It writes `first_boot: false` to this file:

```text
~/.config/OpenVoiceOS/ovos-PHAL-plugin-pulseaudio.json
```

`XDG_CONFIG_HOME` replaces `~/.config` when you set it. Delete the file to get the first start again.

## Sinks

The plugin does not ask PulseAudio for the default sink. It uses the first sink that `pacmd dump` lists.

| Message | Sinks that change |
| :--- | :--- |
| `mycroft.volume.set` | the first sink |
| `mycroft.volume.set.gui` | the first sink |
| `mycroft.volume.increase` | all sinks |
| `mycroft.volume.decrease` | all sinks |
| `mycroft.volume.mute` | the first sink |
| `mycroft.volume.unmute` | the first sink |
| `mycroft.volume.mute.toggle` | the first sink |

`increase` and `decrease` start from the level of the first sink. They write the result to every sink that `pacmd list-sinks` lists.

## Limits

- The plugin reads the volume and the mute state from PulseAudio one time, at the load. It does not see a later change that another program makes. A step then starts from the level that the plugin knows.
- A volume change does not unmute a muted sink.
- `mycroft.volume.set` and `mycroft.volume.set.gui` cut the level to a whole percent. For `0.29`, the plugin sets 28 percent.
- The plugin then cuts each level to a whole PulseAudio step. This also applies to `increase` and `decrease`. A reply can be lower than the level that you asked for.
- [ovos-skill-volume](https://github.com/OpenVoiceOS/ovos-skill-volume) cuts the reply to a whole percent. It can read one percent less than the value that you set.

---
[Home](index.md) · [Next →](bus-messages.md)
