import base64,hashlib,tempfile,unittest
from pathlib import Path
import publish
class PersonalTests(unittest.TestCase):
 def test_publish_update_and_remove(self):
  with tempfile.TemporaryDirectory() as d:
   ident='a'*32;raw=base64.b64encode(b'vless://fixture\n')+b'\n'
   manifest={'version':1,'subscriptions':[{'id':ident,'revision':hashlib.sha256(raw).hexdigest()}]}
   import json
   def fetch(url):return json.dumps(manifest).encode() if url.endswith('public-subscriptions') else raw
   self.assertEqual(publish.publish_personal(d,fetch),1)
   def cached(url):
    self.assertTrue(url.endswith('public-subscriptions'));return json.dumps(manifest).encode()
   publish.publish_personal(d,cached)
   p=Path(d)/'personal';(p/'keep.txt').write_text('keep')
   manifest['subscriptions']=[];publish.publish_personal(d,fetch)
   self.assertFalse((p/(ident+'.txt')).exists());self.assertTrue((p/'keep.txt').exists())
 def test_invalid_manifest_preserves_files(self):
  import json
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'personal';p.mkdir();old=p/('b'*32+'.txt');old.write_text('old')
   for item in ({'id':'../escape','revision':'a'*64},{'id':'a'*32,'revision':'b'*64}):
    def fetch(url):return json.dumps({'version':1,'subscriptions':[item]}).encode() if url.endswith('public-subscriptions') else b'wrong'
    with self.assertRaises(ValueError):publish.publish_personal(d,fetch)
    self.assertEqual(old.read_text(),'old')
