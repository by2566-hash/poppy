import json
from pathlib import Path

import pandas as pd


OUT = Path(__file__).resolve().parent
options = json.loads((OUT / "options.json").read_text())
assert set(options) == {"options"}
assert [item["id"] for item in options["options"]] == [1, 2]
assert abs(sum(item["probability"] for item in options["options"]) - 1) < 1e-9

for item in options["options"]:
    option_id = item["id"]
    plan = json.loads((OUT / f"plan_{option_id}.json").read_text())
    values = pd.read_csv(OUT / f"values_{option_id}.csv")
    assert "final_plan" in plan and len(values) == 26
    assert set(values.vehicle_class) == {"Taxi", "Private-car proxy"}
    assert values.groupby("vehicle_class").size().eq(13).all()
    assert (OUT / f"option_{option_id}.png").is_file()
    assert item["metric"] == plan["final_plan"]["metric"]
    assert item["denominator"] == plan["final_plan"]["denominator"]
    assert item["grouping"] == plan["final_plan"]["grouping"]
    assert len(item["interpretation"].split(". ")) >= 4

print("Validated plans, options JSON, 13 annual rows per class, and both chart files.")
