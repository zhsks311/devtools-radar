import copy,json,unittest
from pathlib import Path
from datetime import datetime,timezone,timedelta
from tools.deal_prices import current_price_state,validated_price_options,validate_deal_prices
from site_i18n import visible_price_context
class PriceCurrentness(unittest.TestCase):
 def setUp(self):
  self.d=copy.deepcopy(next(x for x in json.loads(Path('data/deals.json').read_text())['feed'] if x['id']=='deal-ugreen-100w-gan'))
  self.now=datetime.now(timezone.utc)
  self.d['price_review']['review_completed_at']=self.now.isoformat()
  for item in self.d['price_options']: item['checked_at']=self.now.isoformat()
 def test_age_is_not_just_date_presence(self):
  self.assertEqual(current_price_state(self.d),'observed')
  self.d['price_review']['review_completed_at']=(self.now-timedelta(hours=25)).isoformat()
  self.assertEqual(current_price_state(self.d),'historical')
 def test_failed_new_check_blocks_old_success(self):
  self.d['latest_offer_check']['status']='unverified_current'
  self.assertEqual(current_price_state(self.d),'unverified')
 def test_price_currency_variant_source_match(self):
  for field,value in [('price',60900),('currency','USD')]:
   d=copy.deepcopy(self.d);d[field]=value
   self.assertEqual(current_price_state(d),'unverified')
  for field,value in [('variant','U-45417 · 160W'),('variant',''),('product_id','wrong'),('source_url','https://example.com'),('checked_at','9999-01-01T00:00:00Z'),('conditions',{})]:
   d=copy.deepcopy(self.d);d['price_options'][0][field]=value
   self.assertEqual(len(validated_price_options(d)),1)
   self.assertTrue(validate_deal_prices([d]))
 def test_exact_price_not_recomputed(self):
  self.assertEqual([x['price'] for x in validated_price_options(self.d)],[61850,59850])
  self.assertEqual(self.d['price'],65100)
 def test_six_languages_keep_conditions_in_labeled_disclosure(self):
  for lang in ('ko','en','zh','ja','es','fr'):
   html=visible_price_context(self.d,lang)
   self.assertIn('61,850',html);self.assertIn('59,850',html)
   self.assertIn('U-25093',html);self.assertIn('datetime=',html)
   self.assertIn('<details class="conditional-options">',html)
   self.assertIn('option-conditions',html)
 def test_old_coupon_does_not_inherit_fresh_base_observation(self):
  self.d['price_options'][0]['checked_at']=(self.now-timedelta(hours=25)).isoformat()
  text=visible_price_context(self.d,'en')
  self.assertIn('Historical price · not current',text)
 def test_fractional_coupon_is_not_rounded(self):
  self.d['currency']='USD'
  for item in self.d['price_options']: item['currency']='USD';item['price']='29.99'
  self.assertIn('USD 29.99',visible_price_context(self.d,'en'))
 def test_expiry_script_removes_savings_and_legacy_gate(self):
  import site_i18n,build
  self.assertIn("querySelectorAll('.current-savings, .current-shipping-summary')",site_i18n.JS)
  self.d['price_review']['review_completed_at']=(self.now-timedelta(hours=25)).isoformat()
  self.assertNotIn('<s>',build._deal_card(self.d))
 def test_browser_expiry_executes(self):
  import subprocess,shutil,site_i18n
  if not shutil.which('node'): self.skipTest('node unavailable')
  function=site_i18n.JS.split('function expireObservedPrices() {',1)[1].split('\nexpireObservedPrices();',1)[0]
  script='function expireObservedPrices() {'+function+'''
const assert = require('node:assert/strict');
const claim = {hidden:false};
const node = {dataset:{priceState:'observed',observedAt:'2026-11-15T00:00:00Z',staleLabel:'historical'},textContent:'fresh',closest(selector){if(selector!=="article")return null;return {querySelectorAll(){return [claim]}}}};
const document = {querySelectorAll(){return [node]}};
Date.now = () => Date.parse('2026-11-16T00:00:01Z');
expireObservedPrices();
assert.equal(node.dataset.priceState,'historical');
assert.equal(node.textContent,'historical');
assert.equal(claim.hidden,true);
'''
  subprocess.run(['node','-e',script],check=True,capture_output=True)

 def test_coupon_status_and_hard_expiry_do_not_hide_current_base_claims(self):
  import shutil,subprocess,site_i18n
  if not shutil.which('node'): self.skipTest('node unavailable')
  names=('expireObservedPrices','expireConditionalOptions')
  functions='\n'.join('function '+name+'() {'+site_i18n.JS.split('function '+name+'() {',1)[1].split('\n'+name+'();',1)[0] for name in names)
  harness=r'''
const assert = require('node:assert/strict');
const now = Date.parse('2026-12-14T01:00:00Z');
Date.now = () => now;
const timestamp = h => new Date(now - h * 3600000).toISOString();
function run(baseAge, optionAge, deadlineOffset, hideClaims, baseState, couponState) {
  const claims = [{hidden:false}, {hidden:false}];
  const cta = {hidden:false};
  const badge = {};
  const article = {querySelectorAll(s) {
    assert.equal(s, '.current-savings, .current-shipping-summary');
    return claims;
  }};
  let option;
  const status = (age, conditional) => ({
    dataset:{observedAt: age === null ? 'bad' : timestamp(age),priceState:'observed',staleLabel:'Historical'},
    textContent:'Current',
    closest(s) { return s === 'article' ? article : s === '.conditional-option' && conditional ? option : null; },
  });
  const base = status(baseAge,false);
  const coupon = status(optionAge,true);
  option = {dataset:{optionExpiresAt:new Date(now + deadlineOffset).toISOString()},removed:false,remove(){this.removed=true;}};
  const details = {hidden:false,querySelectorAll(){return option.removed ? [] : [option];},querySelector(){return badge;}};
  global.document = {querySelectorAll(s) {
    if (s === '.conditional-options') return [details];
    return [base,...(option.removed ? [] : [coupon])].filter(n => n.dataset.priceState === 'observed');
  }};
  expireConditionalOptions();
  expireObservedPrices();
  assert.equal(base.dataset.priceState,baseState);
  assert.equal(option.removed,deadlineOffset <= 0);
  assert.equal(details.hidden,option.removed);
  assert.equal(badge.textContent,option.removed ? 0 : 1);
  if (!option.removed) {
    assert.equal(coupon.dataset.priceState,couponState);
    assert.equal(coupon.textContent,couponState === 'historical' ? 'Historical' : 'Current');
  }
  assert.deepEqual(claims.map(c=>c.hidden),[hideClaims,hideClaims]);
  assert.equal(cta.hidden,false);
}
run(1,25,3600000,false,'observed','historical');
run(25,1,3600000,true,'historical','observed');
run(1,1,0,false,'observed',null);
run(1,null,3600000,false,'observed','historical');
run(24,24,3600000,false,'observed','observed');
'''
  result=subprocess.run(['node','-e',functions+harness],capture_output=True,text=True)
  self.assertEqual(result.returncode,0,result.stderr)
