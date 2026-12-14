from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

from buying_guides import OSMO_CARD_ID, OSMO_PATH, OSMO_V1, OSMO_V2, osmo_cn_guide
from site_i18n import write_unified
from site_seo import alternates_for


class OsmoGuideTests(unittest.TestCase):
    def test_dated_prices_and_exact_links(self):
        html = osmo_cn_guide()
        self.assertIn('lang="zh-CN"', html)
        self.assertIn('datetime="2026-12-14"', html)
        self.assertIn('不是当前结算价', html)
        for sku, url in [('194091', OSMO_V1), ('261772', OSMO_V2)]:
            self.assertIn('vid=' + sku, url)
            self.assertIn(url.replace('&', '&amp;'), html)
        self.assertNotIn('rel="sponsored"', html)
        self.assertNotIn('<s>', html)
        self.assertEqual(alternates_for(OSMO_PATH), {})

    def test_route_in_catalog_and_sitemap(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root/'index.html').write_text('<main><h2 class="section-label">The comparisons</h2></main>')
            write_unified(root, [], {'feed': []}, {'feed': []})
            self.assertTrue((root/OSMO_PATH.strip('/')/'index.html').is_file())
            html = (root/OSMO_PATH.strip('/')/'index.html').read_text()
            self.assertIn('href="/zh/">浏览商品目录', html)
            self.assertNotIn(f'#{OSMO_CARD_ID}', html)
            self.assertIn(f'href="{OSMO_PATH}"', (root/'zh/index.html').read_text())
            self.assertNotIn(f'href="{OSMO_PATH}"', (root/'ko/index.html').read_text())
            xml = ElementTree.parse(root/'sitemap.xml')
            self.assertEqual(sum(n.text == 'https://devteardown.com'+OSMO_PATH for n in xml.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')), 1)

    def test_fragment_is_used_when_card_is_rendered(self):
        from site_i18n import catalogue

        def sample_catalogue(lang, *args, **kwargs):
            page = catalogue(lang, *args, **kwargs)
            if lang == 'zh':
                return page.replace('</main>', f'<article id="{OSMO_CARD_ID}"></article></main>', 1)
            return page

        with TemporaryDirectory() as temp, patch('site_i18n.catalogue', side_effect=sample_catalogue):
            root = Path(temp)
            (root/'index.html').write_text('<main></main>')
            write_unified(root, [], {'feed': []}, {'feed': []})
            catalog_html = (root/'zh/index.html').read_text()
            guide_html = (root/OSMO_PATH.strip('/')/'index.html').read_text()
            self.assertIn(f'<article id="{OSMO_CARD_ID}">', catalog_html)
            self.assertIn(f'href="/zh/#{OSMO_CARD_ID}"', guide_html)
