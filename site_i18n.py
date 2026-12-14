from product_visuals import illustration, product_media
"""Shared six-language navigation and one market-aware deal catalogue."""
import html, json, re, datetime
from pathlib import Path
from tools.product_links import publishable_link, direct_product_url
from tools.deal_availability import publication_deadline
from tools.deal_candidates import candidate_cards
from tools.affiliate_links import verified_aliexpress_url
from tools.deal_prices import checked_price, official_srp_comparison, current_price_state, validated_price_options, number, seller_price_reference, PRICE_MAX_AGE_HOURS
from tools.evidence_dates import observed_timestamp
from tools.deal_countries import confirmed_countries, storefront_country, target_countries
from xml.sax.saxutils import escape
LANGS={'en':'English','ko':'한국어','zh':'中文','ja':'日本語','es':'Español','fr':'Français'}
FLAGS={'en':'🇺🇸','ko':'🇰🇷','zh':'🇨🇳','ja':'🇯🇵','es':'🇪🇸','fr':'🇫🇷'}
AFFILIATE_DISCLOSURE = {
 'en': 'Paid link: DevTeardown may earn a commission if you buy through this link.',
 'ko': '제휴 광고: 이 링크를 통해 구매하면 DevTeardown이 수수료를 받을 수 있습니다.',
 'zh': '推广链接：通过此链接购买，DevTeardown 可能获得佣金。',
 'ja': '広告リンク：このリンク経由で購入すると、DevTeardown が紹介料を受け取る場合があります。',
 'es': 'Enlace de afiliado: DevTeardown puede recibir una comisión si compras a través de este enlace.',
 'fr': 'Lien affilié : DevTeardown peut recevoir une commission si vous achetez via ce lien.',
}
OFFER_ENDED = {
 'en': 'This offer has ended.',
 'ko': '이 할인은 종료됐습니다.',
 'zh': '此优惠已结束。',
 'ja': 'このセールは終了しました。',
 'es': 'Esta oferta ha terminado.',
 'fr': 'Cette offre est terminée.',
}
LANGUAGE_LABEL={'en':'Language','ko':'언어 선택','zh':'选择语言','ja':'言語を選択','es':'Elegir idioma','fr':'Choisir la langue'}
PATHS={k:('/deals/' if k=='en' else f'/{k}/') for k in LANGS}
# Labels intentionally translate the interface, not the underlying evidence.
LABELS={
'en':['Deals','Tool comparisons','All deals, one place','Filter by market and category. Language does not determine shipping eligibility.','Market','Category','All','Korea','China storefront','Australia','Eligibility unverified','View product','Purchase conditions','Listed price; verify at checkout. Prices and stock can change.','Affiliate links may earn a commission. Check each product’s price review date; held records are shown separately.','No matching offers.','offers','Source record (original language)','Comparison articles are available in English.','Software','SaaS & cloud','Gaming','Hardware','Keyboards & mice','Laptops','Monitors & desks','After work','Food & snacks','Vouchers','Technology','Source'],
'ko':['딜','도구 비교','핫딜','국가와 카테고리로 골라보세요. 표시 언어와 배송 가능 국가는 별개입니다.','국가·판매 지역','카테고리','전체','한국','중국 판매처','호주','구매 가능 국가 미확인','상품 보기','구매 조건','기록된 표시가입니다. 결제 전 가격과 재고를 확인하세요.','제휴 링크로 수수료를 받을 수 있습니다. 상품별 가격 확인일을 확인하세요. 보류된 이전 기록은 별도로 표시합니다.','조건에 맞는 상품이 없습니다.','개 상품','출처 기록 (원문)','비교글 본문은 영어로 제공됩니다.','소프트웨어','SaaS · 클라우드','게임','하드웨어','키보드 · 마우스','노트북','모니터 · 책상','퇴근 후','먹거리','상품권','테크','출처'],
'zh':['优惠','工具比较','所有优惠，一处浏览','按市场和类别筛选。显示语言不代表可配送地区。','市场','类别','全部','韩国','中国商店','澳大利亚','购买地区未确认','查看商品','购买条件','记录价格；结账时请确认价格及库存。','推广链接可能产生佣金。请查看各商品的价格核对日期；暂缓发布的历史记录另行展示。','没有符合条件的商品。','项商品','来源记录（原文）','比较文章正文仅提供英文。','软件','SaaS 与云服务','游戏','硬件','键盘与鼠标','笔记本电脑','显示器与桌面','休闲','食品与零食','礼品券','科技','来源'],
'ja':['セール','ツール比較','すべてのセールを一か所で','販売地域とカテゴリで絞り込み。表示言語と配送可能地域は別です。','販売地域','カテゴリ','すべて','韓国','中国の販売店','オーストラリア','購入可能地域未確認','商品を見る','購入条件','記録された価格です。決済前に価格と在庫をご確認ください。','アフィリエイト収益を得る場合があります。商品ごとの価格確認日をご覧ください。保留中の過去の記録は別に表示します。','該当する商品がありません。','件','出典の記録（原文）','比較記事の本文は英語です。','ソフトウェア','SaaS・クラウド','ゲーム','ハードウェア','キーボード・マウス','ノートパソコン','モニター・デスク','余暇','食品・お菓子','商品券','テクノロジー','出典'],
'es':['Ofertas','Comparativas','Todas las ofertas en un lugar','Filtra por mercado y categoría. El idioma no determina la disponibilidad del envío.','Mercado','Categoría','Todas','Corea','Tienda de China','Australia','Disponibilidad no verificada','Ver producto','Condiciones de compra','Precio registrado; confirma el precio y las existencias al pagar.','Podemos recibir comisiones por enlaces afiliados. Consulta la fecha de revisión del precio de cada producto; los registros retenidos se muestran aparte.','No hay ofertas con estos filtros.','ofertas','Registro de la fuente (idioma original)','Los artículos comparativos están disponibles en inglés.','Software','SaaS y nube','Videojuegos','Hardware','Teclados y ratones','Portátiles','Monitores y escritorios','Ocio','Comida y aperitivos','Vales','Tecnología','Fuente'],
'fr':['Offres','Comparatifs','Toutes les offres au même endroit','Filtrez par marché et catégorie. La langue ne détermine pas les zones de livraison.','Marché','Catégorie','Tout','Corée','Boutique chinoise','Australie','Disponibilité non vérifiée','Voir le produit','Conditions d’achat','Prix relevé ; vérifiez le prix et le stock au paiement.','Les liens affiliés peuvent générer une commission. Consultez la date de vérification de chaque prix ; les anciennes offres en attente sont affichées séparément.','Aucune offre ne correspond.','offres','Relevé de la source (langue originale)','Les articles comparatifs sont disponibles en anglais.','Logiciels','SaaS et cloud','Jeux vidéo','Matériel','Claviers et souris','Ordinateurs portables','Écrans et bureaux','Loisirs','Alimentation','Bons cadeaux','Technologie','Source']}
# Storefront country is an editorial browsing facet. Destination eligibility is evidence-only.
FILTER_TEXT = {
 'en': ['Storefront country', 'Confirmed delivery / activation country', 'Storefront unclassified', 'Destination unverified', 'Delivery / activation evidence', 'Seller destination evidence only; stock, postcode, billing, payment and final checkout remain unverified. Unknown means not checked, not unavailable.', 'Reset filters', 'products with verified links', 'No linked products match. Try clearing filters; retained records are listed separately below.', 'Select storefront, destination and category independently. Seller location and page language do not prove purchase eligibility.', 'Korea', 'China', 'Australia', 'United States', 'Japan', 'Spain', 'France', 'All categories', 'All storefronts', 'All destinations'],
 'ko': ['판매처 국가', '배송·사용 가능 국가 (근거 확인)', '판매처 국가 미분류', '배송·사용 가능 국가 미확인', '배송·사용 가능 근거', '판매처의 배송·사용 조건을 확인한 국가입니다. 재고·우편번호·청구지·결제 수단·최종 주문은 별도 확인이 필요합니다. 미확인은 구매 불가라는 뜻이 아닙니다.', '필터 초기화', '개 상품 · 링크 확인', '조건에 맞는 링크 확인 상품이 없습니다. 필터를 초기화해 보세요. 보류된 이전 기록은 아래에 별도로 표시합니다.', '판매처 국가, 배송·사용 가능 국가, 카테고리를 각각 선택하세요. 판매처 위치나 표시 언어로 구매 가능 국가를 추정하지 않습니다.', '한국', '중국', '호주', '미국', '일본', '스페인', '프랑스', '전체 카테고리', '전체 판매처', '전체 국가'],
 'zh': ['商店所在国家', '已确认配送／激活国家', '商店国家未分类', '配送／激活国家未确认', '配送／激活依据', '仅依据卖家的配送／激活说明；库存、邮编、账单地址、付款及最终结账仍待确认。未确认不代表无法购买。', '重置筛选', '件商品（链接已核实）', '没有符合条件且链接已核实的商品。请尝试重置筛选；历史记录在下方单独列出。', '分别选择商店国家、配送／激活国家和类别。商店所在地和页面语言不能证明购买资格。', '韩国', '中国', '澳大利亚', '美国', '日本', '西班牙', '法国', '全部类别', '全部商店', '全部国家'],
 'ja': ['販売店の国', '配送・利用先の国（根拠確認済み）', '販売店の国は未分類', '配送・利用先の国は未確認', '配送・利用先の根拠', '販売店の配送・利用条件に基づきます。在庫・郵便番号・請求先・支払い・最終注文は別途確認が必要です。未確認は購入不可を意味しません。', '絞り込みを解除', '件の商品（リンク確認済み）', '条件に合うリンク確認済みの商品はありません。絞り込みを解除してください。過去の記録は下に別途表示します。', '販売店の国、配送・利用先の国、カテゴリを個別に選択。販売店の所在地や表示言語は購入資格の根拠になりません。', '韓国', '中国', 'オーストラリア', '米国', '日本', 'スペイン', 'フランス', 'すべてのカテゴリ', 'すべての販売店', 'すべての国'],
 'es': ['País de la tienda', 'País de entrega / activación confirmada', 'País de la tienda sin clasificar', 'Destino sin verificar', 'Evidencia de entrega / activación', 'Solo evidencia del vendedor sobre el destino; stock, código postal, facturación, pago y compra final sin verificar. Sin verificar no significa no disponible.', 'Restablecer filtros', 'productos con enlaces verificados', 'No hay productos con enlaces verificados que coincidan. Prueba a restablecer los filtros; los registros anteriores aparecen aparte.', 'Elige tienda, destino y categoría por separado. El país de la tienda y el idioma no prueban que puedas comprar.', 'Corea del Sur', 'China', 'Australia', 'Estados Unidos', 'Japón', 'España', 'Francia', 'Todas las categorías', 'Todas las tiendas', 'Todos los destinos'],
 'fr': ['Pays de la boutique', 'Pays de livraison / activation confirmé', 'Pays de la boutique non classé', 'Destination non vérifiée', 'Justificatif de livraison / activation', 'Selon les indications du vendeur ; stock, code postal, facturation, paiement et commande finale restent à vérifier. Non vérifié ne signifie pas indisponible.', 'Réinitialiser les filtres', 'produits avec liens vérifiés', 'Aucun produit avec lien vérifié ne correspond. Essayez de réinitialiser les filtres ; les anciennes fiches sont présentées séparément.', 'Choisissez séparément boutique, destination et catégorie. Le pays du vendeur et la langue ne prouvent pas l’éligibilité à l’achat.', 'Corée du Sud', 'Chine', 'Australie', 'États-Unis', 'Japon', 'Espagne', 'France', 'Toutes les catégories', 'Toutes les boutiques', 'Toutes les destinations'],
}

DISCOVERY_LABEL = {'en':'unverified discoveries','ko':'개 발견 상품 · 판매페이지 미검증','zh':'件发现商品（卖家页面未核实）','ja':'件の発見商品（販売ページ未確認）','es':'descubrimientos sin verificar','fr':'découvertes non vérifiées'}
EMPTY_LABEL = {'en':'No products or discoveries match these filters. Retained records appear separately below.','ko':'조건에 맞는 상품·발견 상품이 없습니다. 보류된 이전 기록은 아래에 별도로 표시합니다.','zh':'没有符合筛选条件的商品或发现商品。历史记录在下方单独列出。','ja':'条件に合う商品・発見商品はありません。過去の記録は下に別途表示します。','es':'Ningún producto o descubrimiento coincide. Los registros anteriores aparecen aparte.','fr':'Aucun produit ni découverte ne correspond. Les anciennes fiches sont présentées séparément.'}
UNKNOWN_SHORTCUT = {'en':'Browse destination-unverified products','ko':'배송·사용 국가 미확인 상품 보기','zh':'查看配送／激活国家未确认的商品','ja':'配送・利用先未確認の商品を見る','es':'Ver productos con destino sin verificar','fr':'Voir les produits à destination non vérifiée'}


TARGET_LABEL={'en':'Shopping country','ko':'구매 대상 국가','zh':'购物地区','ja':'購入対象の国','es':'País de compra','fr':'Pays d’achat'}
TARGET_HELP={'en':'Includes offers aimed at buyers in that country, including community leads. Check address-specific shipping, activation and stock with the seller.','ko':'국내 커뮤니티 딜은 한국 대상으로 분류합니다. 직구·배송대행 조건과 주소별 배송·사용 가능 여부, 재고는 상품별로 확인하세요.','zh':'按目标买家地区分类，包含社区优惠。请另查跨境配送、转运、激活地区及库存。','ja':'コミュニティの情報を含め、購入者の対象国で分類します。越境配送・転送・利用条件・在庫は販売元で確認してください。','es':'Incluye ofertas dirigidas a compradores del país, también de comunidades. Comprueba envío, reenvío, activación y existencias.','fr':'Inclut les offres destinées aux acheteurs du pays, y compris les communautés. Vérifiez livraison, réexpédition, activation et stock.'}

for _lang, _unknown, _intro in [
 ('en','Country not classified','Browse by shopping country and category. Seller location is separate from the buyer’s destination.'),
 ('ko','대상 국가 미분류','구매 대상 국가와 카테고리로 찾아보세요. 판매처 국가는 별도로 구분합니다.'),
 ('zh','目标地区未分类','按购物地区与类别浏览，卖家所在地单独分类。'),
 ('ja','対象国未分類','購入対象の国とカテゴリーで探せます。販売元の国は別に表示します。'),
 ('es','País sin clasificar','Busca por país de compra y categoría. La ubicación del vendedor se muestra por separado.'),
 ('fr','Pays non classé','Parcourez les offres par pays d’achat et catégorie. Le pays du vendeur est indiqué séparément.')]:
 FILTER_TEXT[_lang][3]=_unknown
 FILTER_TEXT[_lang][9]=_intro
 UNKNOWN_SHORTCUT[_lang]=_unknown

COUNTRY_ORDER = ('KR', 'CN', 'AU', 'US', 'JP', 'ES', 'FR')
EXTRA_COUNTRY_NAMES = {
 'SG': {'en': 'Singapore', 'ko': '싱가포르', 'zh': '新加坡', 'ja': 'シンガポール', 'es': 'Singapur', 'fr': 'Singapour'},
}
def country_name(code, lang):
 if code in COUNTRY_ORDER:
  return FILTER_TEXT[lang][10 + COUNTRY_ORDER.index(code)]
 return EXTRA_COUNTRY_NAMES.get(code, {}).get(lang, code)
PRICE_CURRENT={'en':'Price when checked. Confirm the final total at checkout.','ko':'확인 당시 판매가입니다. 결제할 때 가격을 다시 확인하세요.','zh':'这是查看时的标价，请在结账时确认最终价格。','ja':'確認時の価格です。購入時に最終金額をご確認ください。','es':'Precio al consultarlo. Confirma el total al pagar.','fr':'Prix lors de notre consultation. Vérifiez le total avant de payer.'}
PRICE_DETAILS={'en':'Price details and sources','ko':'가격 확인 내역과 출처','zh':'价格详情与来源','ja':'価格の詳細と出典','es':'Detalles del precio y fuentes','fr':'Détails du prix et sources'}
DESTINATION_NOTE={'en':'Check delivery or activation availability with the seller.','ko':'배송이나 사용 가능 여부는 판매처에서 확인하세요.','zh':'请向卖家确认配送或激活地区。','ja':'配送・利用可能な地域は販売元でご確認ください。','es':'Consulta al vendedor dónde se puede recibir o activar.','fr':'Vérifiez les pays de livraison ou d’activation auprès du vendeur.'}
DISCOUNT_UNKNOWN={'en': 'No independent price-history comparison.', 'ko': '과거 가격과의 독립 비교는 없습니다.', 'zh': '未独立核实历史价格。', 'ja': '過去の価格との独立した比較はありません。', 'es': 'Sin comparación independiente del historial de precios.', 'fr': 'Pas de comparaison indépendante de l’historique des prix.'}
SRP={
'en':'Recorded price is {percent}% below official {currency} {price} RRP; not a proven historical low',
'ko':'기록된 가격은 공식 권장가 {currency} {price} 대비 {percent}% 낮음 · 역대 최저 여부 미확인',
'zh':'记录价格比官方建议价 {currency} {price} 低{percent}%；非已证实历史低价',
'ja':'記録価格は公式希望価格 {currency} {price} より{percent}%安い・過去最安の証明なし',
'es':'Precio registrado un {percent}% inferior al PVP oficial de {currency} {price}; no mínimo histórico probado',
'fr':'Prix relevé inférieur de {percent} % au prix conseillé officiel de {currency} {price} ; minimum historique non prouvé'}
REVIEW_DATE={'en':'Price checked','ko':'가격 확인','zh':'价格查看时间','ja':'確認記録日時','es':'Revisión registrada','fr':'Relevé de vérification'}
NOT_DISCOUNT={'en':'No discount: recorded sale and reference prices are equal','ko':'할인 아님 · 기록된 판매가와 비교가격이 동일','zh':'非折扣：记录售价与参考价相同','ja':'割引ではありません・記録された販売価格と比較価格が同額','es':'Sin descuento: precio registrado igual al de referencia','fr':'Pas de réduction : prix relevé identique au prix de référence'}
ARCHIVE={'en':'Unverified listings (purchase links withheld)','ko':'검증 보류 상품 기록 (구매 링크 없음)','zh':'未核实商品记录（不提供购买链接）','ja':'未確認の商品記録（購入リンクなし）','es':'Registros sin verificar (sin enlace de compra)','fr':'Fiches non vérifiées (sans lien d’achat)'}
ARCHIVE_NOTE={'en':'These older records are not active offers. Their exact product links could not be verified; no search links are substituted.','ko':'정확한 상품 링크를 확인하지 못한 이전 기록입니다. 판매 중인 상품 목록과 분리했으며 검색 링크로 대체하지 않습니다.','zh':'这些是历史记录，并非当前优惠。商品链接未能核实，不以搜索链接代替。','ja':'過去の記録であり、現在の販売リストではありません。商品リンクを確認できないため、検索リンクで代用しません。','es':'Son registros anteriores, no ofertas activas. No se sustituyen enlaces de producto sin verificar por búsquedas.','fr':'Ces anciennes fiches ne sont pas des offres actives. Aucun lien de recherche ne remplace un lien produit non vérifié.'}
HELD_SUMMARY={'en':'Retained listing, not a confirmed current deal. Product identity and current price need verification.','ko':'보존된 이전 상품 기록입니다. 현재 핫딜이 아니며 상품 일치와 현재 가격을 확인 중입니다.','zh':'保留的历史记录，并非已确认的当前优惠。商品身份和当前价格待核实。','ja':'保存された過去の商品記録です。現在の特価ではなく、商品と現行価格は確認中です。','es':'Registro anterior, no una oferta actual confirmada. Producto y precio pendientes de verificar.','fr':'Ancienne fiche conservée, pas une offre actuelle confirmée. Produit et prix à vérifier.'}
PRICE_RECORDED={'en':'Previously recorded price; not reverified','ko':'이전 기록 가격 · 현재 가격 미검증','zh':'历史记录价格，当前价格未核实','ja':'過去の記録価格・現在価格は未確認','es':'Precio registrado anteriormente; sin reverificar','fr':'Prix précédemment relevé ; non revérifié'}
HELD={'en':'Product link awaiting verification','ko':'상품 링크 확인 중','zh':'商品链接待核实','ja':'商品リンクを確認中','es':'Enlace de producto pendiente de verificar','fr':'Lien du produit en attente de vérification'}
EXTERNAL_FEED_LABEL={'ko':'자동 갱신 외부 딜 피드 · 판매처 미검증','en':'Auto-updated external deals · merchants unverified','zh':'自动更新外部优惠 · 商家未核实','ja':'自動更新の外部セール情報・販売元未確認','es':'Ofertas externas automáticas · comercios sin verificar','fr':'Offres externes actualisées · vendeurs non vérifiés'}
CATS={'software':20,'cloud':21,'gaming':22,'hardware':23,'keyboard-mouse':24,'laptops':25,'monitor-desk':26,'afterwork':27,'snacks':28,'vouchers':29,'tech':30}
CATS={key:value-1 for key,value in CATS.items()}
def e(x):return html.escape(str(x),quote=True)
def safe(x):return x if isinstance(x,str) and (x.startswith(('https://','http://')) or re.fullmatch(r'/assets/deals/[a-z0-9-]+\.png',x)) else '#'
LANGUAGE_JS='''const languageMenu=document.querySelector('.languages');document.addEventListener('click',event=>{if(!languageMenu.contains(event.target))languageMenu.open=false});document.addEventListener('keydown',event=>{if(event.key==='Escape'&&languageMenu.open){languageMenu.open=false;languageMenu.querySelector('summary').focus()}});window.addEventListener('pageshow',()=>{languageMenu.open=false});'''
def nav(lang, report=False):
 t=LABELS[lang]
 report_paths={k:('/' if k=='en' else '/reports/'+k+'/') for k in LANGS}
 targets=report_paths if report else PATHS
 switches=''.join(f'<a class="lang" href="{targets[k]}" lang="{k}" hreflang="{k}"'+(' aria-current="page"' if k==lang else '')+f'><span aria-hidden="true">{FLAGS[k]}</span> {v}</a>' for k,v in LANGS.items())
 report_path=report_paths[lang]
 return f'<header class="unified-header"><a class="brand" href="{PATHS[lang]}">DevTeardown</a><nav aria-label="Navigation"><a href="{PATHS[lang]}">{t[0]}</a><a href="{report_path}">{t[1]}</a></nav><details class="languages"><summary aria-label="{LANGUAGE_LABEL[lang]}: {LANGS[lang]}"><span aria-hidden="true">{FLAGS[lang]}</span> {LANGS[lang]} <span class="language-chevron" aria-hidden="true">⌄</span></summary><nav class="language-options" aria-label="{LANGUAGE_LABEL[lang]}">{switches}</nav></details></header><script>{LANGUAGE_JS}</script>'
CSS='''*{box-sizing:border-box}body{margin:0;background:#f6f7f9;color:#172333;font:16px/1.6 system-ui,sans-serif}a{color:#164fc6}a:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #e59400;outline-offset:4px}.unified-header{display:flex;flex-wrap:wrap;gap:18px;align-items:center;padding:18px max(20px,calc((100% - 1180px)/2));background:white;border-bottom:1px solid #dbe1e8}.brand{font-weight:800;color:#172333;text-decoration:none}.unified-header nav{display:flex;gap:16px;flex-wrap:wrap}.languages{position:relative;margin-left:auto;font-size:14px}.languages>summary{display:flex;align-items:center;gap:8px;list-style:none;cursor:pointer;min-height:44px;padding:8px 12px;border:1px solid #dbe1e8;border-radius:8px;background:#fff;white-space:nowrap}.languages>summary::-webkit-details-marker{display:none}.language-chevron{margin-left:6px}.languages[open] .language-chevron{transform:rotate(180deg)}.unified-header .language-options{position:absolute;right:0;top:calc(100% + 6px);z-index:20;display:grid;gap:2px;min-width:176px;max-width:calc(100vw - 40px);padding:6px;background:#fff;border:1px solid #dbe1e8;border-radius:10px;box-shadow:0 10px 28px #17233320}.language-options .lang{display:block;padding:10px 12px;min-height:44px;border-radius:6px;color:#172333;text-decoration:none}.language-options .lang:hover,.language-options .lang:focus-visible{background:#edf3ff}.lang[aria-current]{font-weight:700;background:#edf3ff}main{max-width:1180px;margin:auto;padding:20px 20px}h1{font-size:clamp(28px,3vw,34px);line-height:1.2;margin:6px 0 10px}.intro{max-width:760px;color:#526071;margin:8px 0}.filters{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0 8px}.filters label{display:grid;gap:5px;font-weight:600}#reset-filters,#unknown-destinations{font:inherit;padding:8px 12px;border:1px solid #aab6c5;border-radius:8px;background:white;cursor:pointer}button:focus-visible{outline:3px solid #e59400;outline-offset:4px}input[type=search]{font:inherit;padding:10px 12px;border:1px solid #aab6c5;border-radius:8px;background:white;min-width:0;max-width:100%;width:100%}select{font:inherit;padding:10px 38px 10px 12px;border:1px solid #aab6c5;border-radius:8px;background:white;max-width:100%}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}.card{background:white;border:1px solid #dbe1e8;border-radius:14px;padding:20px;display:flex;flex-direction:column;gap:10px;min-width:0}.affiliate-disclosure{font-weight:600;line-height:1.5;color:#344050}.card:target{scroll-margin-top:16px}.card[hidden],.held-archive[hidden]{display:none}.held-archive{margin-top:32px;border-top:1px solid #dbe1e8;padding-top:20px}.held-archive>summary{cursor:pointer;font-weight:650}.held-archive>.grid{margin-top:20px}.product-title{color:inherit;text-decoration:underline;text-underline-offset:4px}.card h2{overflow-wrap:anywhere;font-size:20px;line-height:1.35;margin:0}.card p{margin:0}.meta,.notice,.caption{overflow-wrap:anywhere;font-size:13px;color:#526071}.price{font-size:26px;font-weight:750;font-variant-numeric:tabular-nums}.billing-unit{display:block;font-size:13px;font-weight:600;line-height:1.5;color:#344050;margin-top:2px}.cta{background:#164fc6;color:white;padding:10px 14px;border-radius:8px;text-decoration:none;text-align:center;margin-top:4px}.card details{border-top:1px solid #e2e7ed;padding-top:10px;font-size:14px}.card summary{cursor:pointer;font-weight:650}.card details p{margin-top:10px}.original{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.5 system-ui}.card img{height:110px;max-width:100%;object-fit:contain}.card figure{margin:0}.editorial-visual{background:#eff3f6;border-radius:10px;padding:8px 12px 6px;color:#38576d}.editorial-visual svg{display:block;width:100%;height:88px}.editorial-visual .accent{stroke:#c15c37;fill:#fbe7dc}.editorial-visual text{font:600 15px system-ui;text-anchor:middle;stroke:none;fill:currentColor}.editorial-visual figcaption{font-size:10px;color:#657582;text-align:right}.product-summary{min-height:3em;line-height:1.65}.card .purchase-details{margin-top:4px}.card .price-evidence{font-size:12px}.card .price-evidence summary{font-weight:500}.card figure:has(img){min-height:110px;display:grid;place-content:center}.card img{height:88px}footer{margin-top:32px;border-top:1px solid #dbe1e8;padding-top:20px}.count{margin:10px 0}.original-notice{padding:12px 20px;background:#fff3d5} @media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.languages{margin-left:auto}}@media(max-width:560px){.grid{grid-template-columns:1fr}.card{padding:20px}.filters{display:grid;grid-template-columns:minmax(0,1fr);gap:10px}select{font-size:14px;width:100%}.unified-header{gap:12px}}'''
SEARCH_LABEL = {'en':'Search products, uses or stores','ko':'상품명·용도·판매처 검색','zh':'搜索商品、用途或商店','ja':'商品名・用途・ストアを検索','es':'Buscar productos, usos o tiendas','fr':'Rechercher un produit, un usage ou une boutique'}
CSS += """
.card{gap:12px;padding:22px;border-color:#e0e5eb;box-shadow:0 2px 5px #17233304}
.card h2{font-size:19px;line-height:1.4;letter-spacing:-.025em;word-break:keep-all;overflow-wrap:anywhere}
.product-title{text-decoration:none}.product-title:hover{text-decoration:underline;text-underline-offset:4px}
.product-summary{font-size:14px;line-height:1.7;color:#465467;min-height:0;word-break:normal;overflow-wrap:anywhere}
.card .price{font-size:28px;line-height:1.25;margin-top:4px;letter-spacing:-.035em}
.card .price-status{font-size:12px;line-height:1.55;color:#5a6777}
.card .seller-price-reference{font-size:13px;line-height:1.5;color:#526071;margin:4px 0 -10px}
.card .seller-price-reference s{text-decoration-thickness:1.5px;margin-inline-start:.3em}
.card .seller-price-reference[hidden]{display:none}
.card .price-observed{font-size:11px;line-height:1.5;margin-top:-6px;color:#687587}
.card .cta{font-weight:650;min-height:44px;display:flex;align-items:center;justify-content:center;transition:background .15s ease}
.card .cta:hover{background:#123d99}.card details{padding-top:12px}.card summary{font-size:13px;line-height:1.6;min-height:28px}
.card .conditional-options{background:#f5f7fa;border:1px solid #e3e8ee;border-radius:9px;padding:11px 13px}
.conditional-options summary{color:#34455a}.option-count{font-size:11px;padding:2px 6px;background:#e4eaf2;border-radius:5px;white-space:nowrap}
.option-list{display:grid;gap:14px;padding-top:14px}.conditional-option{border-top:1px solid #dce3ec;padding-top:12px;min-width:0}
.card .conditional-option p{margin:0}.card .conditional-price{font-size:18px;font-weight:750;line-height:1.4;font-variant-numeric:tabular-nums}
.card .option-conditions{font-size:13px;line-height:1.7;margin-top:5px;overflow-wrap:anywhere;word-break:normal}
.card .option-variant{font-size:11px;margin-top:7px}.card .conditional-option .price-status{font-size:11px;margin-top:3px}.card .conditional-option .price-observed{font-size:10px;margin-top:2px}
.card .purchase-details p{font-size:13px;line-height:1.75;overflow-wrap:anywhere}.card .product-permalink{font-size:11px;color:#64748b}
@media(max-width:560px){main{padding:18px 14px}.card{padding:18px;gap:11px}.card h2{font-size:19px}.card .price{font-size:27px}.grid{gap:16px}.card .conditional-options{padding:10px 12px}}
@media(prefers-reduced-motion:reduce){.card .cta{transition:none}}
"""

CSS += '.card .official-product-media{display:block;margin:0 0 4px;overflow:hidden;border:1px solid #e3e7ee;border-radius:10px;background:#fff}.card .official-product-media img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain}.card .official-product-media img[hidden]{display:none}.official-product-media figcaption{padding:7px 10px;font-size:11px;line-height:1.4}.image-error{display:block;padding:32px 12px;color:#64748b}.image-error[hidden]{display:none}'
JS = """
document.querySelectorAll('.official-product-media img').forEach(img=>{const failed=()=>{img.hidden=true;img.nextElementSibling.hidden=false;};img.addEventListener('error',failed);if(img.complete&&img.naturalWidth===0)failed();});
const market = document.querySelector('#market');
const search = document.querySelector('#product-search');
const normalizeSearch = value => value.normalize('NFKC').toLowerCase().trim();
const country = document.querySelector('#country');
const cat = document.querySelector('#category');
const controls = [[market, 'market'], [country, 'country'], [cat, 'category']];
const cards = [...document.querySelectorAll('#active-products .card, #discovery-products .card')];
const archived = [...document.querySelectorAll('#held-products .card')];
function restore() {
  const q = new URLSearchParams(location.search);
  search.value = q.get('q') || '';
  for (const [el, key] of controls) {
    const value = q.get(key);
    el.value = [...el.options].some(o => o.value === value) ? value : 'all';
  }
}
function matches(card) {
  const terms = normalizeSearch(search.value).split(/\\s+/).filter(Boolean);
  const searchMatch = terms.every(term => normalizeSearch(card.dataset.search || '').includes(term));
  const destinations = (card.dataset.countries || '').split(' ').filter(Boolean);
  const destinationMatch = country.value === 'all' || (country.value === 'unknown'
    ? destinations.length === 0 : destinations.includes(country.value));
  return searchMatch && (market.value === 'all' || card.dataset.market === market.value) && destinationMatch &&
    (cat.value === 'all' || card.dataset.category === cat.value ||
      (cat.value === 'hardware' && ['keyboard-mouse', 'laptops', 'monitor-desk'].includes(card.dataset.category)));
}
function archiveEndedOffers() {
  let moved = false;
  for (let i = cards.length - 1; i >= 0; i--) {
    const card = cards[i];
    const ends = Date.parse(card.dataset.expiresAt || '');
    if (!Number.isFinite(ends) || Date.now() < ends) continue;
    const heading = card.querySelector('h2');
    heading.textContent = heading.textContent;
    for (const node of [...card.children]) {
      if (node !== heading && node.tagName !== 'FIGURE' && !node.classList.contains('offer-category')) node.remove();
    }
    const label = document.createElement('p');
    label.className = 'notice offer-ended';
    label.textContent = card.dataset.expiredLabel;
    card.append(label);
    card.dataset.offerExpired = 'true';
    document.querySelector('#held-products').append(card);
    cards.splice(i, 1);
    archived.push(card);
    moved = true;
  }
  return moved;
}
let lastArchiveTarget;
function filter(historyMode = 'replace') {
  archiveEndedOffers();
  let n = 0, hn = 0, dn = 0;
  for (const card of cards) { card.hidden = !matches(card); if (!card.hidden) { n++; if (card.dataset.kind === 'discovery') dn++; } }
  const target = archived.find(card => card.dataset.offerExpired === 'true' && location.hash === '#product-' + card.dataset.id);
  for (const card of archived) { card.hidden = card !== target && !matches(card); if (!card.hidden) hn++; }
  document.querySelector('#archive-count').textContent=hn;
  const archiveSection = document.querySelector('.held-archive');
  archiveSection.hidden = hn === 0;
  if (target) {
    archiveSection.open = true;
    if (target !== lastArchiveTarget && target.scrollIntoView) target.scrollIntoView({block:'nearest'});
  }
  lastArchiveTarget = target;
  document.querySelector('#discovery-count').textContent=dn;
  const discoverySection=document.querySelector('.discovery-section');
  discoverySection.hidden=dn===0;
  if (search.value.trim() && dn>0) discoverySection.open=true;
  const count = document.querySelector('#count');
  count.textContent = (n - dn) + ' ' + count.dataset.label + ' · ' + dn + ' ' + count.dataset.discoveryLabel;
  document.querySelector('#unknown-destinations').hidden = country.value === 'unknown';
  document.querySelector('#empty').hidden = n > 0;
  document.querySelector('#reset-filters').hidden = controls.every(([el]) => el.value === 'all') && !search.value.trim();
  const params = new URLSearchParams(location.search);
  for (const [el, key] of controls) {
    if (el.value === 'all') params.delete(key); else params.set(key, el.value);
  }
  if (search.value.trim()) params.set('q', search.value.trim()); else params.delete('q');
  const nextURL = location.pathname + (params.size ? '?' + params : '') + location.hash;
  if (nextURL !== location.pathname + location.search + location.hash) {
    history[historyMode === 'push' ? 'pushState' : 'replaceState'](null, '', nextURL);
  }
  const filters = new URLSearchParams();
  if (search.value.trim()) filters.set('q', search.value.trim());
  for (const [el, key] of controls) if (el.value !== 'all') filters.set(key, el.value);
  for (const a of document.querySelectorAll('.lang')) {
    const url = new URL(a.href); url.search = filters.toString(); a.href = url.pathname + url.search + location.hash;
  }
}
document.querySelector('#unknown-destinations').addEventListener('click', () => {
  country.value = 'unknown'; filter('push'); country.focus();
});
search.addEventListener('input', () => filter());
for (const [el] of controls) el.addEventListener('change', () => filter('push'));
document.querySelector('#reset-filters').addEventListener('click', () => {
  search.value = ''; for (const [el] of controls) el.value = 'all'; filter('push'); market.focus();
});
window.addEventListener('popstate', () => { restore(); filter(); });
window.addEventListener('pageshow', () => { restore(); filter(); expireConditionalOptions(); });
window.addEventListener('hashchange', () => filter());
setInterval(() => { if (archiveEndedOffers()) filter(); }, 1000);
restore(); filter();
function expireConditionalOptions() {
  for (const details of document.querySelectorAll('.conditional-options')) {
    for (const option of details.querySelectorAll('.conditional-option[data-option-expires-at]')) {
      const deadline = Date.parse(option.dataset.optionExpiresAt);
      if (Number.isFinite(deadline) && Date.now() >= deadline) option.remove();
    }
    const remaining = details.querySelectorAll('.conditional-option').length;
    details.hidden = remaining === 0;
    details.querySelector('.option-count').textContent = remaining;
  }
}
expireConditionalOptions();
setInterval(expireConditionalOptions, 1000);
function expireObservedPrices() {
  for (const alternative of document.querySelectorAll('.local-offer[data-local-observed-at]')) {
    const observed = Date.parse(alternative.dataset.localObservedAt);
    alternative.hidden = !Number.isFinite(observed) || observed > Date.now() || Date.now() - observed > 24 * 60 * 60 * 1000;
  }
  for (const node of document.querySelectorAll('.price-status[data-price-state="observed"]')) {
    const observed = Date.parse(node.dataset.observedAt);
    if (!Number.isFinite(observed) || Date.now() - observed > 24 * 60 * 60 * 1000) {
      node.dataset.priceState = 'historical';
      node.textContent = node.dataset.staleLabel;
      // An option has its own timestamp; only the base status owns these article claims.
      if (node.closest('.conditional-option')) continue;
      const card = node.closest('article');
      if (card) for (const claim of card.querySelectorAll('.current-savings, .current-shipping-summary')) claim.hidden = true;
    }
  }
}
expireObservedPrices();
setInterval(expireObservedPrices, 60000);
"""
CANDIDATE_SECTION = {
'en':'Price pending · research candidates (not deals)',
'ko':'가격 확인 전 후보 · 핫딜 아님',
'zh':'待核实价格的候选商品 · 非已确认优惠',
'ja':'価格確認前の候補・確認済みセールではありません',
'es':'Candidatos con precio pendiente · no son ofertas verificadas',
'fr':'Candidats au prix à vérifier · pas des offres confirmées',
}
PRODUCT_PERMALINK = {'en':'Link to this product', 'ko':'이 상품 바로가기', 'zh':'此商品链接', 'ja':'この商品のリンク', 'es':'Enlace a este producto', 'fr':'Lien vers ce produit'}
BILLING_KIND = {
 'launchultra-launch-kr-paddle': 'one_time',
 'markko-pro-launch-us-app-store': 'one_time',
 'sestava-pro-launch-us-app-store': 'one_time',
 'fardel-pro-lifetime-us-app-store': 'one_time',
 'mailerlite-power-500-bf2026': 'first_year',
    'proton-vpn-plus-black-friday-annual': 'first_year',
 'ulysses-howiwrite-first-year': 'first_year',
 'plerdy-startup-bf-first-year': 'first_year',
 'elevenlabs-creator-bf-first-year': 'first_year',
 'adobe-creative-cloud-kr-bf-monthly-annual': 'monthly_annual',
 'proton-mail-plus-black-friday-annual': 'first_year',
 'proton-drive-plus-black-friday-annual': 'first_year',
 'proton-pass-plus-black-friday-annual': 'first_year',
 'proton-pass-family-black-friday-annual': 'first_year',
 'hostinger-premium-black-friday-48-months': 'four_years',
}
BILLING_LABELS = {
 'ko': {'one_time': '1회 결제', 'coupon':'10% 쿠폰 적용가', 'monthly_annual':'/월 · 첫해, 12개월 약정','first_year':'첫 12개월 총액 · 선결제','four_years':'48개월 총액 · 선결제'},
 'en': {'one_time': 'One-time purchase', 'coupon':'With the 10% coupon', 'monthly_annual':'/month · first year, 12-month commitment','first_year':'First 12 months total · prepaid','four_years':'48 months total · prepaid'},
 'zh': {'one_time': '一次性购买', 'coupon':'使用九折优惠券后的价格', 'monthly_annual':'/月 · 首年，须承诺12个月','first_year':'首12个月总额 · 预付','four_years':'48个月总额 · 预付'},
 'ja': {'one_time': '買い切り', 'coupon':'10%クーポン適用価格', 'monthly_annual':'/月・初年度、12か月契約','first_year':'最初の12か月の総額・前払い','four_years':'48か月の総額・前払い'},
 'es': {'one_time': 'Pago único', 'coupon':'Con el cupón del 10%', 'monthly_annual':'/mes · primer año, compromiso de 12 meses','first_year':'Total primeros 12 meses · prepago','four_years':'Total 48 meses · prepago'},
 'fr': {'one_time': 'Paiement unique', 'coupon':'Avec le coupon de 10 %', 'monthly_annual':'/mois · première année, engagement de 12 mois','first_year':'Total des 12 premiers mois · prépayé','four_years':'Total de 48 mois · prépayé'},
}
def billing_label(deal, lang):
 kind=BILLING_KIND.get(deal.get('id'))
 return '<span class="billing-unit">'+e(BILLING_LABELS[lang][kind])+'</span>' if kind else ''

NO_ACTIVE_AFFILIATES = {
 'ko': '현재 이 목록에는 수수료가 연결된 구매 링크가 없습니다. 상품별 가격 확인일과 구매 조건을 확인하세요.',
 'en': 'This catalogue currently has no commission-linked purchase links. Check each offer’s price review date and purchase terms.',
 'zh': '此目录目前没有可产生佣金的购买链接。请查看各商品的价格核实日期和购买条件。',
 'ja': '現在、この一覧に報酬付きの購入リンクはありません。各商品の価格確認日と購入条件をご確認ください。',
 'es': 'Este catálogo no tiene actualmente enlaces de compra con comisión. Consulta la fecha de revisión del precio y las condiciones de cada oferta.',
 'fr': 'Ce catalogue ne contient actuellement aucun lien d’achat rémunéré. Consultez la date de vérification du prix et les conditions de chaque offre.'
}
SOLD_OUT_LABEL = {'ko':'품절 · 판매처에서 현재 구매할 수 없습니다.','en':'Sold out · currently unavailable from the seller.','zh':'已售罄 · 卖家目前无法供货。','ja':'売り切れ・現在販売元で購入できません。','es':'Agotado · no disponible actualmente en la tienda.','fr':'Épuisé · actuellement indisponible chez le vendeur.'}
CURRENT_OFFER_UNVERIFIED = {'ko': '현재 가격·판매 상태를 재확인하지 못했습니다. 아래 가격은 이전 기록값으로, 현재 판매가를 뜻하지 않습니다.', 'en': 'Current price and availability could not be rechecked. The price below is a historical record, not a confirmed current offer.', 'zh': '未能重新核实当前价格及销售状态。下方为历史记录价格，并非已确认的当前售价。', 'ja': '現在の価格・販売状況を再確認できませんでした。下記は過去の記録価格で、現在の販売価格を保証しません。', 'es': 'No se pudo verificar de nuevo el precio ni la disponibilidad. Se muestra un precio histórico, no una oferta actual confirmada.', 'fr': 'Le prix et la disponibilité actuels n’ont pas pu être revérifiés. Le prix affiché est historique, non une offre actuelle confirmée.'}

PRICE_STATE_LABELS = {
 'ko': {'observed':'판매처 표시가 · 결제금액 보장 아님','historical':'이전 확인 가격 · 현재가 아님','unverified':'현재 가격 확인 필요'},
 'en': {'observed':'Seller-listed price · not a checkout guarantee','historical':'Historical price · not current','unverified':'Current price needs verification'},
 'zh': {'observed':'卖家标价 · 非最终结算保证','historical':'历史价格 · 非当前价格','unverified':'当前价格待核实'},
 'ja': {'observed':'販売店表示価格・決済額の保証ではありません','historical':'過去の確認価格・現在価格ではありません','unverified':'現在価格の確認が必要'},
 'es': {'observed':'Precio indicado · no garantiza el total al pagar','historical':'Precio histórico · no actual','unverified':'Precio actual por verificar'},
 'fr': {'observed':'Prix affiché · total au paiement non garanti','historical':'Prix historique · non actuel','unverified':'Prix actuel à vérifier'},
}
SELLER_PRICE_LABELS = {
 'ko': {'seller_displayed_compare': '판매처 비교가', 'seller_previous_price': '이전 확인 판매가'},
 'en': {'seller_displayed_compare': 'Seller’s comparison price', 'seller_previous_price': 'Previously verified seller price'},
 'zh': {'seller_displayed_compare': '卖家比较价', 'seller_previous_price': '先前核实的卖家价格'},
 'ja': {'seller_displayed_compare': '販売店の比較価格', 'seller_previous_price': '過去に確認した販売価格'},
 'es': {'seller_displayed_compare': 'Precio de referencia del vendedor', 'seller_previous_price': 'Precio anterior verificado del vendedor'},
 'fr': {'seller_displayed_compare': 'Prix de comparaison du vendeur', 'seller_previous_price': 'Ancien prix vérifié du vendeur'},
}
def visible_seller_price_reference(deal, lang, *, now=None):
 reference=seller_price_reference(deal, now=now)
 if reference is None: return ''
 label=SELLER_PRICE_LABELS[lang][reference['kind']]
 amount=f"{reference['price']:,.2f}".rstrip('0').rstrip('.')
 seen=reference["seen"]
 return f'<p class="seller-price-reference current-savings">{e(label)} <s>{e(reference["currency"])} {amount}</s> · <time datetime="{e(seen.isoformat())}">{seen.strftime("%Y-%m-%d %H:%M UTC")}</time></p>'

def visible_price_context(deal, lang, *, now=None):
 now=now or datetime.datetime.now(datetime.timezone.utc)
 state=current_price_state(deal, now=now)
 review=deal.get('price_review') or {}
 stamp=review.get('review_completed_at','')
 source=(deal.get('link') or {}).get('url','')
 result=f'<p class="price-status" data-observed-at="{e(stamp)}" data-stale-label="{e(PRICE_STATE_LABELS[lang]["historical"])}" data-price-state="{state}">{e(PRICE_STATE_LABELS[lang][state])}</p>'
 if observed_timestamp(stamp):
  result+=f'<p class="meta price-observed"><a href="{e(safe(source))}" rel="noopener nofollow">{e(LABELS[lang][30])}</a> · <time datetime="{e(stamp)}">{observed_timestamp(stamp).strftime("%Y-%m-%d %H:%M UTC")}</time></p>'
 # Keep conditional prices together, never presented as the ordinary price.
 options=[(option, publication_deadline(option)) for option in validated_price_options(deal)]
 options=[(option, deadline) for option, deadline in options if deadline is None or now < deadline]
 labels={'ko':'쿠폰·카드별 가격과 조건','en':'Coupon & card prices and conditions','zh':'优惠券及银行卡价格与条件','ja':'クーポン・カード別の価格と条件','es':'Precios y condiciones de cupones y tarjetas','fr':'Prix et conditions des coupons et cartes'}
 if options:
  result+=f'<details class="conditional-options"><summary>{e(labels[lang])} <span class="option-count">{len(options)}</span></summary><div class="option-list">'
 for option, deadline in options:
  expires_attr=f' data-option-expires-at="{e(deadline.isoformat())}"' if deadline else ''
  option_seen=observed_timestamp(option['checked_at'])
  option_state='observed' if option_seen and now-option_seen <= datetime.timedelta(hours=24) and state=='observed' else 'historical'
  amount=f"{number(option['price']):,.2f}".rstrip('0').rstrip('.')
  result+=f'<section class="conditional-option"{expires_attr}><p class="conditional-price">{e(option["currency"])} {amount}</p><p class="option-conditions">{e(option["conditions"][lang])}</p><p class="meta option-variant">{e(option["variant"])}</p><p class="price-status" data-price-state="{option_state}" data-observed-at="{e(option["checked_at"])}" data-stale-label="{e(PRICE_STATE_LABELS[lang]["historical"])}">{e(PRICE_STATE_LABELS[lang][option_state])}</p><p class="meta price-observed"><time datetime="{e(option["checked_at"])}">{option_seen.strftime("%Y-%m-%d %H:%M UTC")}</time></p></section>'
 if options: result+='</div></details>'

 return result

def _catalogue_price_order(deal, now):
 # Lead with recent seller observations, not the input file's country grouping.
 # Keep the original editorial order for historical or unchecked cards.
 if current_price_state(deal, now=now) == 'observed':
  seen=observed_timestamp(deal['price_review']['review_completed_at'], now=now)
  return (0, -seen.timestamp())
 return (1, 0)

LOCAL_OFFER_LABEL = {'en':'Korean retailer', 'ko':'국내 구매', 'zh':'韩国本地购买', 'ja':'韓国国内で購入', 'es':'Tienda en Corea del Sur', 'fr':'Achat en Corée du Sud'}


def local_offer_html(deal, lang, *, now=None):
    """Independent local price evidence, not the primary deal's reference price."""
    data = deal.get('local_offer')
    if not isinstance(data, dict) or data.get('product_id') != deal.get('id') or data.get('exact_match') is not True:
        return ''
    if data.get('country') != 'KR' or data.get('currency') != 'KRW' or not direct_product_url(data.get('url')):
        return ''
    price = data.get('price')
    if type(price) is not int or price <= 0:
        return ''
    now = now or datetime.datetime.now(datetime.timezone.utc)
    stamp = data.get('checked_at')
    checked = observed_timestamp(stamp, now=now)
    if checked is None or now - checked > datetime.timedelta(hours=PRICE_MAX_AGE_HOURS):
        return ''
    notes = data.get('notes')
    note = notes.get(lang) if isinstance(notes, dict) else None
    seller = data.get('seller')
    if not isinstance(note, str) or not note.strip() or not isinstance(seller, str) or not seller.strip():
        return ''
    kst = datetime.timezone(datetime.timedelta(hours=9))
    pretty = checked.astimezone(kst).strftime('%Y-%m-%d %H:%M KST')
    return (f'<p class="meta local-offer" data-local-observed-at="{e(stamp)}">'
            f'{e(LOCAL_OFFER_LABEL[lang])}: <a href="{e(data["url"])}" rel="noopener nofollow">'
            f'{e(seller)} · ₩{price:,}</a> · {e(note)} '
            f'<time datetime="{e(stamp)}">({e(pretty)})</time></p>')


def catalogue(lang,feeds,translations,discoveries=False,*,now=None):
 now=now or datetime.datetime.now(datetime.timezone.utc)
 t=LABELS[lang]; f=FILTER_TEXT[lang]; discovery_cards=candidate_cards(lang) if discoveries else []; cards=[]; held_cards=[]; discovery_count=len(discovery_cards); active_affiliates=0
 for d in sorted(feeds, key=lambda deal: _catalogue_price_order(deal, now)):
  loc=translations.get(d['id'],{}).get(lang,{})
  title=loc.get('product',d.get('product','')); summary=loc.get('summary',''); conditions=loc.get('conditions',t[10]); conditions=' '.join(conditions) if isinstance(conditions,list) else conditions
  purpose_field = 'summary' if publishable_link(d) else 'purpose'
  search_text=' '.join([d.get('product',''), d.get('store',''), *[entry.get('product','') + ' ' + entry.get(purpose_field,'') for entry in translations.get(d['id'],{}).values()]])
  market=storefront_country(d); countries=confirmed_countries(d); targets=target_countries(d)
  cat=d.get('category','tech'); link=d.get('link',{}); currency=d.get('currency','KRW');price=d.get('price');price=f'{currency} {price:,.2f}'.rstrip('0').rstrip('.') if isinstance(price,(int,float)) else '—'
  # Held records are internal audit inputs, not publication evidence. Never serialize
  # their source/briefing/price_review objects (including rejected search URLs).
  # Keep only catalogue identity and explicitly historical price in public output.
  deadline=publication_deadline(d)
  if (deadline is not None and now >= deadline) or (d.get('availability_review') or {}).get('status')=='expired':
   held_cards.append(f'<article class="card" id="product-{e(d["id"])}" data-id="{e(d["id"])}" data-search="{e(search_text)}" data-market="{market}" data-countries="{e(" ".join(targets))}" data-category="{e(cat)}" data-offer-expired="true">{product_media(d,lang,title)}<div class="meta offer-category">{e(t[CATS.get(cat,29)])} · {e(d.get("store",""))}</div><h2>{e(title)}</h2><p class="notice offer-ended">{e(OFFER_ENDED[lang])}</p></article>')
   continue
  if not publishable_link(d):
   held_summary = SOLD_OUT_LABEL[lang] if (d.get('availability_review') or {}).get('status') == 'sold_out' else HELD_SUMMARY[lang]
   held_discount = NOT_DISCOUNT[lang] if (d.get('price_review') or {}).get('deal_status') == 'not_a_discount' else DISCOUNT_UNKNOWN[lang]
   held_cards.append(f'''<article class="card" id="product-{e(d['id'])}" data-id="{e(d['id'])}" data-search="{e(search_text)}" data-market="{market}" data-countries="{e(' '.join(targets))}" data-category="{e(cat)}">{product_media(d,lang,title)}<div class="meta">{e(t[CATS.get(cat,29)])}</div><h2>{e(title)}</h2><p class="product-summary">{e(loc.get("purpose",""))}</p><p>{e(held_summary)}</p><div class="price">{e(price)}</div><p class="notice">{e(PRICE_RECORDED[lang])}</p><p class="notice">{e(held_discount)}</p><p class="notice link-held" role="status">{e(HELD[lang])}</p></article>''')
   continue
  deadline_attrs=f' data-expires-at="{e(deadline.isoformat())}" data-expired-label="{e(OFFER_ENDED[lang])}"' if deadline else ''
  category_class="meta offer-category" if deadline else "meta"
  image=product_media(d,lang,title)
  source=d.get('source') or {};src=f'<a href="{e(safe(source.get("url","")))}" rel="noopener nofollow">{t[30]}</a>' if source.get('url') else ''
  availability_note = '<p class="notice availability-warning">'+e(CURRENT_OFFER_UNVERIFIED[lang])+'</p>' if (d.get('latest_offer_check') or {}).get('status') == 'unverified_current' else ''
  linked=publishable_link(d)
  promotion=verified_aliexpress_url(d) if linked else None
  destination=promotion or link.get('url','')
  tracked=bool(promotion or link.get('tracked'))
  active_affiliates += int(bool(linked and tracked))
  link_rel='noopener nofollow' + (' sponsored' if tracked else '')
  disclosure_id='affiliate-'+str(d['id'])
  disclosure=f'<p class="notice affiliate-disclosure" id="{e(disclosure_id)}">{e(AFFILIATE_DISCLOSURE[lang])}</p>' if linked and tracked else ''
  cta_disclosure=f'<p class="notice affiliate-disclosure">{e(AFFILIATE_DISCLOSURE[lang])}</p>' if linked and tracked else ''
  description=f' aria-describedby="{e(disclosure_id)}"' if linked and tracked else '' 
  cta=(f'{cta_disclosure}<a class="cta" href="{e(destination)}" rel="{link_rel}"{description}>{t[11]}</a>' if linked else f'<p class="notice link-held" role="status">{HELD[lang]}</p>')
  if d['id']=='0deb259ecfd4':
   from buying_guides import PATHS as GUIDE_PATHS, LABELS as GUIDE_LABELS
   cta=f'<p><a class="buying-guide-link" href="{GUIDE_PATHS.get(lang,GUIDE_PATHS["en"])}">{e(GUIDE_LABELS[lang])}</a></p>'+cta
  review=d.get('price_review') or {}; current=checked_price(d)
  if not publishable_link(d): summary=HELD_SUMMARY[lang]
  price_context=''
  srp=official_srp_comparison(d) if current_price_state(d, now=now)=='observed' else None
  savings=SRP[lang].format(percent=srp['percent'],currency=srp['currency'],price=f"{srp['price']:,.2f}") if srp else (NOT_DISCOUNT[lang] if review.get('deal_status')=='not_a_discount' else DISCOUNT_UNKNOWN[lang])
  savings_class='notice current-savings' if srp else 'notice'
  price_note=f'<p class="{savings_class}">{e(savings)}</p>'
  comparison=(review.get('comparison') or {}).get('url')
  if loc.get('buying_note'): price_context+=f'<p class="notice buying-note">{e(loc["buying_note"])}</p>'
  alternative=d.get('alternative_review') or {}
  if loc.get('buying_note') and alternative.get('sources'):
   price_context+='<p class="meta alternative-sources">'+' · '.join(f'<a href="{e(safe(source["url"]))}" rel="noopener nofollow">{e(source["label"])}</a>' for source in alternative['sources'])+f' · {e(alternative.get("checked_at", ""))}</p>'
  if comparison: price_note+=f'<a class="meta" href="{e(safe(comparison))}" rel="noopener nofollow">{t[30]}</a>'
  license_url=(review.get('comparison') or {}).get('license_url')
  if license_url: price_note+=f'<a class="meta license-source" href="{e(safe(license_url))}" rel="noopener nofollow">{t[30]} · Mirillis FAQ</a>'
  reviewed=observed_timestamp(review.get('review_completed_at'))
  if reviewed: price_note+=f'<p class="meta">{e(REVIEW_DATE[lang])}: <time datetime="{e(review["review_completed_at"])}">{reviewed.astimezone(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}</time></p>'
  eligibility=(f'<p class="meta">{e(f[0])}: {e(country_name(market,lang))}</p>' if market!='unknown' else '')
  if countries: eligibility+=f'<p class="meta eligibility">{e(f[1])+": "+e(", ".join(country_name(c,lang) for c in countries))}</p>'
  info=d.get('purchase_eligibility') or {}
  evidence=f'<p><a href="{e(safe(info.get("evidence_url")))}" rel="noopener nofollow">{e(f[4])}</a> · <time datetime="{e(info.get("checked_at"))}">{e(info.get("checked_at"))}</time></p>' if countries else ''
  terms=d.get('service_terms') or {}
  if terms.get('url'): evidence+=f'<p><a class="service-terms-source" href="{e(safe(terms["url"]))}" rel="noopener nofollow">{t[30]}</a></p>'
  setup=(terms.get('setup_urls') or {}).get(lang)
  if setup and safe(setup): evidence+=f'<p><a class="service-terms-source" href="{e(safe(setup))}" rel="noopener nofollow">{t[30]} · DualSense</a></p>'
  linked_title=f'<a class="product-title" href="{e(destination)}" rel="{link_rel}"{description}>{e(title)}</a>' if linked else e(title)
  shipping_summary=loc.get('shipping_summary')
  shipping_html=f'<p class="meta current-shipping-summary">{e(shipping_summary)}</p>' if isinstance(shipping_summary,str) and shipping_summary.strip() and current_price_state(d,now=now)=='observed' else ''
  (cards if publishable_link(d) else held_cards).append(f'''<article class="card" id="product-{e(d['id'])}" data-id="{e(d['id'])}" data-search="{e(search_text)}" data-market="{market}" data-countries="{e(' '.join(targets))}" data-delivery-confirmed="{e(' '.join(countries))}" data-category="{e(cat)}"{deadline_attrs}>{disclosure}{image}<div class="{category_class}">{e(t[CATS.get(cat,29)])} · {e(d.get('store',''))}</div><h2>{linked_title}</h2><p class="product-summary">{e(summary)}</p>{availability_note}{visible_seller_price_reference(d,lang,now=now)}<div class="price">{e(price)}{billing_label(d,lang)}</div>{shipping_html}{local_offer_html(d,lang,now=now) if linked else ""}{visible_price_context(d,lang,now=now)}{cta}<details class="purchase-details"><summary>{t[12]}</summary><p>{e(conditions)}</p>{eligibility}{price_context}{evidence}</details><details class="price-evidence"><summary>{e(PRICE_DETAILS[lang])}</summary>{price_note}{src}</details><p class="meta"><a class="product-permalink" href="{PATHS[lang]}#product-{e(d['id'])}">{e(PRODUCT_PERMALINK[lang])}</a></p></article>''')
 options=lambda values:''.join(f'<option value="{key}">{e(label)}</option>' for key,label in values)
 storefronts=sorted({storefront_country(d) for d in feeds}-{"unknown"})
 destinations=list(COUNTRY_ORDER)+sorted({c for d in feeds for c in target_countries(d)}-set(COUNTRY_ORDER))
 schema=json.dumps({'@context':'https://schema.org','@type':'CollectionPage','name':t[2],'url':'https://devteardown.com'+PATHS[lang],'inLanguage':lang,'description':f[9]},ensure_ascii=False).replace('<','\\u003c')
 alternatives=''.join(f'<link rel="alternate" hreflang="{k}" href="https://devteardown.com{p}">' for k,p in PATHS.items())
 return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t[2]} | DevTeardown</title><meta name="description" content="{e(f[9])}"><meta property="og:type" content="website"><meta property="og:title" content="{e(t[2])} | DevTeardown"><meta property="og:description" content="{e(f[9])}"><meta property="og:url" content="https://devteardown.com{PATHS[lang]}"><meta name="twitter:card" content="summary"><script type="application/ld+json">{schema}</script><link rel="canonical" href="https://devteardown.com{PATHS[lang]}">{alternatives}<link rel="alternate" hreflang="x-default" href="https://devteardown.com/deals/"><style>{CSS}</style></head><body>{nav(lang)}<main><h1>{t[2]}</h1><p class="intro">{e(f[9])}</p><p class="notice"><a href="https://devteardown.com/feeds/">{e(EXTERNAL_FEED_LABEL[lang])}</a></p><div class="filters"><label for="product-search">{e(SEARCH_LABEL[lang])}<input id="product-search" type="search" autocomplete="off" spellcheck="false"></label><label for="market">{e(f[0])}<select id="market">{options([('all',f[18])]+[(code,country_name(code,lang)) for code in storefronts]+[('unknown',f[2])])}</select></label><label for="country">{e(TARGET_LABEL[lang])}<select id="country" aria-describedby="country-help">{options([('all',f[19])]+[(code,country_name(code,lang)) for code in destinations]+[('unknown',f[3])])}</select></label><label for="category">{t[5]}<select id="category">{options([('all',f[17])]+[(key,t[idx]) for key,idx in CATS.items()])}</select></label></div><p id="country-help" class="notice">{e(TARGET_HELP[lang])}</p><button type="button" id="unknown-destinations">{e(UNKNOWN_SHORTCUT[lang])}</button> <button type="button" id="reset-filters" hidden>{e(f[6])}</button><p id="count" class="count" role="status" aria-live="polite" data-label="{e(f[7])}" data-discovery-label="{e(DISCOVERY_LABEL[lang])}">{len(cards)} {e(f[7])} · {discovery_count} {e(DISCOVERY_LABEL[lang])}</p><p id="empty" hidden>{e(EMPTY_LABEL[lang])}</p><div class="grid" id="active-products">{''.join(cards)}</div><details class="discovery-section"><summary>{e(CANDIDATE_SECTION[lang])} · <span id="discovery-count">{discovery_count}</span></summary><div class="grid" id="discovery-products">{''.join(discovery_cards)}</div></details><details class="held-archive"><summary>{ARCHIVE[lang]} · <span id="archive-count">{len(held_cards)}</span></summary><p class="notice">{ARCHIVE_NOTE[lang]}</p><div class="grid" id="held-products">{''.join(held_cards)}</div></details><footer><p class="notice">{e(t[14] if active_affiliates else NO_ACTIVE_AFFILIATES[lang])}</p></footer></main><script>{JS}</script></body></html>'''
def write_unified(output,items,deals,en_deals):
 from buying_guides import PATHS as GUIDE_PATHS, LABELS as GUIDE_LABELS, OSMO_PATH, OSMO_LABEL, OSMO_CARD_ID, JETBRAINS_CN_PATH, JETBRAINS_CN_LABEL, write_guides, write_osmo_guide, write_jetbrains_cn_guide
 output=Path(output);trans=json.loads((Path(__file__).parent/'data/deal_localizations.json').read_text())
 feeds=list(deals.get('feed',[]))+list(en_deals.get('feed',[]))
 has_osmo_card=False
 for lang,path in PATHS.items():
  dest=output/path.strip('/');dest.mkdir(exist_ok=True,parents=True)
  page=catalogue(lang,feeds,trans,discoveries=True)
  if lang=='zh':
   has_osmo_card=f' id="{OSMO_CARD_ID}"' in page
   page=page.replace('<div class="filters">',f'<p class="notice"><a href="{OSMO_PATH}">{e(OSMO_LABEL)}</a></p><p class="notice"><a href="{JETBRAINS_CN_PATH}">{e(JETBRAINS_CN_LABEL)}</a> · 2026 年 12 月 31 日截止</p><div class="filters">',1)
  (dest/'index.html').write_text(page,encoding='utf-8')
 # Comparison content stays English; do not claim unrelated deal pages are translations.
 for page in [output/'index.html',*output.glob('compare/*/index.html')]:
  text=page.read_text();text=re.sub(r'<header>.*?</header>',nav('en',True),text,flags=re.S)
  text=re.sub(r'<link[^>]+hreflang="ko"[^>]*>','',text)
  text=text.replace('</head>',f'<style>{CSS.split("main{")[0]}</style></head>')
  if page == output/'index.html':
   text=text.replace('<h2 class="section-label">', f'<p class="evergreen-guide"><a lang="en" href="{GUIDE_PATHS["en"]}">{e(GUIDE_LABELS["en"])}</a></p><h2 class="section-label">', 1)
  page.write_text(text,encoding='utf-8')
 # Localized report navigation; article content remains explicitly marked English.
 report_text=(output/'index.html').read_text()
 headings={
 'ko':['소프트웨어 선택 가이드','다음 도구를 고르기 전에.','가격과 활용 범위, 장단점을 비교합니다. 비교글 본문은 영어 원문입니다.','도구 비교'],
 'zh':['软件选择指南','选择下一个工具之前。','比较价格、用途和取舍。比较文章正文为英文。','工具比较'],
 'ja':['ソフトウェア選びのガイド','次のツールを選ぶ前に。','価格、用途、トレードオフを比較。記事本文は英語です。','ツール比較'],
 'es':['Guía para elegir software','Antes de elegir tu próxima herramienta.','Compara precios, usos y limitaciones. Los artículos están en inglés.','Comparativas'],
 'fr':['Bien choisir ses logiciels','Avant de choisir votre prochain outil.','Comparez les prix, les usages et les compromis. Les articles sont en anglais.','Comparatifs']}
 for lang,h in headings.items():
  page=report_text.replace('href="./','href="/').replace('<html lang="en">',f'<html lang="{lang}">')
  page=re.sub(r'<header.*?</header><script>.*?</script>',lambda _:nav(lang,True),page,count=1,flags=re.S)
  catalog_cta={'ko':'상품 목록 보기','zh':'浏览商品目录','ja':'商品一覧を見る','es':'Ver el catálogo de productos','fr':'Voir le catalogue de produits'}
  page=page.replace('href="/deals/">Browse the product catalog',f'href="{PATHS[lang]}">{catalog_cta[lang]}')
  page=page.replace('Notes on choosing software',h[0]).replace('Before you pick<br>the next tool.',h[1]).replace('What it costs, where it fits, and what you give up. Comparisons of developer tools, with pricing examples you can check against your own workload.',h[2]).replace('The comparisons',h[3])
  page=re.sub(r'<link[^>]+rel="alternate"[^>]*>','',page)
  page=re.sub(r'<link rel="canonical"[^>]*>',f'<link rel="canonical" href="https://devteardown.com/reports/{lang}/">',page)
  guide_lang='ko' if lang=='ko' else 'en'
  page=page.replace(f'lang="en" href="{GUIDE_PATHS["en"]}">{e(GUIDE_LABELS["en"])}</a>', f'lang="{guide_lang}" href="{GUIDE_PATHS[guide_lang]}">{e(GUIDE_LABELS[lang])}</a>', 1)
  dest=output/'reports'/lang;dest.mkdir(parents=True,exist_ok=True);(dest/'index.html').write_text(page,encoding='utf-8')
 guide_paths=write_guides(output,feeds)+[write_osmo_guide(output, has_catalog_card=has_osmo_card), write_jetbrains_cn_guide(output)]
 urls=guide_paths+['/']+['/reports/'+k+'/' for k in LANGS if k!='en']+list(PATHS.values())+[f'/compare/{x["slug"]}/' for x in items]
 records=[]
 modified=datetime.date.today().isoformat()
 for path in urls:
  alternates=''.join(f'<xhtml:link rel="alternate" hreflang="{k}" href="https://devteardown.com{v}"/>' for k,v in PATHS.items()) if path in PATHS.values() else ''
  records.append(f'<url><loc>https://devteardown.com{escape(path)}</loc><lastmod>{modified}</lastmod>{alternates}</url>')
 (output/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'+''.join(records)+'</urlset>',encoding='utf-8')

CSS += '.card .official-app-icon img{width:64px;height:64px;aspect-ratio:1;margin:20px auto;object-fit:contain}'
