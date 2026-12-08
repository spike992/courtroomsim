# Cases

One file per case: `case_<number>_<name>.py`, each defining `CASE = CasePack(...)`
(the fields are in `model.py`). Files are loaded automatically in name order,
so adding a case is just adding a file; the lobby's case list picks it up.

The server checks every case's map when it starts and refuses to start if one
is broken, naming the case and the problem.

## Adding a map

Add a `map={...}` field to the case (see `case_001_nordsteel.py`):

```python
map={
    "size": [480, 260],          # your own units; the game scales the map to fit
    "lines": [                   # decoration, not hoverable
        {"points": [[10, 10], [200, 10]], "style": "wall"},   # wall / fence / thin / dashed
        {"points": [...], "style": "fence", "closed": True},  # closed joins last point to first
        {"text": "(not to scale)", "at": [200, 244]},
    ],
    "elements": [                # hoverable, one tooltip each
        {"id": "warehouse_b", "name": "Warehouse B", "type": "building",
         "rect": [392, 25, 78, 120],           # x, y, width, height
         "label": "Whse B",                    # optional shorter text drawn on the map
         "note": "Shown under the name in the tooltip."},
        {"id": "yard", "name": "Yard", "type": "area",
         "shape": [[0, 0], [50, 0], [60, 40], [0, 40]]},   # any polygon
        {"id": "victim", "name": "Victim found here", "type": "marker", "at": [384, 128]},
    ],
    "travel": [                  # optional; shown both ways in the tooltip
        {"from": "main_gate", "to": "the_anvil", "mode": "walk", "time": "11 min"},
        {"from": "main_gate", "to": "the_anvil", "mode": "drive", "time": "3 min"},
    ],
},
```

- **Coordinates:** y goes down, as in a drawing program. Sketch the plan on
  grid paper and read the numbers off.
- **Element types:**
  - `building` (thick outline, shaded), `room` (thin outline), `furniture`, `window`;
  - `door`: cuts a gap in a wall. A short one gets a swing arc; one wider than
    20 units is drawn as a gate;
  - `road` (shaded band), `parking`, `area` (dashed outlines);
  - `marker`: a red X at a point.
- **Labels:** buildings, rooms, roads, parking and areas show their name (or
  `label`) when it fits, on two lines if needed. Everything else only shows
  its name on hover.
- **Visibility:** all three players see the map. Keep private information out
  of names and notes.
