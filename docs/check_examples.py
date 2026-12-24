"""Compare the README and docs/ with the source. Exit 1 on a difference.

    python3 docs/check_examples.py

It reads the source as text. It imports only the standard library and runs no example.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "ovos_PHAL_plugin_pulseaudio/__init__.py").read_text()
README = (ROOT / "README.md").read_text()
BUS = (ROOT / "docs/bus-messages.md").read_text()
SINKS = (ROOT / "docs/sinks.md").read_text()
errors = []
count = 0


def check(what, expected, found):
    global count
    count += 1
    if expected != found:
        errors.append(f"{what}\n  source:  {expected}\n  page:    {found}")


def table(page, header):
    """The cells of each row of the table that starts with this header."""
    body = page.split(f"\n{header}\n")[1].split("\n\n")[0]
    return [[cell.strip(" `") for cell in row.strip("|").split("|")] for row in body.splitlines()[1:]]


tree = ast.parse(SOURCE)
classes = {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}
plugin = classes["PulseAudioVolumeControlPlugin"]
methods = {node.name: node for node in plugin.body if isinstance(node, ast.FunctionDef)}


def code(name):
    return ast.unparse(methods[name])


# topic -> handler name, from the self.bus.on calls
handlers = {call.args[0].value: call.args[1].attr
            for call in ast.walk(methods["__init__"])
            if isinstance(call, ast.Call) and ast.unparse(call.func) == "self.bus.on"}


def data_default(handler, key):
    body = code(handler)
    if f"message.data['{key}']" in body:
        return "required"
    found = re.search(rf"message\.data\.get\('{key}', ([^)]+)\)", body)
    if not found:
        return "not used"
    value = ast.literal_eval(found[1])
    return str(value).lower() if isinstance(value, bool) else f"{value:.2f}"


def reply(topic, handler):
    body = code(handler)
    if "set_by_gui=True" in body:
        return "none"
    if "message.response(" in body:
        return f"{topic}.response"
    called = [body] + [code(name) for name in re.findall(r"self\.(\w+)\(", body) if name in methods]
    return "mycroft.volume.get.response" if any("'mycroft.volume.get'" in c for c in called) else "?"


rows = table(BUS, "| Message | `percent` | `play_sound` | Reply |")
check("bus-messages.md: messages", sorted(handlers), sorted(row[0] for row in rows))
for topic, percent, sound, answer in rows:
    handler = handlers[topic]
    check(f"{topic}: percent", data_default(handler, "percent"), percent)
    check(f"{topic}: play_sound", data_default(handler, "play_sound"), sound)
    check(f"{topic}: reply", reply(topic, handler), answer)


backend = {node.name: ast.unparse(node) for node in classes["PulseAudio"].body if isinstance(node, ast.FunctionDef)}


def sinks(handler):
    body = code(handler)
    body += "".join(code(name) for name in re.findall(r"self\.(\w+)\(", body) if name in methods)
    called = re.findall(r"self\.pulseaudio\.(\w+)\(", body)
    every = any("_all" in name or "self.set_all_" in backend[name] for name in called)
    return "all sinks" if every else "the first sink"


rows = table(SINKS, "| Message | Sinks that change |")
changing = sorted(t for t, h in handlers.items() if h != "handle_volume_request")
check("sinks.md: messages", changing, sorted(row[0] for row in rows))
for topic, where in rows:
    check(f"{topic}: sinks", sinks(handlers[topic]), where)

first = re.search(r"self\.set_volume\((\d+)\)", code("__init__"))[1]
for name, page in (("README.md", README), ("sinks.md", SINKS)):
    check(f"{name}: first start level", [first], sorted(set(re.findall(r"volume to (\d+) percent", page.split("## Example")[0]))))
step = re.search(r"volume_change = (\d+)", code("increase_volume"))[1]
check("bus-messages.md: step for 0", step, re.search(r"gives a step of (\d+) percent", BUS)[1])
sound = re.search(r"'uri': '([^']+)'", code("set_volume"))[1]
check("bus-messages.md: sound", sound, re.search(r'"uri": "([^"]+)"', BUS)[1])
settings = re.search(r"subfolder='([^']+)'", code("__init__"))[1]

project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
(entry,) = project["entry-points"]["opm.phal"]
config = json.loads(re.search(r"```json\n(.*?)```", README, re.S)[1])
check("README.md: PHAL config key", [entry], list(config["PHAL"]))
check("README.md: config keys read by the plugin", 0, SOURCE.count("self.config"))
check("README.md: install line", True, f"uv pip install {project['name']}\n" in README)
check("sinks.md: settings file", True, f"~/.config/{settings}/{entry}.json" in SINKS)

if errors:
    print("\n".join(errors))
print(f"compared {count} values of the pages with the source, {len(errors)} differences")
print("not run: the README Python example (it needs a message bus, ovos-PHAL and PulseAudio)")
sys.exit(1 if errors else 0)
