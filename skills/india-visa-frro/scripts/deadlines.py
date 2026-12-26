#!/usr/bin/env python3
"""India stay, registration and overstay calculator (rules as of 24 Dec 2026).

The arrival day counts as day 1 and the departure day counts as a day in India.
That is the cautious reading; the official pages do not define the count.
"""
import argparse
from datetime import date, timedelta


def day(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a date like 2026-11-01")


def stay(text):
    parts = text.split(":")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError("a stay looks like 2026-01-05:2026-03-10")
    start, end = day(parts[0]), day(parts[1])
    if end < start:
        raise argparse.ArgumentTypeError(f"stay {text} ends before it starts")
    return start, end


def fmt(d):
    return f"{d:%A} {d.day} {d:%B %Y}"


def last_day_by_visit(arrival, limit):
    return arrival + timedelta(days=limit - 1)


def last_day_by_year(arrival, stays, limit=180):
    """Last day before a calendar-year total would pass the limit.

    The count restarts each 1 January, so look at the arrival year and,
    if the stay runs into it, the following one.
    """
    present = set()
    for start, end in stays:
        present.update(start + timedelta(days=i) for i in range((end - start).days + 1))
    d, year = arrival, arrival.year
    used = sum(1 for p in present if p.year == year and p < arrival)
    if used >= limit:
        return arrival - timedelta(days=1), used
    before = used
    while True:
        if d.year != year:
            year, used = d.year, 0
        used += 1
        if used == limit:
            return d, before
        d += timedelta(days=1)


def days_in_year(a, today):
    year_start = date(today.year, 1, 1)
    spans = [s for s in a.stay] + [(a.arrival, today)]
    present = set()
    for start, end in spans:
        d = max(start, year_start)
        while d <= min(end, today):
            present.add(d)
            d += timedelta(days=1)
    return len(present)


def extend(a):
    today = a.today or date.today()
    print(f"Permission to stay ends: {fmt(a.expiry)}")
    ideal, minimum = a.expiry - timedelta(days=60), a.expiry - timedelta(days=14)
    working = minimum
    while working.weekday() > 4:
        working -= timedelta(days=1)
    if ideal >= today:
        print(f"Apply by: {fmt(ideal)} (60 days ahead)")
    else:
        print("Apply: NOW, within days. The recommended 60 days ahead has gone.")
    print(f"Portal advice, at least 2 weeks ahead (not a safe date): {fmt(minimum)}; last weekday before it: {fmt(working)}"
          + ("  ALREADY PASSED" if minimum < today else ""))
    left = (a.expiry - today).days
    print(f"Days left: {left}" if left >= 0 else f"EXPIRED {-left} day(s) ago")


def register(a):
    for start, end in a.stay:
        if end >= a.arrival:
            raise SystemExit(f"Earlier stay ending {end} overlaps the arrival on {a.arrival}.")
    if a.visa_expiry and a.visa_expiry < a.arrival:
        raise SystemExit("The visa expires before the arrival date. Check the dates.")
    today = a.today or date.today()
    print(f"Arrival: {fmt(a.arrival)} (day 1)")
    if a.visa_type == "long":
        deadline = a.arrival + timedelta(days=13)
        print(f"Register with the FRRO by: {fmt(deadline)} (day 14)")
        if a.visa_expiry:
            print(f"Visa ends: {fmt(a.visa_expiry)}")
            print(f"Start any extension by: {fmt(a.visa_expiry - timedelta(days=60))} "
                  f"(portal minimum: {fmt(a.visa_expiry - timedelta(days=14))})")
    else:
        limit = a.stay_limit
        by_visit = last_day_by_visit(a.arrival, limit)
        day_180 = last_day_by_visit(a.arrival, 180)
        by_year, used = last_day_by_year(a.arrival, a.stay)
        leave_by, why = by_visit, f"day {limit} of this visit"
        if a.visa_expiry and a.visa_expiry < leave_by:
            leave_by, why = a.visa_expiry, "visa expiry"
        trigger = min(day_180, by_year)
        print(f"Earlier days in India this calendar year: {used}")
        if a.arrival <= today:
            print(f"Days in India in {today.year}, to {fmt(today)}: {days_in_year(a, today)}")
        if by_year < a.arrival:
            print("WARNING: the year's 180 days were already used up before this arrival.")
        print(f"STAY LIMIT, this visit: {fmt(leave_by)} ({why})")
        print(f"REGISTRATION, if staying past 180 days in one visit or in the year: by {fmt(trigger)}")
        print(f"e-Tourist: treat {fmt(min(leave_by, trigger))} as the last day; it cannot be extended "
              "or converted (marriage to an Indian is a possible exception).")
        if today > leave_by:
            print(f"WARNING, OVERSTAY: {(today - leave_by).days} day(s) past the stay limit on {fmt(today)}, "
                  "unless permission to stay longer was given.")
        elif today > trigger:
            print(f"WARNING, LATE REGISTRATION: {(today - trigger).days} day(s) late on {fmt(today)}. "
                  "This visit is still within its own limit.")
            print("1 January does not cure a missed deadline.")
        elif by_visit.year > a.arrival.year:
            print("The yearly count restarts on 1 January.")
        tax = tax_day(a)
        if tax and tax <= max(leave_by, today):
            print(f"Tax: day 182 in the April to March tax year falls on {fmt(tax)}, if they stay on. "
                  "Suggest a tax adviser.")
        return
    if today > deadline:
        print(f"WARNING: already {(today - deadline).days} day(s) past that date on {fmt(today)}.")


def tax_day(a):
    """Day 182 of presence in the April to March tax year(s) this visit touches."""
    present = set()
    for start, end in a.stay:
        present.update(start + timedelta(days=i) for i in range((end - start).days + 1))
    year = a.arrival.year if a.arrival.month >= 4 else a.arrival.year - 1
    d, used = a.arrival, sum(1 for p in present if p >= date(year, 4, 1))
    while d < date(year + 1, 4, 1):
        used += 1
        if used >= 182:
            return d
        d += timedelta(days=1)
    return None


def penalty(days):
    for top, amount in ((30, "10,000"), (90, "20,000"), (180, "50,000"), (365, "1,00,000")):
        if days <= top:
            return f"₹{amount}"
    return ("₹2,50,000 to ₹3,00,000 (₹2 lakh plus ₹50,000 per further year or part; "
            "gazette caps it at ₹3 lakh)")


def overstay(a):
    days = (a.exit - a.last_legal_day).days
    if days <= 0:
        print("No overstay on these dates.")
        return
    print(f"Overstay on {fmt(a.exit)}: {days} day(s)")
    print(f"Penalty, most nationalities: {penalty(days)}")
    print("Lower amounts apply to a few groups; see references/registration-and-penalties.md.")
    for top in (30, 90, 180, 365):
        if days <= top:
            print(f"This band ends on: {fmt(a.last_legal_day + timedelta(days=top))}")
            break
    print("If the visa is still valid and only the 180-day yearly limit was passed, this scale is likely but unconfirmed.")
    print("Missed registration is charged separately on the same scale.")
    if days > 365:
        print("Over a year: recommend an immigration lawyer.")


def late(a):
    days = (a.filing - a.deadline).days
    if days <= 0:
        print("Not late on these dates.")
        return
    print(f"Registration late on {fmt(a.filing)}: {days} day(s) after the deadline")
    print(f"Penalty, most nationalities: {penalty(days)}")
    for top in (30, 90, 180, 365):
        if days <= top:
            print(f"This band ends on: {fmt(a.deadline + timedelta(days=top))}")
            break
    if penalty(days + 14) != penalty(days):
        print(f"If the FRRO counts from arrival instead: {penalty(days + 14)}")
    elif days <= 365:
        end = next(t for t in (30, 90, 180, 365) if days <= t)
        print(f"Counting from arrival (14-day rule), the band could end on: "
              f"{fmt(a.deadline + timedelta(days=end - 14))}")
    print("This is late registration, not an overstay, if the visa is still valid.")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("register", help="registration date, stay limit and day counts")
    r.add_argument("--arrival", type=day, required=True)
    r.add_argument("--visa-type", choices=("long", "short"), required=True,
                   help="long: over 180 days, no per-stay cap; short: 180 days or less, or capped stays")
    r.add_argument("--visa-expiry", type=day)
    r.add_argument("--stay-limit", type=int, default=180, help="per-visit cap printed on the visa")
    r.add_argument("--stay", type=stay, action="append", default=[],
                   help="earlier stay as ARRIVAL:DEPARTURE; repeat as needed")
    r.add_argument("--today", type=day, help="compare with this date (default: the system date)")
    r.set_defaults(func=register)
    o = sub.add_parser("overstay", help="overstay days and penalty")
    o.add_argument("--last-legal-day", type=day, required=True)
    o.add_argument("--exit", type=day, required=True)
    o.set_defaults(func=overstay)
    e = sub.add_parser("extend", help="when to apply for an extension")
    e.add_argument("--expiry", type=day, required=True, help="earlier of visa and RC/RP end dates")
    e.add_argument("--today", type=day)
    e.set_defaults(func=extend)
    l = sub.add_parser("late", help="late registration days and penalty")
    l.add_argument("--deadline", type=day, required=True)
    l.add_argument("--filing", type=day, required=True)
    l.set_defaults(func=late)
    a = p.parse_args()
    if a.cmd == "register" and not 1 <= a.stay_limit <= 180:
        p.error("--stay-limit must be between 1 and 180")
    a.func(a)


if __name__ == "__main__":
    main()
