"""The seven days of the campaign as plain data (project statement 7.4).
wave: index of the closed wave (the case's wave number is index mod number of waves), "ALL" = union of all waves,
None = no closures. target: which target column (target_0, 1 or 2)."""

DAYS = [
    {"day": 1, "event": "Normal", "wave": None, "target": 0, "minutes_x1_5": False,
     "penalty_double_from": None, "value_mult": {}, "extra_alarms": [], "loading": True},
    {"day": 2, "event": "Storm", "wave": 0, "target": 1, "minutes_x1_5": True,
     "penalty_double_from": None, "value_mult": {3: 2}, "extra_alarms": [9], "loading": True},
    {"day": 3, "event": "Food shortage", "wave": 1, "target": 2, "minutes_x1_5": False,
     "penalty_double_from": None, "value_mult": {0: 2}, "extra_alarms": [], "loading": True},
    {"day": 4, "event": "Dangerous area", "wave": 2, "target": 0, "minutes_x1_5": False,
     "penalty_double_from": 2, "value_mult": {}, "extra_alarms": [], "loading": True},
    {"day": 5, "event": "Medical emergency", "wave": 3, "target": 1, "minutes_x1_5": False,
     "penalty_double_from": None, "value_mult": {2: 3}, "extra_alarms": [10], "loading": True},
    {"day": 6, "event": "Flood", "wave": "ALL", "target": 2, "minutes_x1_5": False,
     "penalty_double_from": None, "value_mult": {}, "extra_alarms": [], "loading": True},
    {"day": 7, "event": "Evacuation", "wave": "ALL", "target": 0, "minutes_x1_5": False,
     "penalty_double_from": None, "value_mult": {}, "extra_alarms": [], "loading": False},
]
