from pathlib import Path
import json
from dataclasses import dataclass
from typing import Optional

@dataclass
class RoomFromJSON:
    id: int
    label: str
    left: str
    top: str
    width: str
    height: str
    color: Optional[str] = ""

    @property
    def area(self):
        return float(self.width) * float(self.height)

def load_data_from_json(path_to_inputs, file_name):
    with open(path_to_inputs / file_name) as f:
        res = json.load(f)
    return res





# def create_room_map(path_to_input: Path) -> dict[int, str]:
#     plan_data = get_plans_from_file(path_to_input)
#     room_map: dict[int, str] = {}
#     for item in plan_data:
#         room_map[item.id] = item.label
#     return room_map