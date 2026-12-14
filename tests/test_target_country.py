import json,unittest
from pathlib import Path
from tools.deal_countries import target_countries,confirmed_countries
from tools.product_links import publishable_link
from tests.test_deal_countries import FilterParser
import site_i18n
from tests.catalog_fixture_clock import CATALOG_AS_OF
class TargetCountryTest(unittest.TestCase):
 def test_domestic_audience_keeps_delivery_evidence_separate(self):
  rows=json.loads(Path('data/deals.json').read_text())['feed']
  self.assertEqual(sum('KR' in target_countries(x) for x in rows),51)
  self.assertEqual(sum(publishable_link(x) and 'KR' in target_countries(x) for x in rows),33)
  self.assertEqual(sum('KR' in confirmed_countries(x) for x in rows),24)
  for lang in site_i18n.LANGS:
   p=FilterParser();p.feed(site_i18n.catalogue(lang,rows,{},now=CATALOG_AS_OF))
   self.assertEqual(sum(x['countries']=='KR' for x in p.cards),30)
   self.assertEqual(sum(x['countries']=='KR' for x in p.archived),18)
   for c in p.cards:
    if '100w' in c['id']:self.assertEqual(c['category'],'hardware')
 def test_community_inference_and_import_exception(self):
  d={'source':{'url':'https://www.ppomppu.co.kr/zboard/view.php?id=ppomppu&no=123'}}
  self.assertEqual(target_countries(d),('KR',));self.assertEqual(confirmed_countries(d),())
  d['country_targeting']={'fulfilment':'overseas_only'};self.assertEqual(target_countries(d),())
  d['country_targeting']['fulfilment']='cross_border_to_korea';self.assertEqual(target_countries(d),('KR',))
  for url in ['https://ppomppu.co.kr.evil.test/a','https://www.ozbargain.com.au/node/123']:
   d['source']['url']=url;self.assertEqual(target_countries(d),())
  self.assertEqual(target_countries({'region':'kr','currency':'KRW'}),())
 def test_software_audience_is_not_reseller_activation(self):
  rows=json.loads(Path('data/deals_en.json').read_text())['feed']
  d=next(x for x in rows if x['id']=='de0f62d0487f')
  self.assertEqual(target_countries(d),('KR',));self.assertEqual(confirmed_countries(d),())
  self.assertEqual(sum('KR' in target_countries(x) for x in rows if x.get('category') in {'software','cloud'}),7)
  launch=next(x for x in rows if x['id']=='launchultra-launch-kr-paddle')
  self.assertEqual(confirmed_countries(launch),('KR',))

 def test_us_storefront_separate_from_korea_shipping_quote(self):
  deals={x['id']: x for x in json.loads(Path('data/deals_en.json').read_text())['feed']}
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for key, fee, total in (
   ('sony-mdr-7506-us-bh','16.26','114.26'),
   ('sennheiser-profile-wireless-2-channel-us-bh','33.11','233.10'),
   ('dji-osmo-nano-64gb-us-bh','34.10','383.10'),
  ):
   with self.subTest(key=key):
    self.assertEqual(deals[key]['storefront_country'],'US')
    self.assertEqual(confirmed_countries(deals[key]),('KR','US'))
    self.assertEqual(target_countries(deals[key]),('KR','US'))
    self.assertEqual(set(loc[key]),{'en','ko','zh','ja','es','fr'})
    for translation in loc[key].values():
     self.assertIn('$'+fee,translation['shipping_summary'])
     self.assertIn('$'+total,translation['shipping_summary'])
