"""Offline ASC responses for the standard Annual and Weekly pair."""

import io
import json
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from unittest.mock import patch

import check_catalog


class CatalogTests(unittest.TestCase):
    def setUp(self):
        def product(resource, name, period):
            return {
                "id": resource,
                "attributes": {
                    "productId": name,
                    "groupLevel": 1,
                    "subscriptionPeriod": period,
                    "state": "MISSING_METADATA",
                },
            }

        def trial(territory):
            return {
                "attributes": {
                    "startDate": "2025-01-01",
                    "duration": "THREE_DAYS",
                    "offerMode": "FREE_TRIAL",
                    "numberOfPeriods": 1,
                    "targetSubscriptionPlanType": "UPFRONT",
                },
                "relationships": {"territory": {"data": {"id": territory}}},
            }

        self.products = [
            product("1", "annual", "ONE_YEAR"),
            product("2", "weekly", "ONE_WEEK"),
        ]
        self.annual = [trial("USA"), trial("CZE")]
        self.weekly = []
        territories = [{"id": "USA"}, {"id": "CZE"}]
        self.availability = "subscriptions pricing availability available-territories --subscription-id 1"
        self.responses = {
            "apps list --bundle-id app": [
                {"id": "123", "attributes": {"bundleId": "app"}}
            ],
            "subscriptions groups list --app 123": [{"id": "456"}],
            "subscriptions list --group-id 456": self.products,
            "pricing territories list": territories,
            self.availability: territories,
            "subscriptions pricing availability available-territories --subscription-id 2": territories,
            "subscriptions offers introductory list --subscription-id 1 --include territory": self.annual,
            "subscriptions offers introductory list --subscription-id 2 --include territory": self.weekly,
        }

    def check(self, expected):
        def run(command, **kwargs):
            self.assertEqual(command[:2], ["asc", "--read-only"])
            self.assertEqual(command[-3:], ["--paginate", "--output", "json"])
            response = self.responses[" ".join(command[2:-3])]
            if isinstance(response, subprocess.CompletedProcess):
                return response
            payload = {"data": response, "meta": {"paging": {"total": len(response)}}}
            return subprocess.CompletedProcess(command, 0, json.dumps(payload))

        output = io.StringIO()
        with (
            patch("subprocess.run", run),
            redirect_stdout(output),
            redirect_stderr(output),
        ):
            status = check_catalog.audit("app", "annual", "weekly", date(2026, 12, 20))
        self.assertEqual(status, expected, output.getvalue())
        return output.getvalue()

    def test_pair_matches_even_before_review_metadata_is_complete(self):
        self.check(0)

    def test_missing_territory_and_wrong_weekly_offer(self):
        self.weekly.append(self.annual.pop())
        output = self.check(1)
        self.assertIn("missing CZE", output)
        self.assertIn("weekly unexpected", output)

    def test_unavailable_offer(self):
        for change in (
            {"duration": "ONE_WEEK"},
            {"offerMode": "PAY_AS_YOU_GO"},
            {"numberOfPeriods": 2},
            {"startDate": "2027-01-01"},
            {"endDate": "2026-01-01"},
            {"targetSubscriptionPlanType": "MONTHLY"},
        ):
            with (
                self.subTest(change=change),
                patch.dict(self.annual[0]["attributes"], change),
            ):
                self.assertIn("missing USA", self.check(1))

    def test_boundary_date_is_unverified(self):
        self.annual[0]["attributes"]["endDate"] = "2026-12-20"
        output = self.check(2)
        self.assertIn("1/2 territories", output)
        self.assertNotIn("missing USA", output)

    def test_products_and_availability(self):
        self.products[0]["attributes"].update(
            groupLevel=2, subscriptionPeriod="ONE_MONTH"
        )
        self.responses[self.availability] = [{"id": "USA"}]
        output = self.check(1)
        self.assertIn("same group and level", output)
        self.assertIn("ONE_MONTH", output)
        self.assertIn("availability missing CZE", output)
        self.products.pop()
        self.assertIn("weekly missing", self.check(1))

    def test_permission_error_preserves_other_findings(self):
        self.responses[self.availability] = subprocess.CompletedProcess(
            [], 1, stderr="forbidden"
        )
        self.annual.pop()
        output = self.check(2)
        self.assertIn("forbidden", output)
        self.assertIn("missing CZE", output)

    def test_partial_group_discovery_preserves_findings_and_uncertainty(self):
        groups = self.responses["subscriptions groups list --app 123"]
        groups.insert(0, {"id": "999"})
        self.responses["subscriptions list --group-id 999"] = (
            subprocess.CompletedProcess([], 1, stderr="forbidden")
        )
        self.products[0]["attributes"]["subscriptionPeriod"] = "ONE_MONTH"
        self.weekly.append(self.annual[0])
        output = self.check(2)
        self.assertIn("forbidden", output)
        self.assertIn("expected ONE_YEAR, got ONE_MONTH", output)
        self.assertIn("weekly unexpected", output)
        self.products.pop()
        output = self.check(2)
        self.assertNotIn("weekly missing", output)
        self.assertIn("UNKNOWN weekly", output)

    def test_unavailable_level_does_not_hide_period_or_group_mismatches(self):
        self.responses["subscriptions groups list --app 123"].append({"id": "789"})
        self.responses["subscriptions list --group-id 789"] = [self.products.pop()]
        attrs = self.products[0]["attributes"]
        del attrs["groupLevel"]
        attrs["subscriptionPeriod"] = "ONE_MONTH"
        output = self.check(2)
        self.assertIn("expected ONE_YEAR, got ONE_MONTH", output)
        self.assertIn("same group and level", output)

    def test_partial_or_malformed_response_is_unknown(self):
        for data in (
            "invalid json",
            '{"data": [], "links":{"next":"more"}}',
            '{"data": [], "meta":{"paging":{"total":1}}}',
        ):
            with self.subTest(data=data):
                self.responses[self.availability] = subprocess.CompletedProcess(
                    [], 0, stdout=data
                )
                self.check(2)

    def test_bad_offer_keeps_other_storefront_findings(self):
        self.weekly.extend(self.annual)
        self.annual[1]["attributes"]["startDate"] = None
        output = self.check(2)
        self.assertIn("weekly unexpected introductory terms in USA", output)
        self.assertIn("UNKNOWN annual CZE", output)
        self.assertNotIn("missing CZE", output)
        self.assertNotIn("Weekly has no", output)

    def test_unidentified_offer_cannot_prove_a_missing_storefront(self):
        del self.annual[0]["relationships"]
        output = self.check(2)
        self.assertNotIn("missing USA", output)
        self.annual.pop()
        self.assertIn("missing at least 1", self.check(2))

    def test_bad_date_cannot_make_a_wrong_duration_qualify(self):
        self.annual[0]["attributes"].update(duration="ONE_WEEK", startDate=None)
        self.assertIn("missing USA", self.check(2))

    def test_unidentified_weekly_offer_still_violates_no_intro_rule(self):
        trial = self.annual.pop()
        del trial["relationships"]
        self.weekly.append(trial)
        output = self.check(2)
        self.assertIn("MISMATCH weekly unexpected introductory terms", output)
        self.assertNotIn("Weekly has no", output)

    def test_unidentified_nonqualifying_offer_cannot_cover_a_gap(self):
        del self.annual[0]["relationships"]
        for change in (
            {"endDate": "2025-03-01"},
            {"startDate": "2027-01-01"},
            {"duration": "ONE_WEEK"},
        ):
            with (
                self.subTest(change=change),
                patch.dict(self.annual[0]["attributes"], change),
            ):
                output = self.check(2)
                self.assertIn("missing USA", output)
                if "duration" in change:
                    self.assertIn(
                        "MISMATCH annual unexpected introductory terms", output
                    )
