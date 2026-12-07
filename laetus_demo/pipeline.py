"""Rule-based enquiry pipeline for the Laetus Living demo.

Runs fully offline so the demo works without an API key. Each step mirrors what
the production agent would do; `polish_with_llm` optionally hands the draft to
NOVA's configured LLM.
"""

from __future__ import annotations

import json
import re
import time
from datetime import date, datetime, timedelta
from pathlib import Path

from .data import CALL_SLOTS, ROOM_TIERS

VAULT = Path(__file__).parent / "vault" / "leads"

CONSIDERATE_SIGNALS = ["quiet", "considerate", "respect", "tidy", "calm", "well-run", "well-managed",
                       "look after", "non-smoker", "cooking", "dinners"]
RISK_SIGNALS = ["party", "parties", "pets", "dog", "smoker", "sublet"]


def _tier_for_budget(budget: int) -> str | None:
    fitting = [(t, v["price"]) for t, v in ROOM_TIERS.items() if v["price"] <= budget]
    return max(fitting, key=lambda x: x[1])[0] if fitting else None


def assess(enq: dict) -> dict:
    """Score an enquiry 0-100 and return reasons, flags and an outcome."""
    reasons, flags = [], []
    score = 0
    price = ROOM_TIERS[enq["room_pref"]]["price"]
    budget = int(enq["budget"] or 0)

    # Budget (30)
    if budget >= price:
        score += 30
        reasons.append(f"Budget £{budget:,} covers {enq['room_pref']} (£{price:,})")
    else:
        alt = _tier_for_budget(budget)
        if alt:
            score += 18
            flags.append(f"Budget £{budget:,} is below {enq['room_pref']} (£{price:,}); {alt} fits")
        else:
            flags.append(f"Budget £{budget:,} is below every room tier")

    # Profile (20)
    if enq["occupation"] == "Working professional":
        score += 14
        if enq["employer"].strip():
            score += 6
            reasons.append(f"Working professional — {enq['employer']}")
        else:
            flags.append("Employer not given; needed for referencing")
    else:
        flags.append(f"Occupation '{enq['occupation']}' is outside the target resident profile")

    # Timing (15)
    days = (date.fromisoformat(enq["move_in"]) - date.today()).days
    if 7 <= days <= 84:
        score += 15
        reasons.append(f"Move-in in {days} days — inside the 12-week window")
    elif days < 7:
        score += 5
        flags.append(f"Move-in in {days} days — too soon for referencing")
    else:
        score += 7
        flags.append(f"Move-in in {days} days — add to waitlist, follow up later")

    # Stay length (15)
    months = int(enq["stay_months"] or 0)
    if months >= 12:
        score += 15
        reasons.append(f"{months}-month stay")
    elif months >= 6:
        score += 10
        reasons.append(f"{months}-month stay (meets 6-month minimum)")
    else:
        flags.append(f"{months}-month stay is below the 6-month minimum")

    # Community fit (10)
    about = enq["about"].lower()
    hits = [s for s in CONSIDERATE_SIGNALS if s in about]
    risks = [s for s in RISK_SIGNALS
             if re.search(rf"(?<!no )(?<!non-)(?<!non )\b{re.escape(s)}\b", about)]
    if hits:
        score += 10
        reasons.append("Shows community fit: " + ", ".join(hits[:3]))
    if risks:
        score -= 10
        flags.append("Check house-standards fit: mentions " + ", ".join(risks))

    # Completeness (10)
    missing = [k for k in ("name", "email", "about") if not str(enq.get(k, "")).strip()]
    if not missing:
        score += 10
    else:
        flags.append("Missing: " + ", ".join(missing))

    score = max(0, min(100, score))
    hard_fail = any("below every" in f or "outside the target" in f or "minimum" in f for f in flags)
    if hard_fail or score < 45:
        outcome = "Not a fit"
    elif score >= 75 and not flags:
        outcome = "Qualified"
    else:
        outcome = "Needs info"
    return {"score": score, "reasons": reasons, "flags": flags, "outcome": outcome,
            "suggested_tier": _tier_for_budget(budget)}


def draft_reply(enq: dict, a: dict) -> str:
    first = enq["name"].split()[0] if enq["name"].strip() else "there"
    tier = enq["room_pref"]
    if a["outcome"] == "Qualified":
        body = (
            f"Thank you for your enquiry about a {tier} with Laetus Living.\n\n"
            f"From what you've shared, you sound like a great fit for the kind of home we're building in "
            f"{enq['area']}. The next step is a short call so we can learn a little more about you and talk "
            f"through rooms and timings.\n\n"
            f"Would either of these suit you?\n"
            f"  • {CALL_SLOTS[0]}\n  • {CALL_SLOTS[1]}\n\n"
            f"If neither works, reply with a time that does and we'll arrange it."
        )
    elif a["outcome"] == "Needs info":
        asks = []
        for f in a["flags"]:
            if f.startswith("Budget") and a["suggested_tier"]:
                asks.append(f"Our {a['suggested_tier']} sits within the budget you mentioned — would you like "
                            f"us to consider you for that as well?")
            elif f.startswith("Employer"):
                asks.append("Could you tell us your employer and role? We need this for referencing.")
            elif "waitlist" in f:
                asks.append("Your move-in date is a little further out than our current window. We'd be glad "
                            "to add you to our priority list and contact you closer to the time.")
            elif "stay" in f:
                asks.append("Our minimum stay is six months — would that work for you?")
            elif "house-standards" in f:
                asks.append("Our homes run on clear standards for considerate shared living. Could you tell us "
                            "a little more about how you like to live day to day?")
        body = (
            f"Thank you for your interest in Laetus Living.\n\n"
            f"Before we arrange a call, we'd like to check a couple of things:\n\n"
            + "\n".join(f"  • {q}" for q in asks or ["Could you share a little more about yourself?"])
            + "\n\nOnce we hear back, we'll be in touch with times for a short call."
        )
    else:
        body = (
            "Thank you for your interest in Laetus Living.\n\n"
            "Our homes are designed for working professionals looking for a longer stay of six months or more, "
            "so we don't think we're the right fit for what you need at the moment. We'd recommend looking at "
            "short-let options for your dates.\n\n"
            "We wish you the very best with your search."
        )
    return f"Hi {first},\n\n{body}\n\nWarm regards,\nThe Laetus Living team"


def run_pipeline(enq: dict, on_step=None, delay: float = 0.35) -> dict:
    """Run every step, calling on_step(label, detail) as each completes."""
    t0 = time.perf_counter()

    def step(label, detail):
        if on_step:
            on_step(label, detail)
        if delay:
            time.sleep(delay)

    step("Read enquiry", f"{enq.get('id', 'new')} from {enq['email'] or 'unknown sender'}")
    step("Extract fields", f"{enq['room_pref']} · £{int(enq['budget']):,}/mo · {enq['area']} · "
                           f"move-in {enq['move_in']} · {enq['stay_months']} months")
    a = assess(enq)
    step("Score against resident profile", f"{a['score']}/100 — {a['outcome']}")
    step("Check memory", "No previous record for this email — new lead file created")
    draft = draft_reply(enq, a)
    step("Draft reply", "Saved to approval queue · not sent")
    elapsed = time.perf_counter() - t0
    return {**a, "draft": draft, "elapsed": elapsed}


def polish_with_llm(draft: str, mode: str) -> str:
    """Optional: ask NOVA's configured LLM to tighten the draft. Falls back to the original."""
    try:
        from llm_service import LLMService
        llm = LLMService.get_llm(mode)
        prompt = (
            "Rewrite this email for a premium London co-living brand. Keep every fact, date, slot and the "
            "sign-off. Warm, precise British English, no exclamation marks, no new claims. Return only the "
            f"email.\n\n{draft}"
        )
        return llm.invoke(prompt).content.strip() or draft
    except Exception:
        return draft


def lead_slug(enq: dict) -> str:
    return re.sub(r"[^a-z0-9]+", "-", enq["name"].lower()).strip("-") or enq.get("id", "lead").lower()


def write_lead_file(enq: dict, result: dict, status: str) -> Path:
    """Persist the lead as a markdown note, appending to its interaction log."""
    VAULT.mkdir(parents=True, exist_ok=True)
    path = VAULT / f"{lead_slug(enq)}.md"
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    if not path.exists():
        lines = [
            f"# {enq['name']}",
            "",
            f"- **Enquiry:** {enq.get('id', 'new')}",
            f"- **Email:** {enq['email']}",
            f"- **Role:** {enq['occupation']} — {enq['employer'] or 'not given'}",
            f"- **Room:** {enq['room_pref']} · budget £{int(enq['budget']):,}/mo",
            f"- **Area:** {enq['area']}",
            f"- **Move-in:** {enq['move_in']} · {enq['stay_months']} months",
            f"- **Fit score:** {result['score']}/100 ({result['outcome']})",
            "",
            "## In their words",
            enq["about"] or "_Not given_",
            "",
            "## Log",
        ]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with path.open("a", encoding="utf-8") as fh:
        fh.write(f"- {stamp} — {status}\n")
    return path


# ---------- free-text email intake ----------

_ROOM_WORDS = [("principal", "Principal Room"), ("study", "Principal Room"), ("premium", "Premium Room"),
               ("en suite", "Premium Room"), ("en-suite", "Premium Room"), ("ensuite", "Premium Room"),
               ("classic", "Classic Room"), ("private", "Private furnished room")]
_AREA_WORDS = [("south west", "South West London"), ("sw", "South West London"), ("clapham", "South West London"),
               ("wandsworth", "South West London"), ("east", "East London"), ("shoreditch", "East London"),
               ("hackney", "East London"), ("south", "South London"), ("brixton", "South London"),
               ("central", "Central London"), ("city", "Central London"), ("soho", "Central London")]


def _offline_extract(text: str) -> dict:
    t = text.lower()
    email = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)
    budget = re.search(r"£\s?([\d,]{3,6})", text)
    months = re.search(r"(\d{1,2})\s*(?:months|month|mths)", t)
    year = re.search(r"\b(a|one|1)\s+year\b", t)
    name = re.search(r"(?:i'm|i am|my name is)\s+([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)", text)
    sign = re.search(r"(?:regards|thanks|best|cheers),?\s*\n+\s*([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)", text, re.I)
    work = re.search(r"(?:i work (?:as|at|for)|i'm an?|i am an?)\s+([^.,\n]{3,60})", text, re.I)
    room = next((v for k, v in _ROOM_WORDS if k in t), "Classic Room")
    area = next((v for k, v in _AREA_WORDS if re.search(rf"\b{k}\b", t)), "South London")
    student = "student" in t
    return {
        "name": (name or sign).group(1) if (name or sign) else "",
        "email": email.group(0) if email else "",
        "occupation": "Student" if student else "Working professional",
        "employer": work.group(1).strip() if work and not student else "",
        "room_pref": room,
        "budget": int(budget.group(1).replace(",", "")) if budget else 0,
        "move_in": (date.today() + timedelta(days=30)).isoformat(),
        "stay_months": int(months.group(1)) if months else (12 if year else 6),
        "area": area,
        "about": text.strip()[:600],
    }


def extract_from_email(text: str, mode: str) -> tuple[dict, str]:
    """Turn a free-text enquiry into structured fields. Returns (fields, source)."""
    base = _offline_extract(text)
    try:
        from llm_service import LLMService
        llm = LLMService.get_llm(mode)
        prompt = (
            "Extract the enquiry details from this email to a London co-living company. Today is "
            f"{date.today().isoformat()}. Reply with JSON only, keys: name, email, occupation (one of "
            "'Working professional', 'Student', 'Other'), employer (role and company, '' if not stated), "
            f"room_pref (one of {list(ROOM_TIERS)}; own bathroom or en suite means 'Premium Room', a study or "
            "the largest room means 'Principal Room', a shared bathroom or the cheapest option means 'Private "
            "furnished room', no preference means 'Classic Room'), budget (monthly GBP integer, 0 if not stated), "
            "move_in (ISO date; estimate from phrases like 'early March'), stay_months (integer), "
            "area (one of 'Central London','East London','South London','South West London'), "
            "about (one or two sentences in their own words). Never invent details: use '' or 0 when missing."
            f"\n\nEMAIL:\n{text}"
        )
        raw = llm.invoke(prompt).content
        data = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
        out = {**base, **{k: v for k, v in data.items() if k in base and v not in (None, "")}}
        if out["room_pref"] not in ROOM_TIERS:
            out["room_pref"] = base["room_pref"]
        out["budget"] = int(re.sub(r"[^\d]", "", str(out["budget"])) or 0)
        out["stay_months"] = int(re.sub(r"[^\d]", "", str(out["stay_months"])) or 0)
        date.fromisoformat(out["move_in"])
        return out, "AI"
    except Exception:
        return base, "offline rules"


# ---------- learning from corrections ----------

def redraft_with_rules(draft: str, note: str, rules: list[str], mode: str) -> tuple[str, bool]:
    """Rewrite the draft so it follows Lee's note and every learned rule. Returns (draft, used_llm)."""
    try:
        from llm_service import LLMService
        llm = LLMService.get_llm(mode)
        rule_text = "\n".join(f"- {r}" for r in rules) or "- (none yet)"
        prompt = (
            "You write emails for Laetus Living, a premium London co-living brand. Rewrite the draft below.\n"
            f"Apply this correction from the owner: {note}\n"
            f"Always follow these house rules:\n{rule_text}\n"
            "Keep every fact, date, call slot and the sign-off unless the correction says otherwise. Warm, "
            "precise British English, no exclamation marks, no invented details. Return only the email.\n\n"
            f"DRAFT:\n{draft}"
        )
        new = llm.invoke(prompt).content.strip()
        return (new or draft), bool(new)
    except Exception:
        return draft, False
