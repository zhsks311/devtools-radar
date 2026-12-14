"""Fail-closed publication gate. URL shape is not proof of product identity/stock.
A reviewer must record the final seller URL, exact product/variant match and dated
source evidence. HTTP 200 alone, a search hit or a blocked request is insufficient.
"""
import re
from urllib.parse import urlsplit, parse_qs, unquote
from tools.validate_data import is_safe_url
from tools.evidence_dates import observed_timestamp
from tools.affiliate_links import ALIEXPRESS_PRODUCT_HOSTS, aliexpress_product_url, validate_affiliate_link

DETAIL_ROUTES = {
    'pasteapp.io': r'/black-friday-2026/?',  # Reviewed website Annual campaign only.
    'deskrest.com': r'/pricing/?',  # Reviewed single-product DeskRest pricing, exact 1 Mac plan.
    'www.playshop.co.kr': r'/product/ps5-엑세스-컨트롤러/131/category/176/display/1/?',  # PlayShop exact reviewed Access controller SKU.
    'estore.wacom.kr': r'/ko-kr/pen-tablet/wacom-intuos/wacom-intuos-small-without-bluetooth-black-ctl-4100-k0-cx\.html',  # Reviewed exact new wired black SKU.
    'store-usa.arduino.cc': r'/products/uno-r4-minima/?',  # Reviewed US exact SKU ABX00080.
    'protonvpn.com': r'/black-friday/?', # Exact VPN Plus annual offer reviewed separately.
    'tablepro.app': r'/pricing/?', # Reviewed Pro one-time tier of this single product.
    'koofr.eu': r'/black-friday/?', # Official single-service offer; 1 TB annual tier reviewed explicitly.
    'store.insta360.com': r'/kr/product/(?:x5|ace-pro-2|go-ultra|link-2-pro|go-3s|ace-pro)/?', # Exact reviewed standard bundle.
    'ulysses.app': r'/howiwrite/?', # Reviewed exact product/campaign; account eligibility remains unverified.
    'actionclip.app': r'/', # Reviewed single-product page; Individual 1 Mac plan.
    'www.plerdy.com': r'/black-friday/?',
    'join.elevenlabs.io': r'/bfcm/?',  # Exact reviewed Creator annual offer with explicit account eligibility.
    'www.drbuho.com': r'/buhobarx/?',  # Reviewed exact Mac app, never the multi-product sale page.
    'apps.apple.com': r'/[a-z]{2}/app/[a-z0-9-]+/id[0-9]+/?', # Exact App Store app ID; reviewed IAP tier separately.
    'www.chronoid.app': r'/pricing/?',  # Exact reviewed Lifetime offer on single-product pricing page.
    'store.steampowered.com': r'/app/(?:[0-9]+|367520/hollow_knight)/?',  # Individual game, never Steam search/category.
    'store.nintendo.co.kr': r'/70010000042188/?',  # Reviewed Korean Switch digital base-game SKU.
    'www.hostinger.com': r'/web-hosting/?',  # Reviewed Premium tier and 48-month term; no generic campaign/search.
    'www.adobe.com': r'/kr/creativecloud\.html',  # Exact Creative Cloud suite product, not general plans/search.
    'proton.me': r'/(?:mail|drive|pass)/black-friday/?',  # Product-specific official offers; exact tier reviewed separately.
    'keyboardstack.com': r'/',  # Reviewed single-product official page, not a catalogue.
    'appsumo.com': r'/products/[a-z0-9][a-z0-9-]+/?',
    'www.coupang.com': r'/vp/products/\d+/?',
    'www.stacksocial.com': r'/sales/[a-z0-9][a-z0-9-]+/?',
    'trailsift.com': r'/buy/?',  # Official single-product TrailSift Pro order page.
    'store.dji.com': r'/(?:[a-z]{2}/)?product/[a-z0-9][a-z0-9-]+/?',
    'item.lenovo.com.cn': r'/product/\d+\.html',
    'www.ebgames.com.au': r'/product/[^/]+/\d+-[^/]+/?',
}
DETAIL_ROUTES.update({host: r'/item/\d+\.html' for host in ALIEXPRESS_PRODUCT_HOSTS})

def direct_product_url(url):
    if not is_safe_url(url): return False
    u = urlsplit(url)
    try:
        if u.scheme != 'https' or u.port not in (None, 443): return False
    except ValueError: return False
    path = unquote(u.path).lower()
    query_values = {}
    for key, values in parse_qs(u.query, keep_blank_values=True).items():
        query_values.setdefault(key.lower(), []).extend(values)
    query = set(query_values)
    if query & {'q','query','keyword','keywords','search','searchtext','searchquery','redirect','url','target'}: return False
    if u.hostname == 'gift.kakao.com':
        return path == '/product/10211618' and not query and not u.fragment
    if u.hostname == 'www.compuzone.co.kr':
        # Reviewed C920 and Sony MDR-7506 detail IDs, not search or promo links.
        return (path == '/product/product_detail.htm' and query_values in
                ({'productno': ['520160']}, {'productno': ['858996']}) and not u.fragment)
    if u.hostname == 'www.mailerlite.com':
        # Reviewed Power plan on the official campaign, not a generic pricing or signup page.
        return url == 'https://www.mailerlite.com/black-friday-deal'
    if u.hostname == 'aptonic.com':
        # Single product homepage; its exact Pro purchase modal was verified.
        return url == 'https://aptonic.com/'
    if u.hostname == 'apps.apple.com' and path == '/kr/app/kounts-디데이-카운트다운-위젯/id6745823863':
        return True
    if u.hostname == 'lo.cafe':
        return url == 'https://lo.cafe/notchnook/'
    if u.hostname == 'launchultra.app':
        # Single app; exact official pricing section tested for the two-Mac license.
        return url == 'https://launchultra.app/ko/#pricing'
    if u.hostname == 'new.dropshare.app':
        # Reviewed exact macOS product pricing section, not generic home.
        return url == 'https://new.dropshare.app/#pricing'
    if u.hostname in ('directg.net', 'www.directg.net'):
        values = query_values.get('product_id', [])
        return path == '/game/game_view.html' and len(values) == 1 and bool(re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', values[0]))
    if u.hostname == 'trip.coupang.com':
        return (bool(re.fullmatch(r'/m/tp/products/[0-9]+/?', path)) and
                all(len(query_values.get(k, [])) == 1 and bool(re.fullmatch(r'[0-9]+', query_values[k][0]))
                    for k in ('vendoritemid', 'itemid')))
    if u.hostname in ALIEXPRESS_PRODUCT_HOSTS: return aliexpress_product_url(url)
    # These sellers identify a product in the query, never accept the generic page.
    query_routes = {'item.gmarket.co.kr': ('/item', 'goodscode'),
                    'artmu.co.kr': ('/product/detail.html', 'product_no')}
    if u.hostname == 'kream.co.kr':
        return path == '/products/558472' and not query and not u.fragment
    if u.hostname == 'www.bhphotovideo.com':
        return path in {
            '/c/product/1858480-reg/dji_cp_rn_00000433_01_mic_mini_2_person_compact.html',
            '/c/product/1913591-reg/dji_cp_os_00000461_01_osmo_nano_standard_combo.html',
            '/c/product/1846367-reg/insta360_cinsabnb_link_2_4k_ai.html',
            '/c/product/1875527-reg/wacom_ptk670k0a_intuos_pro_creative_pen.html',
            '/c/product/1442781-reg/logitech_910005469_g502_hero_gaming_mouse.html',
            '/c/product/720488-reg/akg_2058z00130_k_240_studio_professional.html',
            '/c/product/1418029-reg/logitech_910_005280_g305_lightspeed_wireless_mouse.html',
            '/c/product/1808901-reg/jbl_jblclip5blkam_clip_5_portable_waterproof.html',
            '/c/product/1728027-reg/canon_5540c002_selphy_cp1500_compact_photo.html',
            '/c/product/49510-reg/sony_mdr_7506_mdr_7506_headphone.html',
            '/c/product/1832561-reg/insta360_cinsaata_go3s13_go_3s_standard_editionmidnight.html',
            '/c/product/1778213-reg/focusrite_scarlett_2i2_4g_scarlett_2i2_usb_c_audio.html',
            '/c/product/1835811-reg/logitech_960_001558_mx_brio_4k_webcam.html',
            '/c/product/1857845-reg/sennheiser_700266_profile_2_person_clip_on_wireless.html',
            '/c/product/878340-reg/sennheiser_mke_600_shotgun.html',
            '/c/product/1822732-reg/zhiyun_c040047am1_molus_b300_300w_cob.html',
            '/c/product/1103930-reg/blue_836213002070_yeti_usb_microphone_black.html',
        } and not query and not u.fragment
    if u.hostname == 'www.logitech-gamingstore.com':
        # Exact reviewed G304 product ID, never the catalogue, campaign, or search route.
        return path == '/shop/list/item/index' and query_values == {'no': ['20']} and not u.fragment
    if u.hostname in query_routes:
        route, key = query_routes[u.hostname]
        values = query_values.get(key, [])
        return path == route and len(values) == 1 and bool(re.fullmatch(r'[0-9]+', values[0]))
    pattern = DETAIL_ROUTES.get(u.hostname)
    return bool(pattern and re.fullmatch(pattern, path))

def publishable_link(deal):
    from tools.deal_availability import blocks_publication
    if blocks_publication(deal): return False
    link = deal.get('link') or {}
    evidence = deal.get('link_review') or {}
    if observed_timestamp(evidence.get('checked_at')) is None: return False
    return (direct_product_url(link.get('url')) and evidence.get('status') == 'verified_detail'
            and evidence.get('url') == link.get('url') and evidence.get('product_match') is True
            and isinstance(evidence.get('evidence'), str) and bool(evidence['evidence'].strip()))

def validate_deal_links(feeds):
    errors = []
    for d in feeds:
        errors.extend(validate_affiliate_link(d, publishable_link(d)))
        review = d.get('link_review') or {}
        if review.get('status') == 'held':
            if not review.get('reason'): errors.append(f"{d.get('id')}: held link needs a reason")
        elif not publishable_link(d):
            errors.append(f"{d.get('id')}: product URL needs direct detail route and dated exact-product review; mark held if unverifiable")
    return errors
