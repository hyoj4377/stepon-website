"""Phone-only conversion regression tests. No external protocol or network calls."""
import json,re,sys,unittest
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build_seo import Builder
class Document(HTMLParser):
 def __init__(self,s):super().__init__();self.links=[];self.fields=[];self.feed(s)
 def handle_starttag(self,t,a):
  d=dict(a)
  if t=='a':self.links.append(d)
  if t in {'input','textarea','form'} or d.get('contenteditable')=='true':self.fields.append(t)
class PhoneConsultTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.urls=[x.text for x in ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')]
 def test_all_pages_have_only_expected_tel_and_no_forms_or_sms(self):
  self.assertEqual(len(self.urls),291)
  for u in self.urls:
   p=ROOT/urlsplit(u).path.removeprefix('/stepon-website/')/'index.html';s=p.read_text();doc=Document(s)
   self.assertEqual(doc.fields,[],p)
   phones=[a['href'] for a in doc.links if a.get('href','').startswith('tel:')]
   self.assertTrue(phones,p);self.assertEqual(set(phones),{'tel:01043776964'},p)
   self.assertNotIn('sms:',s);self.assertNotIn('sscoaching.co.kr',s)
   self.assertEqual(s.count('<!-- phone-consult:start -->'),1,p)
   self.assertEqual(s.count('assets/phone-consultation/phone.js'),1,p)
 def test_channel_config_has_no_external_landing(self):
  site=json.loads((ROOT/'data/seo/site.json').read_text())
  for k in ['consultation_url','visit_url','online_url','phone_uri']:self.assertEqual(site[k],'tel:01043776964')
  self.assertEqual(site['phone'],'010-4377-6964')
 def test_new_code_does_not_store_collect_or_transmit_data(self):
  s=(ROOT/'assets/phone-consultation/phone.js').read_text()
  for term in ['localStorage','sessionStorage','document.cookie','fetch(','XMLHttpRequest','sendBeacon','clipboard.read','FormData','gtag(','wcs_do(','sms:','TEMPLATE']:
   self.assertNotIn(term,s)
 def test_homepage_sync_is_idempotent(self):
  b=Builder();s=(ROOT/'index.html').read_text()
  self.assertEqual(b.sync_naver_analytics(b.sync_phone_consult(s)),s)
  with self.assertRaises(ValueError):b.sync_phone_consult(s.replace('</body>',b.phone_consult()+'</body>'))
 def test_copy_is_plain_noneditable_number(self):
  s=(ROOT/'components/phone-consult.html').read_text()
  self.assertIn('data-phone-number',s);self.assertIn('data-phone-copy',s)
  self.assertNotIn('role="dialog"',s);self.assertNotIn('<dialog',s)
  self.assertNotIn('{{consultation_url}}',s)
 def test_floating_copy_and_existing_visibility_controller(self):
  for name in ['floating-consult.html','floating-consult-home.html']:
   s=(ROOT/'components'/name).read_text();self.assertIn('data-phone-copy',s);self.assertIn('{{kakao_url}}',s);self.assertIn('{{phone_uri}}',s)
  s=(ROOT/'components/floating-consult-home.html').read_text()
  self.assertIn('},160)',s);self.assertIn("document.querySelector('#trial a.button[data-consult]')",s)
