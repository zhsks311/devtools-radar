import copy
import json
import re
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from site_i18n import LANGS, catalogue


class CataloguePriceOrderTest(unittest.TestCase):
    def test_recent_exact_observations_lead_in_every_language(self):
        now = datetime(2026, 12, 7, 7, tzinfo=timezone.utc)
        template = next(d for d in json.loads(Path('data/deals_en.json').read_text())['feed']
                        if d['id'] == 'deskrest-1-mac-lifetime')

        def offer(identifier, age):
            deal = copy.deepcopy(template)
            deal['id'] = identifier
            deal['price_review']['review_completed_at'] = (now - timedelta(hours=age)).isoformat()
            return deal

        old = offer('old', 25)
        recent = offer('recent', 3)
        newest = offer('newest', 1)
        failed = offer('failed', 0)
        failed.setdefault('latest_offer_check', {})['status'] = 'unverified_current'
        future = offer('future', -1)
        deals = [old, failed, recent, future, newest]
        for lang in LANGS:
            with self.subTest(lang=lang):
                page = catalogue(lang, deals, {}, now=now)
                active = page.split('id="active-products">', 1)[1].split('<details class="discovery-section">', 1)[0]
                self.assertEqual(re.findall(r'<article[^>]+data-id="([^"]+)"', active),
                                 ['newest', 'recent', 'old', 'failed', 'future'])
