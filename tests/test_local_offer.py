import datetime as dt
import json
from pathlib import Path
import unittest

import site_i18n

NOW=dt.datetime(2026,12,14,3,22,tzinfo=dt.timezone.utc)
SONY='sony-mdr-7506-us-bh'
DJI='dji-osmo-nano-64gb-us-bh'


class LocalOfferTests(unittest.TestCase):
 def setUp(self):
  self.rows={r['id']:r for r in json.loads(Path('data/deals_en.json').read_text())['feed']}
  self.translations=json.loads(Path('data/deal_localizations.json').read_text())

 def test_local_offer_preserves_original_price_and_shows_exact_local_link(self):
  for key,price,route in ((SONY,'128,000','ProductNo=858996'),(DJI,'389,000','vid=198471')):
   for lang in site_i18n.LANGS:
    with self.subTest(key=key,lang=lang):
     rendered=site_i18n.catalogue(lang,[self.rows[key]],self.translations,now=NOW)
     self.assertIn('class="meta local-offer"',rendered)
     self.assertIn('₩'+price,rendered)
     self.assertIn(route,rendered)
     self.assertIn(self.rows[key]['link']['url'],rendered)

 def test_expiry_is_independent_of_the_base_and_bad_evidence_fails_closed(self):
  record=self.rows[SONY]
  self.assertIn('local-offer',site_i18n.local_offer_html(record,'ko',now=NOW))
  self.assertEqual(site_i18n.local_offer_html(record,'ko',now=NOW+dt.timedelta(days=1)), '')
  for field,value in (('url','https://www.compuzone.co.kr/search/search.htm'),('exact_match',False),('checked_at','2026-12-15T03:22:00Z'),('price',True)):
   with self.subTest(field=field):
    bad={**record,'local_offer':{**record['local_offer'],field:value}}
    self.assertEqual(site_i18n.local_offer_html(bad,'ko',now=NOW),'')
  self.assertIn('.local-offer[data-local-observed-at]',site_i18n.catalogue('ko',[record],self.translations,now=NOW))
