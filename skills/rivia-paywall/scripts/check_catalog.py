#!/usr/bin/env python3
"""Check the standard Rivia subscription pair using only read-only ASC queries."""

import argparse
import json
import subprocess
import sys
from contextlib import contextmanager
from datetime import date


def rows(*args):
    result = subprocess.run(
        ["asc", "--read-only", *args, "--paginate", "--output", "json"],
        capture_output=True,
        check=False,
        text=True,
        timeout=60,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"asc exited {result.returncode}")
    response = json.loads(result.stdout)
    data = response["data"]
    links = response.get("links", {})
    if not isinstance(data, list) or not isinstance(links, dict) or links.get("next"):
        raise ValueError("expected a complete result list from asc")
    if len(data) != response["meta"]["paging"]["total"]:
        raise ValueError("incomplete ASC result count")
    return data


def identifier(record):
    value = record["id"]
    if not isinstance(value, str) or not value.strip():
        raise ValueError("missing ASC resource ID")
    return value


def audit(bundle_id, annual, weekly, day):
    status = 0

    def mismatch(message):
        nonlocal status
        status = max(status, 1)
        print("MISMATCH", message)

    def unknown(label, error):
        nonlocal status
        status = 2
        print(f"UNKNOWN {label} — {error}", file=sys.stderr)

    @contextmanager
    def reading(label):
        # ASC can allow offer reads while denying distribution reads. Keep the independent evidence.
        try:
            yield
        except (
            OSError,
            subprocess.TimeoutExpired,
            KeyError,
            TypeError,
            ValueError,
        ) as error:
            unknown(label, error)

    with reading(bundle_id):
        apps = rows("apps", "list", "--bundle-id", bundle_id)
        if len(apps) != 1 or apps[0]["attributes"]["bundleId"] != bundle_id:
            raise ValueError("expected one accessible app matching the exact bundle ID")
        app = identifier(apps[0])
        print(f"{bundle_id} (ASC {app}), offer schedule on {day}")
        subscription_groups = rows("subscriptions", "groups", "list", "--app", app)
    if status:
        return status

    products = {annual: [], weekly: []}
    for index, group in enumerate(subscription_groups, 1):
        with reading(f"{bundle_id} subscription group {index}"):
            group_id = identifier(group)
            for record in rows("subscriptions", "list", "--group-id", group_id):
                with reading(f"product in group {group_id}"):
                    attrs = record["attributes"]
                    name = attrs["productId"]
                    if not isinstance(name, str) or not name.strip():
                        raise ValueError("missing product ID")
                    if name in products:
                        products[name].append((record, group_id, attrs))
    # Only complete discovery can establish that a product ID is absent.
    discovery_complete = status == 0

    territories = set()
    with reading("ASC territories"):
        territories = {identifier(t) for t in rows("pricing", "territories", "list")}
        if not territories:
            raise ValueError("empty territory list")

    def coverage(label, actual, uncertain, unlocated):
        if not territories:
            print(
                f"UNKNOWN {label} — found {len(actual)}, expected territories unknown"
            )
            return
        missing, extra = territories - actual - uncertain, actual - territories
        print(f"{label} — {len(actual & territories)}/{len(territories)} territories")
        # Each qualifying but unlocated record could cover at most one gap.
        if unlocated and len(missing) > unlocated:
            mismatch(f"{label} missing at least {len(missing) - unlocated} territories")
        elif missing and not unlocated:
            mismatch(f"{label} missing {', '.join(sorted(missing))}")
        if extra:
            mismatch(f"{label} unexpected {', '.join(sorted(extra))}")

    groups, levels = set(), set()
    for name, period in ((annual, "ONE_YEAR"), (weekly, "ONE_WEEK")):
        if not products[name]:
            if discovery_complete:
                mismatch(f"{name} missing from {bundle_id}")
            else:
                unknown(name, "incomplete subscription group data")
            continue
        if len(products[name]) != 1:
            unknown(name, "ambiguous product ID")
            continue
        record, group, attrs = products[name][0]
        groups.add(group)
        level, actual, state = (
            attrs.get(k) for k in ("groupLevel", "subscriptionPeriod", "state")
        )
        if not isinstance(level, int) or level < 1:
            unknown(name, "missing subscription level")
        else:
            levels.add(level)
        if not actual:
            unknown(name, "missing subscription period")
        elif actual != period:
            mismatch(f"{name} expected {period}, got {actual}")
        if not state:
            unknown(name, "missing review state")
        try:
            product = identifier(record)
        except (KeyError, TypeError, ValueError) as error:
            unknown(name, error)
            continue
        print(
            f"{name} (ASC {product}) — group {group}, level {level}, {actual}, {state}"
        )

        with reading(f"{name} current availability"):
            available = rows(
                "subscriptions",
                "pricing",
                "availability",
                "available-territories",
                "--subscription-id",
                product,
            )
            coverage(
                f"{name} current availability",
                {identifier(t) for t in available},
                set(),
                0,
            )

        with reading(f"{name} introductory offers"):
            offers = rows(
                "subscriptions",
                "offers",
                "introductory",
                "list",
                "--subscription-id",
                product,
                "--include",
                "territory",
            )
            required = {
                "offerMode": "FREE_TRIAL",
                "duration": "THREE_DAYS",
                "numberOfPeriods": 1,
                "targetSubscriptionPlanType": "UPFRONT",
            }
            trials, unexpected, uncertain, boundary = set(), set(), set(), set()
            unlocated = 0
            for index, offer in enumerate(offers, 1):
                try:
                    territory = identifier(offer["relationships"]["territory"]["data"])
                    located = True
                except (KeyError, TypeError, ValueError) as error:
                    # An active Weekly offer is wrong even without a storefront ID.
                    territory = f"unidentified storefront (offer {index})"
                    located = False
                    unknown(f"{name} offer {index} territory", error)

                terms = offer.get("attributes") if isinstance(offer, dict) else None
                if not isinstance(terms, dict):
                    unknown(f"{name} {territory} offer", "missing attributes")
                    uncertain.add(territory)
                    if not located:
                        unlocated += 1
                    continue
                try:
                    start = date.fromisoformat(terms["startDate"])
                    end_date = terms.get("endDate")
                    end = date.fromisoformat(end_date) if end_date is not None else None
                    if end and end < start:
                        raise ValueError("offer ends before it starts")
                    if start > day or (end and end < day):
                        continue
                    # A calendar date alone cannot establish the exact cutover in each storefront.
                    active = day not in (start, end)
                    if not active:
                        boundary.add(territory)
                except (KeyError, TypeError, ValueError) as error:
                    active = False
                    unknown(f"{name} {territory} offer", error)

                # Only a potential match can make a missing Annual storefront uncertain.
                if name == weekly or any(
                    terms.get(key) is not None and terms[key] != value
                    for key, value in required.items()
                ):
                    if active:
                        unexpected.add(territory)
                    elif name == weekly:
                        uncertain.add(territory)
                    continue
                incomplete = [key for key in required if terms.get(key) is None]
                if incomplete:
                    unknown(
                        f"{name} {territory} offer", f"missing {', '.join(incomplete)}"
                    )
                if not located:
                    unlocated += 1
                elif active and not incomplete:
                    trials.add(territory)
                else:
                    uncertain.add(territory)
            if unexpected:
                mismatch(
                    f"{name} unexpected introductory terms in {', '.join(sorted(unexpected))}"
                )
            if name == annual:
                coverage("Annual three-day trial", trials, uncertain, unlocated)
            elif not (unexpected or boundary or uncertain):
                print("Weekly has no active introductory offers")
            if boundary:
                unknown(
                    name, f"verify storefront cutover for {', '.join(sorted(boundary))}"
                )

    if len(groups) > 1 or len(levels) > 1:
        mismatch("Annual and Weekly must share the same group and level")
    return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle-id", required=True)
    parser.add_argument("--annual", required=True, help="Annual StoreKit product ID")
    parser.add_argument("--weekly", required=True, help="Weekly StoreKit product ID")
    parser.add_argument(
        "--date", required=True, type=date.fromisoformat, metavar="YYYY-MM-DD"
    )
    args = parser.parse_args()
    if args.annual == args.weekly or any(
        not v.strip() for v in (args.bundle_id, args.annual, args.weekly)
    ):
        parser.error("provide a bundle ID and two distinct product IDs")
    sys.exit(audit(args.bundle_id, args.annual, args.weekly, args.date))
