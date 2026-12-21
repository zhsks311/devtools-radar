import json,re,unittest
from pathlib import Path
import site_i18n
from tools.product_links import publishable_link
from tools.deal_candidates import candidate_cards,load_candidates
class EveryProductVisualTest(unittest.TestCase):
 def test_all_catalogue_records_have_safe_purpose_and_visuals_in_six_languages(self):
  rows=sum([json.loads(Path('data/'+f).read_text())['feed'] for f in ['deals.json','deals_en.json']],[])
  tr=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   for d in rows:
    field='summary' if publishable_link(d) else 'purpose'
    self.assertTrue(tr[d['id']][lang].get(field), (lang,d['id']))
    card=site_i18n.catalogue(lang,[d],tr)
    self.assertTrue('<svg' in card or '<img' in card,(lang,d['id']))
    self.assertNotIn('<pre',card)
   for card in candidate_cards(lang):
    self.assertIn('<svg',card); self.assertRegex(card,r'class="product-summary">[^<]+</p>')
  self.assertEqual(len(rows)+len(load_candidates()),126)

 def test_steam_kr_deep_rock_uses_verified_base_game_price_and_media(self):
  rows=json.loads(Path('data/deals.json').read_text())['feed']
  d=next(x for x in rows if x['id']=='deep-rock-galactic-steam-kr')
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['price'],9600)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],32000)
  self.assertEqual(d['campaign_end_date'],'2026-12-17')
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],[])
  tr=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   page=site_i18n.catalogue(lang,[d],tr)
   self.assertIn('/assets/deals/deep-rock-galactic-press.webp',page)

 def test_queens_domain_steam_kr_same_sku_and_language_warning(self):
  from datetime import datetime,timezone
  d=next(x for x in json.loads(Path('data/deals.json').read_text())['feed'] if x['id']=='queens-domain-steam-kr')
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['price'],18000)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],22500)
  self.assertEqual(d['campaign_end_date'],'2026-12-17')
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],[])
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  before_expiry=datetime(2026,12,18,11,59,59,tzinfo=timezone.utc)
  for lang in site_i18n.LANGS:
   page=site_i18n.catalogue(lang,[d],loc,now=before_expiry)
   self.assertIn('/assets/deals/queens-domain-press.webp',page)
  self.assertIn('한국어는 지원하지 않아요',site_i18n.catalogue('ko',[d],loc,now=before_expiry))
  ended=site_i18n.catalogue('ko',[d],loc,now=datetime(2026,12,18,12,tzinfo=timezone.utc))
  card=ended.split(f'id="product-{d["id"]}"',1)[1].split('</article>',1)[0]
  self.assertIn('data-offer-expired="true"',card)
  self.assertNotIn(d['link']['url'],card)
  self.assertNotIn('18,000',card)

 def test_logitech_mx_brio_expired_offer_stays_out_of_all_active_catalogs(self):
  from tools.product_links import direct_product_url
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='logitech-mx-brio-black-us-bh')
  self.assertFalse(publishable_link(d))
  self.assertIn('960_001558',d['link']['url'])
  self.assertTrue(direct_product_url(d['link']['url']))
  self.assertFalse(direct_product_url(d['link']['url']+'/accessories'))
  self.assertEqual(d['price_review']['price_status'],'historical_only')
  self.assertEqual((d['price'],d['price_review']['seller_reference']['reference_price']),(169.99,199.99))
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   page=site_i18n.catalogue(lang,[d],loc)
   self.assertIn(d['image']['path'],page)
   card=page.split(f'id="product-{d["id"]}"',1)[1].split('</article>',1)[0]
   self.assertIn('data-offer-expired="true"',card)
   self.assertNotIn(d['link']['url'],card)
   self.assertNotIn('169.99',card)

 def test_sennheiser_two_person_offer_uses_matching_product_and_reference(self):
  from tools.product_links import direct_product_url
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='sennheiser-profile-wireless-2-channel-us-bh')
  self.assertTrue(publishable_link(d))
  self.assertEqual((d['price'],d['price_review']['seller_reference']['reference_price']),(199.99,329.99))
  self.assertFalse(direct_product_url(d['link']['url']+'/accessories'))
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   card=site_i18n.catalogue(lang,[d],loc)
   self.assertIn(d['image']['path'],card)
   self.assertIn(d['link']['url'],card)

 def test_mke_600_is_standalone_and_uses_us_seller_reference(self):
  from tools.product_links import direct_product_url
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='sennheiser-mke-600-us-bh')
  self.assertTrue(publishable_link(d))
  self.assertFalse(direct_product_url(d['link']['url']+'/accessories'))
  review=d['price_review']
  reference=review['seller_reference']
  self.assertEqual(d['price'],review['verified_price'])
  self.assertEqual(d['price'],d['latest_offer_check']['price'])
  self.assertEqual(d['price'],reference['current_price'])
  self.assertGreater(reference['reference_price'],d['price'])
  self.assertEqual(reference['source_url'],d['link']['url'])
  self.assertEqual(reference['variant'],d['price_variant'])
  self.assertEqual(reference['current_checked_at'],review['review_completed_at'])
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   card=site_i18n.catalogue(lang,[d],loc)
   self.assertIn(d['image']['path'],card)
   self.assertIn(d['link']['url'],card)

 def test_scarlett_2i2_exact_us_offer_and_product_photo(self):
  from tools.product_links import direct_product_url
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='focusrite-scarlett-2i2-4th-gen-us-bh')
  self.assertFalse(publishable_link(d))
  self.assertEqual(d["availability_review"]["status"], "expired")
  self.assertEqual(d["latest_offer_check"]["price"], 224.99)
  self.assertNotIn("seller_price_reference", d.get("latest_offer_check",{}))
  self.assertFalse(direct_product_url('https://www.bhphotovideo.com/c/product/1823536-REG/focusrite_scarlett_2i2_usb_c_audio.html'))
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  self.assertEqual(d['price'],189.99)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],224.99)
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   card=site_i18n.catalogue(lang,[d],loc)
   self.assertIn('/assets/deals/focusrite-scarlett-2i2-4th-gen.webp',card)
   self.assertIn('data-offer-expired="true"',card)
   self.assertNotIn('USD 189.99',card)
   self.assertNotIn(d['link']['url'],card)

 def test_yeti_blackout_product_photo_and_exact_price(self):
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='blue-yeti-blackout-us-bh')
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['image']['license'],'CC0 1.0')
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  self.assertEqual(d['price'],109.99)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],139.99)
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn('/assets/deals/blue-yeti-blackout-commons.webp',site_i18n.catalogue(lang,[d],loc))

 def test_g515_kakao_base_price_and_limited_payment_price_are_distinct(self):
  from tools.product_links import direct_product_url
  from tools.deal_prices import validated_price_options
  d=next(x for x in json.loads(Path('data/deals.json').read_text())['feed'] if x['id']=='logitech-g515-lightspeed-kr-kakao')
  self.assertTrue(publishable_link(d))
  self.assertFalse(direct_product_url('https://gift.kakao.com/product/10211619'))
  self.assertEqual(d['price'],99000)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],199000)
  self.assertEqual([x['price'] for x in validated_price_options(d)],[88000])
  self.assertEqual(d['image']['license'],'CC BY-SA 4.0')
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))

 def test_mdr_7506_exact_new_us_offer_and_licensed_photo(self):
  from tools.product_links import direct_product_url
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='sony-mdr-7506-us-bh')
  self.assertTrue(publishable_link(d))
  self.assertFalse(direct_product_url('https://www.bhphotovideo.com/c/used/49510'))
  self.assertEqual(d['price'],98)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],113)
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US','KR'])
  self.assertEqual(d['image']['license'],'CC BY-SA 4.0')
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))

 def test_cp1500_white_exact_offer_and_licensed_photo(self):
  from tools.product_links import direct_product_url
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='canon-selphy-cp1500-white-us-bh')
  self.assertTrue(publishable_link(d))
  self.assertFalse(direct_product_url('https://www.bhphotovideo.com/c/product/1728026-REG/canon_5539c001_selphy_cp1500_compact_photo.html'))
  self.assertEqual(d['price'],159)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],179)
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  self.assertEqual(d['image']['license'],'CC BY-SA 4.0')
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))

 def test_jbl_clip_5_black_exact_offer_and_licensed_photo(self):
  from tools.product_links import direct_product_url
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='jbl-clip-5-black-us-bh')
  self.assertTrue(publishable_link(d))
  self.assertFalse(direct_product_url('https://www.bhphotovideo.com/c/product/1808902-REG/jbl_jblclip5bluam_clip_5_portable_waterproof.html'))
  self.assertEqual(d['price'],49.95)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],79.95)
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  self.assertEqual(d['image']['license'],'CC BY-SA 4.0')
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))

 def test_g305_black_seller_comparison_and_shipping_threshold(self):
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='logitech-g305-lightspeed-black-us-bh')
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['price'],29.99)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],49.99)
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  self.assertEqual(d['image']['license'],'CC BY-SA 4.0')
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn('$49',loc[d['id']][lang]['shipping_summary'].replace('49 $','$49'))
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))

 def test_k240_studio_matches_reference_and_public_usa_delivery(self):
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='akg-k240-studio-us-bh')
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['price'],49)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],89)
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  self.assertEqual(d['image']['license'],'CC BY-SA 4.0')
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn('2058X00130',loc[d['id']][lang]['conditions'])
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))

 def test_g502_hero_matches_reference_and_public_usa_delivery(self):
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='logitech-g502-hero-black-us-bh')
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['price'],39.99)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],69.99)
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  self.assertEqual(d['image']['license'],'CC BY-SA 4.0')
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn('910-005469',loc[d['id']][lang]['conditions'])
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))

 def test_fardel_uses_us_lifetime_iap_and_official_screenshot(self):
  from datetime import datetime, timezone
  from tools.deal_availability import publication_deadline
  from tools.deal_prices import seller_price_reference
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='fardel-pro-lifetime-us-app-store')
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['price'],39.99)
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  self.assertIsNone(seller_price_reference(d,now=datetime(2026,12,8,5,tzinfo=timezone.utc)))
  self.assertEqual(publication_deadline(d),datetime(2027,1,2,12,tzinfo=timezone.utc))
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))
   self.assertIn('billing-unit',site_i18n.billing_label(d,lang))

 def test_wacom_medium_official_press_photo_and_matched_terms(self):
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='wacom-intuos-pro-medium-2025-us-bh')
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['price'],299.95)
  self.assertEqual(d['price_review']['seller_reference']['reference_price'],379.95)
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  self.assertEqual(d['image']['kind'],'official_product_photo')
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn('PTK670K0A',loc[d['id']][lang]['conditions'])
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))

 def test_sestava_launch_price_is_not_a_former_price(self):
  from datetime import datetime, timezone
  from tools.deal_availability import publication_deadline
  from tools.deal_prices import seller_price_reference
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='sestava-pro-launch-us-app-store')
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['price'],5.99)
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  self.assertIsNone(seller_price_reference(d,now=datetime(2026,12,8,10,tzinfo=timezone.utc)))
  self.assertEqual(publication_deadline(d),datetime(2027,1,1,12,tzinfo=timezone.utc))
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))
   self.assertIn('billing-unit',site_i18n.billing_label(d,lang))

 def test_markko_launch_price_has_no_us_comparison(self):
  from datetime import datetime, timezone
  from tools.deal_availability import publication_deadline
  from tools.deal_prices import seller_price_reference
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='markko-pro-launch-us-app-store')
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['price'],11.99)
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['US'])
  self.assertIsNone(seller_price_reference(d,now=datetime(2026,12,8,12,tzinfo=timezone.utc)))
  self.assertEqual(publication_deadline(d),datetime(2027,2,1,12,tzinfo=timezone.utc))
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))
   self.assertIn('billing-unit',site_i18n.billing_label(d,lang))

 def test_launchultra_korean_order_summary_is_not_a_paid_order(self):
  from datetime import datetime, timezone
  from tools.deal_prices import seller_price_reference
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='launchultra-launch-kr-paddle')
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['KR'])
  self.assertEqual(d['price'],5)
  self.assertFalse(d['price_review']['billing']['checkout_verified'])
  self.assertIsNone(seller_price_reference(d,now=datetime(2026,12,8,12,tzinfo=timezone.utc)))
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   self.assertIn(d['image']['path'],site_i18n.catalogue(lang,[d],loc))
   self.assertIn('billing-unit',site_i18n.billing_label(d,lang))

 def test_dropzone_kr_coupon_is_not_the_base_price(self):
  from datetime import datetime, timezone
  from tools.deal_prices import seller_price_reference, validated_price_options
  d=next(x for x in json.loads(Path('data/deals_en.json').read_text())['feed'] if x['id']=='dropzone-5-pro-lifetime-kr-paddle')
  now=datetime(2026,12,9,16,6,tzinfo=timezone.utc)
  self.assertTrue(publishable_link(d))
  self.assertEqual(d['purchase_eligibility']['countries_confirmed'],['KR'])
  self.assertEqual(d['price'],47093)
  self.assertEqual(validated_price_options(d)[0]['price'],32965)
  self.assertIsNone(seller_price_reference(d,now=now))
  loc=json.loads(Path('data/deal_localizations.json').read_text())
  for lang in site_i18n.LANGS:
   html=site_i18n.catalogue(lang,[d],loc,now=now)
   self.assertIn(d['image']['path'],html)
   self.assertIn('BLACKFRIDAY',html)
