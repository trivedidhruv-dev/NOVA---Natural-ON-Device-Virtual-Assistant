"""Dummy data for the Laetus Living proof-of-concept demo.

Every person, email address and price here is invented. Room tiers mirror the
public Laetus Living concept site; the prices are illustrative placeholders
because the site itself shows only "£X,XXX".
"""

from datetime import date, timedelta

TODAY = date.today()

ROOM_TIERS = {
    "Private furnished room": {"price": 1150, "note": "Private room, shared bathroom"},
    "Classic Room": {"price": 1350, "note": "Larger private room"},
    "Premium Room": {"price": 1550, "note": "Larger private room with en suite"},
    "Principal Room": {"price": 1850, "note": "Largest room with en suite & study"},
}

AREAS = ["Central London", "East London", "South London", "South West London"]

# Call slots offered in drafted replies (would come from a real calendar).
CALL_SLOTS = [
    (TODAY + timedelta(days=2)).strftime("%A %d %B") + ", 12:30",
    (TODAY + timedelta(days=3)).strftime("%A %d %B") + ", 18:00",
]


def _d(days: int) -> str:
    return (TODAY + timedelta(days=days)).isoformat()


SAMPLE_ENQUIRIES = [
    {
        "id": "ENQ-1041",
        "received": "07:12",
        "name": "Amara Okafor",
        "email": "amara.okafor@example.com",
        "occupation": "Working professional",
        "employer": "NHS — junior doctor, St Thomas'",
        "room_pref": "Premium Room",
        "budget": 1600,
        "move_in": _d(24),
        "stay_months": 12,
        "area": "South London",
        "about": "Starting a rotation at St Thomas' next month. I work shifts so I value a quiet, well-run house, "
                 "but I love cooking for housemates on days off. Non-smoker, no pets.",
    },
    {
        "id": "ENQ-1042",
        "received": "07:48",
        "name": "Tom Hargreaves",
        "email": "tom.h@example.com",
        "occupation": "Working professional",
        "employer": "Product designer, fintech in Shoreditch",
        "room_pref": "Classic Room",
        "budget": 1200,
        "move_in": _d(40),
        "stay_months": 9,
        "area": "East London",
        "about": "Relocating from Manchester for a new role. Looking for somewhere sociable but respectful. "
                 "Happy to join house dinners.",
    },
    {
        "id": "ENQ-1043",
        "received": "08:05",
        "name": "Priya Nair",
        "email": "priya.nair@example.com",
        "occupation": "Working professional",
        "employer": "Associate, law firm in the City",
        "room_pref": "Principal Room",
        "budget": 2000,
        "move_in": _d(14),
        "stay_months": 18,
        "area": "Central London",
        "about": "Long hours during the week, so a study space matters. I'd like a considered, calm home and "
                 "people who look after shared spaces.",
    },
    {
        "id": "ENQ-1044",
        "received": "08:31",
        "name": "Jake Lennox",
        "email": "jake.lennox@example.com",
        "occupation": "Student",
        "employer": "",
        "room_pref": "Private furnished room",
        "budget": 850,
        "move_in": _d(5),
        "stay_months": 3,
        "area": "East London",
        "about": "Summer in London, want somewhere fun, lots of parties and people around.",
    },
    {
        "id": "ENQ-1045",
        "received": "09:02",
        "name": "Sofia Brandt",
        "email": "sofia.brandt@example.com",
        "occupation": "Working professional",
        "employer": "",
        "room_pref": "Premium Room",
        "budget": 1550,
        "move_in": _d(110),
        "stay_months": 12,
        "area": "South West London",
        "about": "Moving from Berlin in spring. Remote worker, quiet, enjoy running and markets.",
    },
    {
        "id": "ENQ-1046",
        "received": "09:20",
        "name": "Daniel Mensah",
        "email": "d.mensah@example.com",
        "occupation": "Working professional",
        "employer": "Civil engineer, Network Rail",
        "room_pref": "Classic Room",
        "budget": 1400,
        "move_in": _d(30),
        "stay_months": 12,
        "area": "South London",
        "about": "Tidy, early riser, play five-a-side at weekends. Looking for a well-managed place with "
                 "considerate housemates.",
    },
]

BLANK_ENQUIRY = {
    "name": "",
    "email": "",
    "occupation": "Working professional",
    "employer": "",
    "room_pref": "Classic Room",
    "budget": 1350,
    "move_in": _d(30),
    "stay_months": 12,
    "area": "South London",
    "about": "",
}

HOUSE_RULES_MD = """# CLAUDE.md — Laetus Living operating rules

## Voice
- Warm, precise, British English. No exclamation marks. Sign off as "The Laetus Living team".

## Enquiries
- Never send. Every outbound message is saved as a Gmail draft for a human to approve.
- Never invent personal details. If a field is missing, ask for it.
- Offer two call slots from the shared calendar. Never promise a specific room.
- Minimum stay 6 months. Target residents are working professionals.
- Budget below the requested tier: suggest the nearest tier that fits, do not decline.

## Memory
- One file per applicant in `leads/`. Append every interaction to its log.
- When Lee corrects a draft, update this file — fix the rule, not the output.
"""

# Messy, real-world style enquiries for the "paste an email" demo.
SAMPLE_EMAILS = {
    "Nurse relocating": """hi there,

saw your place on instagram and it looks lovely!! I'm a theatre nurse at King's College Hospital, \
moving down from Leeds at the start of next month. ideally want a room with my own bathroom, \
somewhere south, budget is around £1,600 a month all in. looking to stay at least a year.

I'm pretty quiet, work long shifts, love cooking on my days off and keeping the kitchen tidy :)

thanks,
Hannah Clarke
hannah.clarke@example.com""",
    "Vague enquiry": """Hello, is there still availability? Need something asap for 3 months, \
max £900. I'm a student. Cheers, Marco""",
}
