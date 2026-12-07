"""Streamlit UI for the Laetus Living enquiry-desk demo."""

from __future__ import annotations

import copy
from datetime import datetime
from html import escape

import pandas as pd
import streamlit as st

from .data import BLANK_ENQUIRY, HOUSE_RULES_MD, ROOM_TIERS, AREAS, SAMPLE_EMAILS, SAMPLE_ENQUIRIES
from .pipeline import (VAULT, extract_from_email, lead_slug, polish_with_llm, redraft_with_rules,
                       run_pipeline, write_lead_file)

STATUS_ORDER = ["New", "Awaiting approval", "Approved", "Declined"]
STATUS_LABEL = {"Changes requested": "Changes"}
STATUS_TONE = {
    "New": "neutral",
    "Awaiting approval": "brass",
    "Changes requested": "brass",
    "Approved": "forest",
    "Declined": "muted",
}
OUTCOME_TONE = {"Qualified": "forest", "Needs info": "brass", "Not a fit": "rust"}


# ---------- state ----------

def _state() -> dict:
    if "laetus" not in st.session_state:
        st.session_state.laetus = {
            "leads": {e["id"]: {"enq": copy.deepcopy(e), "result": None, "status": "New",
                                "trace": [], "draft": "", "edited": False}
                      for e in SAMPLE_ENQUIRIES},
            "selected": SAMPLE_ENQUIRIES[0]["id"],
            "next_id": 1047,
            "activity": [],
            "rules": [],
        }
    st.session_state.laetus.setdefault("rules", [])
    return st.session_state.laetus


def _rules_md(s: dict) -> str:
    learned = "\n".join(f"- {r}" for r in s["rules"]) or "- Nothing yet. Use **Needs changes** on a draft to teach one."
    return HOUSE_RULES_MD + "\n## Learned from Lee\n" + learned + "\n"


def _save_rules(s: dict) -> None:
    VAULT.parent.mkdir(parents=True, exist_ok=True)
    (VAULT.parent / "CLAUDE.md").write_text(_rules_md(s), encoding="utf-8")


def _log(s: dict, text: str) -> None:
    s["activity"].insert(0, (datetime.now().strftime("%H:%M"), text))


def _pill(text: str, tone: str) -> str:
    return f'<span class="lx-pill lx-{tone}">{escape(text)}</span>'


def _process(s: dict, lead_id: str, live: bool, mode: str = "groq", pre_steps=None) -> None:
    lead = s["leads"][lead_id]
    trace = list(pre_steps or [])
    if live:
        with st.status(f"Agent working on {lead['enq']['name'] or 'new enquiry'}", expanded=True) as box:
            for label, detail in trace:
                box.write(f"**{label}** — {detail}")

            def on_step(label, detail):
                trace.append((label, detail))
                box.write(f"**{label}** — {detail}")
            result = run_pipeline(lead["enq"], on_step=on_step)
            if s["rules"]:
                on_step("Apply house rules", f"{len(s['rules'])} rule(s) learned from Lee")
                result["draft"], _ = redraft_with_rules(result["draft"], "Apply the house rules.", s["rules"], mode)
            box.update(label=f"Done in {result['elapsed']:.1f}s — reply drafted, waiting for you",
                       state="complete", expanded=False)
    else:
        result = run_pipeline(lead["enq"], on_step=lambda l, d: trace.append((l, d)), delay=0)
        if s["rules"]:
            trace.append(("Apply house rules", f"{len(s['rules'])} rule(s) learned from Lee"))
            result["draft"], _ = redraft_with_rules(result["draft"], "Apply the house rules.", s["rules"], mode)
    lead.update(result=result, trace=trace, draft=result["draft"], status="Awaiting approval", edited=False)
    _log(s, f"Drafted reply for {lead['enq']['name']} · {result['outcome']} · {result['score']}/100")


# ---------- sections ----------

def _header() -> None:
    st.markdown(
        """
        <div class="lx-head">
          <div>
            <div class="lx-word">Laetus Living</div>
            <div class="lx-sub">Enquiry desk — agent proof of concept</div>
          </div>
          <div class="lx-note">Demo with made-up applicants and example prices. Nothing is sent from
          this screen. In the live version, approved replies land in Gmail as drafts.</div>
        </div>
        <div class="lx-flow">
          <div><b>1</b><span><strong>Enquiry arrives</strong>Email, website form or portal</span></div>
          <div><b>2</b><span><strong>Agent reads it</strong>Pulls out the details, scores the fit, drafts a reply</span></div>
          <div><b>3</b><span><strong>You decide</strong>Approve, correct or decline. Corrections become rules</span></div>
          <div><b>4</b><span><strong>It remembers</strong>Every applicant and rule saved as a plain file</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _stats(s: dict) -> None:
    leads = list(s["leads"].values())
    done = [l for l in leads if l["result"]]
    waiting = sum(l["status"] == "Awaiting approval" for l in leads)
    qualified = sum(1 for l in done if l["result"]["outcome"] == "Qualified")
    avg = sum(l["result"]["elapsed"] for l in done) / len(done) if done else 0
    items = [
        ("Enquiries today", str(len(leads))),
        ("Waiting for you", str(waiting)),
        ("Qualified", f"{qualified} of {len(done)}" if done else "—"),
        ("Agent time per enquiry", (f"{avg:.1f}s" if avg >= 0.1 else "<0.1s") if done else "—"),
    ]
    cells = "".join(f'<div class="lx-stat"><span>{escape(k)}</span><b>{escape(v)}</b></div>' for k, v in items)
    st.markdown(f'<div class="lx-stats">{cells}</div>', unsafe_allow_html=True)


def _inbox(s: dict, mode: str) -> None:
    head_l, head_r = st.columns([0.55, 0.45], vertical_alignment="center")
    head_l.markdown("#### Inbox")
    new_ids = [k for k, l in s["leads"].items() if l["status"] == "New"]
    if head_r.button(f"Process {len(new_ids)} new", icon=":material/bolt:", disabled=not new_ids,
                     width="stretch", key="lx_all"):
        for k in new_ids:
            _process(s, k, live=False, mode=mode)
        st.rerun()

    rows = [{
        "Received": l["enq"].get("received", "—"),
        "Applicant": l["enq"]["name"],
        "Room": l["enq"]["room_pref"].replace(" Room", "").replace("Private furnished room", "Private"),
        "Budget": f"£{int(l['enq']['budget']):,}",
        "Fit": l["result"]["score"] if l["result"] else None,
        "Status": l["status"],
    } for l in s["leads"].values()]
    ids = list(s["leads"].keys())
    event = st.dataframe(
        pd.DataFrame(rows), hide_index=True, width="stretch", on_select="rerun",
        selection_mode="single-row", key="lx_table",
        column_config={
            "Fit": st.column_config.ProgressColumn("Fit", min_value=0, max_value=100, format="%d"),
            "Received": st.column_config.TextColumn(width="small"),
        },
    )
    if event.selection.rows:
        s["selected"] = ids[event.selection.rows[0]]

    with st.expander("Type an enquiry into a form instead", icon=":material/edit_square:"):
        _new_enquiry_form(s)


def _paste_box(s: dict, mode: str) -> None:
    st.markdown("#### New enquiry")
    st.caption("Paste any enquiry exactly as it arrived. The agent reads it, fills in the details and drafts a reply.")

    if s.pop("clear_paste", False):
        st.session_state.lx_paste = ""
        st.session_state.lx_example = None

    def _load():
        pick = st.session_state.get("lx_example")
        if pick:
            st.session_state.lx_paste = SAMPLE_EMAILS[pick]

    st.pills("Try an example", list(SAMPLE_EMAILS), key="lx_example", on_change=_load,
             label_visibility="collapsed")
    text = st.text_area("Enquiry email", key="lx_paste", height=150, label_visibility="collapsed",
                        placeholder="Paste an email, WhatsApp message or portal enquiry here")
    if st.button("Read it and draft a reply", type="primary", icon=":material/auto_awesome:",
                 disabled=not text.strip(), width="stretch", key="lx_read"):
        with st.spinner("Reading the email"):
            fields, source = extract_from_email(text, mode)
        lid = f"ENQ-{s['next_id']}"
        s["next_id"] += 1
        fields.update(id=lid, received=datetime.now().strftime("%H:%M"))
        s["leads"][lid] = {"enq": fields, "result": None, "status": "New", "trace": [], "draft": "",
                           "edited": False}
        s["selected"] = lid
        missing = [k for k in ("name", "email", "employer") if not fields.get(k)]
        _process(s, lid, live=True, mode=mode, pre_steps=[
            ("Read pasted email", f"Details pulled out by {source}"
             + (f" · missing: {', '.join(missing)}" if missing else " · nothing missing"))])
        _log(s, f"New enquiry from {fields.get('name') or 'unknown sender'} (pasted email)")
        s["clear_paste"] = True
        st.rerun()


def _new_enquiry_form(s: dict) -> None:
    b = BLANK_ENQUIRY
    with st.form("lx_new", clear_on_submit=True, border=False):
        c1, c2 = st.columns(2)
        name = c1.text_input("Name")
        email = c2.text_input("Email address")
        occupation = c1.selectbox("Occupation", ["Working professional", "Student", "Other"])
        employer = c2.text_input("Employer and role")
        room = c1.selectbox("Room preference", list(ROOM_TIERS), index=1)
        area = c2.selectbox("Area", AREAS, index=AREAS.index(b["area"]))
        budget = c1.number_input("Monthly budget (£)", 500, 5000, b["budget"], step=50)
        stay = c2.number_input("Length of stay (months)", 1, 36, b["stay_months"])
        move_in = st.date_input("Move-in date", value=pd.to_datetime(b["move_in"]).date())
        about = st.text_area("Tell us a bit about yourself", height=90)
        if st.form_submit_button("Add to inbox", type="primary"):
            if not name.strip() or "@" not in email:
                st.error("Add a name and a valid email address.")
                return
            lid = f"ENQ-{s['next_id']}"
            s["next_id"] += 1
            s["leads"][lid] = {"enq": {"id": lid, "received": datetime.now().strftime("%H:%M"), "name": name,
                                       "email": email, "occupation": occupation, "employer": employer,
                                       "room_pref": room, "budget": int(budget), "move_in": move_in.isoformat(),
                                       "stay_months": int(stay), "area": area, "about": about},
                               "result": None, "status": "New", "trace": [], "draft": "", "edited": False}
            s["selected"] = lid
            _log(s, f"New enquiry from {name}")
            st.rerun()


def _detail(s: dict, mode: str) -> None:
    lid = s["selected"]
    lead = s["leads"][lid]
    e, r = lead["enq"], lead["result"]

    tone = OUTCOME_TONE.get(r["outcome"], "neutral") if r else "neutral"
    badge = _pill(f"{r['outcome']} · {r['score']}", tone) if r else ""
    st.markdown(
        f"""
        <div class="lx-person">
          <div class="lx-name">{escape(e['name'])} {badge}</div>
          <div class="lx-meta">{escape(e['email'])} · {escape(e['occupation'])}{' — ' + escape(e['employer']) if e['employer'] else ''}</div>
          <div class="lx-meta">{escape(e['room_pref'])} · £{int(e['budget']):,}/mo · {escape(e['area'])} ·
          move-in {escape(e['move_in'])} · {e['stay_months']} months</div>
          <blockquote class="lx-quote">{escape(e['about']) or 'No message.'}</blockquote>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not r:
        st.markdown('<p class="lx-hint">The agent has not read this enquiry yet.</p>', unsafe_allow_html=True)
        if st.button("Run the agent on this enquiry", type="primary", icon=":material/play_arrow:", key=f"run_{lid}"):
            _process(s, lid, live=True)
            st.rerun()
        return

    with st.expander("What the agent did", icon=":material/route:"):
        for i, (label, detail) in enumerate(lead["trace"], 1):
            st.markdown(f'<div class="lx-step"><i>{i}</i><b>{escape(label)}</b><span>{escape(detail)}</span></div>',
                        unsafe_allow_html=True)

    why, check = st.columns(2)
    with why:
        st.markdown("**Why it scored this way**")
        st.markdown("".join(f'<div class="lx-reason">{escape(x)}</div>' for x in r["reasons"]) or
                    '<div class="lx-hint">No positive signals.</div>', unsafe_allow_html=True)
    with check:
        st.markdown("**Check before approving**")
        st.markdown("".join(f'<div class="lx-flag">{escape(x)}</div>' for x in r["flags"]) or
                    '<div class="lx-hint">Nothing to check.</div>', unsafe_allow_html=True)

    st.markdown(f"**Draft reply** {_pill(lead['status'], STATUS_TONE[lead['status']])}", unsafe_allow_html=True)
    locked = lead["status"] in ("Approved", "Declined")
    new_text = st.text_area("Draft reply", value=lead["draft"], height=300, key=f"draft_{lid}",
                            label_visibility="collapsed", disabled=locked)
    if new_text != lead["draft"]:
        lead["draft"], lead["edited"] = new_text, True
    if s["rules"]:
        st.caption(f"Follows {len(s['rules'])} house rule(s) learned from you. See the Memory tab.")

    if locked:
        st.caption(f"{lead['status']}. Lead file: laetus_demo/vault/leads/{lead_slug(e)}.md")
        return

    a, b = st.columns(2)
    d, c = st.columns(2)
    if a.button("Approve and save to Gmail", type="primary", icon=":material/check:",
                key=f"ok_{lid}", width="stretch"):
        lead["status"] = "Approved"
        write_lead_file(e, r, "Reply approved" + (" after edits" if lead["edited"] else "") + " — saved as Gmail draft")
        _log(s, f"Approved reply to {e['name']}" + (" (edited)" if lead["edited"] else ""))
        st.rerun()
    with b.popover("Needs changes", icon=":material/edit_note:", width="stretch"):
        note = st.text_input("What should change?", key=f"note_{lid}",
                             placeholder="e.g. Always mention bills and broadband are included")
        remember = st.checkbox("Remember this for every future reply", value=True, key=f"rem_{lid}")
        if st.button("Redraft", type="primary", key=f"redo_{lid}", disabled=not note.strip()):
            if remember and note.strip() not in s["rules"]:
                s["rules"].append(note.strip())
                _save_rules(s)
            with st.spinner("Redrafting"):
                lead["draft"], used = redraft_with_rules(lead["draft"], note, s["rules"], mode)
            lead["edited"] = True
            st.session_state.pop(f"draft_{lid}", None)
            write_lead_file(e, r, f"Lee asked for a change: {note.strip()}")
            _log(s, f"Redrafted reply to {e['name']}" + (" · new rule learned" if remember else ""))
            if remember:
                st.toast("Rule saved. Every future reply will follow it.", icon=":material/school:")
            if not used:
                st.toast("AI unavailable, so the draft is unchanged. The rule is still saved.",
                         icon=":material/cloud_off:")
            st.rerun()
    if c.button("Decline", icon=":material/close:", key=f"no_{lid}", width="stretch"):
        lead["status"] = "Declined"
        write_lead_file(e, r, "Declined")
        _log(s, f"Declined {e['name']}")
        st.rerun()
    if d.button("Polish wording with AI", icon=":material/auto_fix_high:", key=f"ai_{lid}", width="stretch",
                help="Sends the draft to the LLM chosen in the sidebar. Falls back to the original on error."):
        with st.spinner("Polishing draft"):
            lead["draft"] = polish_with_llm(lead["draft"], mode)
        lead["edited"] = True
        st.session_state.pop(f"draft_{lid}", None)
        st.rerun()


def _pipeline_board(s: dict) -> None:
    cols = st.columns(len(STATUS_ORDER))
    for col, status in zip(cols, STATUS_ORDER):
        items = [l for l in s["leads"].values() if l["status"] == status]
        body = "".join(
            f'<div class="lx-card"><b>{escape(l["enq"]["name"])}</b>'
            f'<span>{escape(l["enq"]["room_pref"])} · £{int(l["enq"]["budget"]):,}</span>'
            + (f'<span class="lx-num">{l["result"]["score"]}/100 · {escape(l["result"]["outcome"])}</span>'
               if l["result"] else "")
            + "</div>"
            for l in items
        ) or '<div class="lx-empty">None</div>'
        col.markdown(f'<div class="lx-col"><h5>{escape(STATUS_LABEL.get(status, status))} <em>{len(items)}</em></h5>{body}</div>',
                     unsafe_allow_html=True)


def _brief(s: dict) -> None:
    leads = list(s["leads"].values())
    waiting = [l for l in leads if l["status"] == "Awaiting approval"]
    hot = sorted([l for l in leads if l["result"] and l["result"]["outcome"] == "Qualified"],
                 key=lambda l: -l["result"]["score"])
    new = [l for l in leads if l["status"] == "New"]
    lines = [f"Good morning Lee. {len(leads)} enquiries in the last 24 hours."]
    if waiting:
        lines.append(f"{len(waiting)} replies are drafted and waiting for your approval.")
    if hot:
        lines.append("Strongest fits: " + "; ".join(
            f"{l['enq']['name']} ({l['enq']['room_pref']}, {l['result']['score']}/100)" for l in hot[:3]) + ".")
    if new:
        lines.append(f"{len(new)} not yet processed — the agent will pick them up at 07:30.")
    flagged = [l for l in leads if l["result"] and l["result"]["flags"]]
    if flagged:
        lines.append("Worth a look: " + "; ".join(
            f"{l['enq']['name']} — {l['result']['flags'][0][0].lower() + l['result']['flags'][0][1:]}" for l in flagged[:2]) + ".")
    lines.append("Reply 'approve all' to send every waiting draft to Gmail, or open the desk to review.")

    left, right = st.columns([0.55, 0.45])
    with left:
        st.markdown(
            '<div class="lx-msg"><div class="lx-msg-from">Laetus agent · 07:00</div>'
            + "".join(f"<p>{escape(x)}</p>" for x in lines) + "</div>",
            unsafe_allow_html=True,
        )
        st.caption("Delivered to WhatsApp or Telegram each morning. Built from the same files the agent keeps.")
    with right:
        st.markdown("**Activity**")
        if s["activity"]:
            st.markdown("".join(f'<div class="lx-act"><span class="lx-num">{t}</span>{escape(x)}</div>'
                                for t, x in s["activity"][:12]), unsafe_allow_html=True)
        else:
            st.markdown('<div class="lx-hint">No activity yet. Process an enquiry on the desk.</div>',
                        unsafe_allow_html=True)


def _memory() -> None:
    s = _state()
    files = {"CLAUDE.md": _rules_md(s)}
    if VAULT.exists():
        for p in sorted(VAULT.glob("*.md")):
            files[f"leads/{p.name}"] = p.read_text(encoding="utf-8")
    left, right = st.columns([0.3, 0.7])
    with left:
        st.markdown("**Business memory**")
        st.caption("Plain markdown, versioned in git. Readable by Lee, the agent, or any other model.")
        choice = st.radio("Files", list(files), label_visibility="collapsed", key="lx_file")
        if len(files) == 1:
            st.caption("Approve or decline an enquiry to create its lead file.")
    with right:
        with st.container(border=True):
            st.code(files[choice], language="markdown", wrap_lines=True)


def _test_plan(s: dict) -> None:
    done = [l for l in s["leads"].values() if l["result"]]
    decided = [l for l in done if l["status"] == "Approved"]
    untouched = sum(1 for l in decided if not l["edited"])
    avg = sum(l["result"]["elapsed"] for l in done) / len(done) if done else 0

    st.markdown("**How the pilot is judged** — two weeks in shadow mode: the agent drafts, Lee's current "
                "process carries on, and the two are compared.")
    plan = pd.DataFrame([
        ["Time to first reply", "Hours to days", "Under 15 minutes",
         f"{avg:.1f}s agent time" if done else "—"],
        ["Fields extracted correctly", "Manual", "90% or more", "Checked by hand against each enquiry"],
        ["Drafts approved without edits", "—", "70% or more",
         f"{untouched} of {len(decided)}" if decided else "—"],
        ["Lee's time per enquiry", "~20 min (to confirm)", "Under 3 min", "Logged per approval"],
        ["Enquiries lost or unanswered", "Unknown", "Zero", "Every enquiry has a lead file"],
    ], columns=["Measure", "Today (to confirm with Lee)", "Pilot target", "This demo"])
    st.dataframe(plan, hide_index=True, width="stretch")
    st.markdown(
        """
        **Guardrails in every version**
        - Nothing leaves the business without a human pressing send.
        - The agent never invents personal details; missing facts become questions.
        - Every correction becomes a rule in `CLAUDE.md`, so the same mistake is not made twice.
        - All applicant data stays in the business's own accounts (UK GDPR).
        """
    )
    st.caption("Baseline figures are placeholders to agree on the first call, not measured data.")


# ---------- entry ----------

def render(mode: str = "groq") -> None:
    s = _state()
    _header()
    _stats(s)
    desk, board, brief, memory, plan = st.tabs(
        [":material/inbox: Enquiry desk", ":material/view_kanban: Pipeline", ":material/wb_sunny: Morning brief",
         ":material/folder_open: Memory", ":material/fact_check: Test plan"])
    with desk:
        left, right = st.columns([0.42, 0.58], gap="large")
        with left:
            _paste_box(s, mode)
            _inbox(s, mode)
        with right:
            _detail(s, mode)
    with board:
        _pipeline_board(s)
    with brief:
        _brief(s)
    with memory:
        _memory()
    with plan:
        _test_plan(s)
    if st.button("Reset demo", icon=":material/restart_alt:", key="lx_reset", type="tertiary"):
        st.session_state.pop("laetus", None)
        for f in list(VAULT.glob("*.md")) + [VAULT.parent / "CLAUDE.md"]:
            f.unlink(missing_ok=True)
        st.rerun()
