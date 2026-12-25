# Agent notes for ovos-PHAL-plugin-pulseaudio

A PHAL plugin that controls the system volume through PulseAudio. ovos-PHAL loads it from the entry point group `opm.phal`.

## Map

| Path | Holds |
| :--- | :--- |
| `ovos_PHAL_plugin_pulseaudio/__init__.py` | `PulseAudioValidator` (load check), `PulseAudioVolumeControlPlugin` (bus handlers), `PulseAudio` (the `pacmd` calls) |
| `ovos_PHAL_plugin_pulseaudio/version.py` | the version block that the release workflows edit |
| `pyproject.toml` | package metadata and the entry point |
| `docs/` | user pages and `check_examples.py` |
| `scripts/` | version bump scripts |
| `.github/workflows/` | CI and release workflows |

The repository has no unit tests.

## Commands

| Command | Workflow that runs it |
| :--- | :--- |
| `ruff check .` | `lint.yml` |
| `uv build`, then a check that the plugin is found by its entry point | `opm-check.yml` |
| `python3 docs/check_examples.py` | none. Run it after a change of code or docs. |

`license_check.yml`, `pip_audit.yml`, `repo-health.yml` and `release-preview.yml` are the other checks of a pull request. They call shared workflows of `OpenVoiceOS/gh-automations`.

## Rules

- Do not change the version numbers by hand. `release_workflow.yml` and `publish_stable.yml` change them.
- The release workflow needs `__version__` to equal the version in the `START_VERSION_BLOCK` and `END_VERSION_BLOCK` lines. It fails when they differ.
- Open pull requests against `dev`. A merge to `dev` starts `release_workflow.yml`.
- Keep the entry point name `ovos-PHAL-plugin-pulseaudio`. `ovos-PHAL-plugin-alsa` looks for this name, and does not load when it finds it on a PulseAudio device.
- A change of a bus message, a default or a sink rule needs the same change in `docs/`. `docs/check_examples.py` compares them.
