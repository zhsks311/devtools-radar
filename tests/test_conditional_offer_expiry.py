import json
import shutil
import subprocess
import unittest
from datetime import datetime, timezone
from pathlib import Path

from site_i18n import JS, visible_price_context
from tools.deal_availability import publication_deadline
from tools.deal_prices import validated_price_options


class ConditionalOfferExpiry(unittest.TestCase):
    def test_paste_coupon_expires_without_expiring_annual_plan(self):
        with Path('data/deals_en.json').open() as stream:
            deal = next(d for d in json.load(stream)['feed']
                        if d['id'] == 'paste-annual-first-year-bf2026')
        before = datetime(2026, 12, 2, 11, 59, 59, tzinfo=timezone.utc)
        at = datetime(2026, 12, 2, 12, tzinfo=timezone.utc)
        self.assertIsNone(publication_deadline(deal))
        self.assertEqual(len(validated_price_options(deal)), 1)
        for lang in ('en', 'ko', 'zh', 'ja', 'es', 'fr'):
            with self.subTest(lang=lang):
                active = visible_price_context(deal, lang, now=before)
                expired = visible_price_context(deal, lang, now=at)
                self.assertIn('USD 14.99', active)
                self.assertIn('data-option-expires-at="2026-12-02T12:00:00+00:00"', active)
                self.assertNotIn('USD 14.99', expired)
                self.assertNotIn('class="conditional-options"', expired)
                self.assertIn('class="price-status"', expired)

    @unittest.skipUnless(shutil.which('node'), 'Node unavailable')
    def test_browser_removes_only_expired_options_and_updates_count(self):
        function = JS.split('function expireConditionalOptions() {', 1)[1]
        function = function.split('\nexpireConditionalOptions();', 1)[0]
        script = 'function expireConditionalOptions() {' + function + """
const assert = require('node:assert/strict');
const badge = {};
const options = [
  {dataset:{optionExpiresAt:'2026-12-02T12:00:00Z'}, remove(){options.shift()}},
  {dataset:{optionExpiresAt:'2026-12-03T12:00:00Z'}, remove(){options.shift()}}
];
const details = {querySelectorAll(){return options.slice()},querySelector(){return badge}};
const document = {querySelectorAll(){return [details]}};
Date.now = () => Date.parse('2026-12-02T12:00:00Z');
expireConditionalOptions();
assert.equal(badge.textContent, 1);
assert.equal(details.hidden, false);
Date.now = () => Date.parse('2026-12-03T12:00:00Z');
expireConditionalOptions();
assert.equal(badge.textContent, 0);
assert.equal(details.hidden, true);
"""
        subprocess.run(['node', '-e', script], check=True, capture_output=True)
