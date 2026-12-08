"""Published-page Naver coverage and minimal regeneration invariants."""
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build_seo import Builder

class NaverAnalyticsTests(unittest.TestCase):
    def test_every_sitemap_page_has_one_final_analytics_block(self):
        urls=[e.text for e in ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')]
        self.assertEqual(len(urls),291)
        snippet=(ROOT/'components/naver-analytics.html').read_text()
        for url in urls:
            page=ROOT/urlsplit(url).path.removeprefix('/stepon-website/')/'index.html'
            text=page.read_text()
            self.assertEqual(text.count('<!-- naver-analytics:start -->'),1,page)
            self.assertEqual(text.count('wcs.pstatic.net/wcslog.js'),1,page)
            self.assertEqual(text.count('200eb5bf1562360'),1,page)
            self.assertTrue(text.split('</body>')[0].endswith(snippet),page)

    def test_homepage_sync_is_idempotent_and_rejects_duplicates(self):
        builder=Builder()
        html=(ROOT/'index.html').read_text()
        self.assertEqual(builder.sync_naver_analytics(html),html)
        snippet=builder.naver_analytics()
        with self.assertRaises(ValueError):builder.sync_naver_analytics(html.replace('</body>',snippet+'</body>'))
        with self.assertRaises(ValueError):builder.sync_naver_analytics('<body><script src="wcslog.js"></script></body>')

    def test_generated_manifest_contains_current_html_hashes(self):
        manifest=json.loads((ROOT/'data/seo/generated.json').read_text())
        for name,digest in manifest['files'].items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)

    def test_script_has_no_custom_event_or_input_collection(self):
        script=(ROOT/'components/naver-analytics.html').read_text()
        for forbidden in ('querySelector','FormData','localStorage','dataLayer','link_url','wcs.cnv'):
            self.assertNotIn(forbidden,script)
        self.assertIn("script.referrerPolicy = 'no-referrer'",script)
        self.assertIn('location.search || location.hash',script)
