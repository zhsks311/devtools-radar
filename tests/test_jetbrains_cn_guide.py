from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from buying_guides import JETBRAINS_CN_PATH, JETBRAINS_CN_SOURCE, write_jetbrains_cn_guide


class JetBrainsChinaGuideTest(unittest.TestCase):
    def test_storefront_price_does_not_claim_checkout(self):
        with TemporaryDirectory() as directory:
            self.assertEqual(write_jetbrains_cn_guide(directory), JETBRAINS_CN_PATH)
            html = (Path(directory) / JETBRAINS_CN_PATH.strip('/') / 'index.html').read_text()
        for evidence in ('lang="zh-CN"', f'https://devteardown.com{JETBRAINS_CN_PATH}',
                         '¥825 / 年', '¥1,650', '2026-12-31', '不是结算实付金额',
                         'item=P:N:II:Y', 'item=P:N:PC:Y', 'item=P:N:ALL:Y',
                         JETBRAINS_CN_SOURCE):
            self.assertIn(evidence, html)
        self.assertNotIn('hreflang', html)
