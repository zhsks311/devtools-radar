import json
import unittest
from pathlib import Path
from tools.product_links import direct_product_url, publishable_link
from tools.deal_countries import confirmed_countries, target_countries

class NintendoOfferTest(unittest.TestCase):
    def test_exact_digital_sku_only(self):
        self.assertTrue(direct_product_url('https://store.nintendo.co.kr/70010000042188'))
        for path in ('/','/sale','/70010000042189','/70010000042188?q=test'):
            self.assertFalse(direct_product_url('https://store.nintendo.co.kr'+path))

    def test_offer_price_and_country(self):
        rows=json.loads(Path('data/deals.json').read_text())['feed']
        deal=next(d for d in rows if d['id']=='digimon-survive-nintendo-kr')
        self.assertTrue(publishable_link(deal))
        self.assertEqual((deal['price'],deal['currency'],deal['expires_at']),(5990,'KRW','2026-12-13T14:59:00Z'))
        self.assertEqual(deal['price_review']['seller_reference']['reference_price'],59800)
        self.assertEqual(target_countries(deal),('KR',))
        self.assertEqual(confirmed_countries(deal),())
        self.assertTrue(Path(deal['image']['path'].lstrip('/')).is_file())
