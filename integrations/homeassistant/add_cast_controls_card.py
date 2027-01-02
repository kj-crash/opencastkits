"""Place the OpenCastKits Cast buttons beside the existing OpenCastKits cards."""
import argparse
import asyncio
import os

import aiohttp


async def main(dashboard, view_index):
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect("ws://supervisor/core/websocket") as ws:
            await ws.receive_json()
            await ws.send_json({"type": "auth",
                                "access_token": os.environ["SUPERVISOR_TOKEN"]})
            await ws.receive_json()

            async def call(message_id, payload):
                await ws.send_json({"id": message_id, **payload})
                while True:
                    response = await ws.receive_json()
                    if response.get("id") == message_id:
                        if not response.get("success"):
                            raise RuntimeError(response)
                        return response.get("result")

            config = await call(1, {"type": "lovelace/config",
                                    "url_path": dashboard})
            cards = config["views"][view_index].setdefault("cards", [])
            title = "OpenCastKits — Cast Displays"
            card = {
                "type": "entities", "title": title, "show_header_toggle": False,
                "entities": [
                    {"entity": "input_button.ock_cast_main_display",
                     "name": "Main Display", "icon": "mdi:cast-connected"},
                    {"entity": "input_button.ock_cast_secondary_display",
                     "name": "Secondary Display", "icon": "mdi:monitor-dashboard"},
                    {"entity": "input_button.ock_cast_additional_display",
                     "name": "Additional Display", "icon": "mdi:monitor-multiple"},
                ],
            }
            existing = next((item for item in cards if item.get("title") == title), None)
            if existing:
                existing.clear(); existing.update(card)
            else:
                anchor = next((i for i, item in enumerate(cards)
                               if item.get("title") == "OpenCastKits — Configuration"),
                              len(cards) - 1)
                cards.insert(anchor + 1, card)
            await call(2, {"type": "lovelace/config/save", "url_path": dashboard,
                           "config": config})
            print("OpenCastKits Cast Displays card saved")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dashboard", required=True)
    parser.add_argument("--view-index", type=int, required=True)
    args = parser.parse_args()
    asyncio.run(main(args.dashboard, args.view_index))
