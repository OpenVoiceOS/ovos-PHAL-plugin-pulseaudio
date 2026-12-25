# ovos-PHAL-plugin-pulseaudio
<!-- agent-hint
covers: what the plugin does, install, configuration and one example
source: ovos_PHAL_plugin_pulseaudio/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) PHAL plugin controls the system volume through PulseAudio. PHAL is the Platform/Hardware Abstraction Layer. The plugin reads, sets and mutes the volume when it gets a volume message on the bus.

## Install

```bash
uv pip install ovos-PHAL-plugin-pulseaudio
```

Run this command in the environment that runs [ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL). Then restart ovos-PHAL. The log shows `PHAL plugin loaded: ovos-PHAL-plugin-pulseaudio` when the load is successful.

The device needs:

- a `pulseaudio` executable or a `pulseaudio` process. Without one, the plugin does not load.
- the `pacmd` command. The plugin runs it to read and change the volume.
- a PulseAudio daemon that answers `pacmd`.

At the first start, the plugin sets the volume to 50 percent.

## Configuration

The plugin loads without configuration. It has one key, `enabled`, in this `mycroft.conf` block:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-pulseaudio": {
      "enabled": true
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `enabled` | not set | `false` stops the load of the plugin. |

[ovos-PHAL-plugin-alsa](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa) does not load when the device has PulseAudio and this package is installed. It does not read the `enabled` key of this plugin. To use the ALSA plugin on such a device, uninstall this package.

## Example

This script sets the volume to 50 percent without a sound. It prints the level that the plugin reports, from 0 to 1. It needs a message bus and a running ovos-PHAL.

```python
from ovos_bus_client import Message, MessageBusClient

bus = MessageBusClient()
bus.run_in_thread()
bus.connected_event.wait()

request = Message("mycroft.volume.set", {"percent": 0.5, "play_sound": False})
reply = bus.wait_for_response(request, reply_type="mycroft.volume.get.response")
print(reply.data["percent"] if reply else "no reply")
```

To change the volume with your voice, install [ovos-skill-volume](https://github.com/OpenVoiceOS/ovos-skill-volume). The skill sends volume messages that this plugin handles.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Load and sinks](docs/sinks.md) | when the plugin loads, which sinks a message changes, and the limits |
| [Bus messages](docs/bus-messages.md) | each message, its data, its defaults and its reply |
| [PHAL in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/phal/) | how PHAL loads and configures its plugins |

## License

[Apache-2.0](LICENSE)
