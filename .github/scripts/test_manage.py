import copy
import importlib.util
import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("manage", Path(__file__).with_name("manage.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
ID = "az_37BASToE"
URL = "https://www.youtube.com/watch?v=" + ID
FIELDS = {"url": URL, "category": "Coin Making", "featured": "Yes"}
class CatalogTests(unittest.TestCase):
    def test_urls(self):
        for url in [URL, "https://youtu.be/"+ID+"?t=5", "https://m.youtube.com/shorts/"+ID,
                    "https://youtube.com/live/"+ID]:
            self.assertEqual(m.video_id(url), ID)
        for url in [URL.replace("youtube.com","youtube.com.example"), URL+"&v="+ID,
                    "https://youtu.be/x", URL.replace("www.", "a@www."), URL.replace("https:", "http:")]:
            with self.assertRaises(ValueError): m.video_id(url)

    def test_lifecycle(self):
        db = {"categories":["Coin Making"], "videos":[]}
        lookup = lambda _: ("Fixture", None)
        with self.assertRaises(ValueError): m.update(db,"add",FIELDS,lookup)
        fields = dict(FIELDS, publication_date="2025-01-01")
        m.update(db,"add",fields,lookup)
        with self.assertRaises(ValueError): m.update(db,"add",fields,lookup)
        db["videos"][0]["playlistId"]="original"
        m.update(db,"edit",dict(fields,title="Changed",featured="Keep current",category="Keep current"),lookup)
        self.assertEqual(db["videos"][0]["playlistId"],"original")
        self.assertEqual(db["videos"][0]["title"],"Changed")
        with self.assertRaises(ValueError): m.update(db,"edit",dict(fields,category="invalid"),lookup)
        m.update(db,"remove",fields)
        self.assertEqual(db["videos"],[])
        with self.assertRaises(ValueError): m.update(db,"remove",fields)

    def test_visibility(self):
        item={"id":ID,"snippet":{"title":"Fixture","channelId":m.CHANNEL,"publishedAt":"2025-01-01"},
              "status":{"privacyStatus":"public"}}
        for status,owner,ok in [("public",m.CHANNEL,True),("private",m.CHANNEL,False),
                                ("unlisted",m.CHANNEL,False),("public","another",False)]:
            row=copy.deepcopy(item)
            row["status"]["privacyStatus"]=status
            row["snippet"]["channelId"]=owner
            with patch.dict(os.environ,YOUTUBE_API_KEY="fixture"), patch.object(m,"fetch",return_value=json.dumps({"items":[row]})):
                if ok:self.assertEqual(m.metadata(ID)[0],"Fixture")
                else:
                    with self.assertRaises(ValueError):m.metadata(ID)
if __name__ == "__main__":
    unittest.main()
