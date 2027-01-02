"""Reconcile observed room and laundry sensors into the OpenCastKits house briefing.

The attention bridge discovers its HA allowlist from OpenCastKits, so these context
bindings make the existing sensors available without forwarding HA credentials.
"""

import argparse
import json
from urllib.request import Request, urlopen

def reconciled(config, bindings, numeric_bindings):
    result = dict(config)
    contexts = dict(result["context_bindings"])
    for name, entity in bindings.items():
        contexts[name] = {"entity_id": entity, "values": {"on": True, "off": False}}
    for name, entity in numeric_bindings.items():
        contexts[name] = {"entity_id": entity}
    result["context_bindings"] = contexts
    return result


def read_json(url):
    with urlopen(url, timeout=10) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8084")
    parser.add_argument("--bindings", type=argparse.FileType(), required=True,
                        help="JSON file containing boolean and numeric binding maps")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    settings = json.load(args.bindings)
    bindings, numeric_bindings = settings["boolean"], settings["numeric"]
    base = args.url.rstrip("/")
    current = read_json(base + "/api/attention")["config"]
    desired = reconciled(current, bindings, numeric_bindings)
    changed = current != desired
    if args.apply and changed:
        request = Request(base + "/api/attention/config", data=json.dumps(desired).encode(),
                          headers={"Content-Type": "application/json"}, method="PUT")
        with urlopen(request, timeout=10) as response:
            if not json.load(response).get("ok"):
                raise RuntimeError("OpenCastKits rejected attention configuration")
        manifest = read_json(base + "/api/attention/bindings")
        if not set([*bindings.values(), *numeric_bindings.values()]).issubset(manifest["entities"]):
            raise RuntimeError("Room and laundry sensors missing from HA bridge allowlist")
    print(json.dumps({"changed": changed, "applied": args.apply and changed,
                      "entities": list(bindings.values())}))


if __name__ == "__main__":
    main()
