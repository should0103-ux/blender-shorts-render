import os, tempfile, unittest, zipfile
from creator_studio.topic_script import TopicScriptStore, clean_transcript

class TopicScriptTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.store=TopicScriptStore(os.path.join(self.tmp.name,"studio.db"))
        self.channel=self.store.register_channel("https://youtube.com/@sample","reference",
            external_channel_id="UC_SAMPLE",identity_status="verified")
        self.video=self.store.upsert_video(self.channel,"abc123","Sample","https://youtube.com/watch?v=abc123")
    def tearDown(self):
        self.store.close(); self.tmp.cleanup()
    def test_channel_registration_is_idempotent_without_id(self):
        a=self.store.register_channel("https://example.com/c","reference")
        b=self.store.register_channel("https://example.com/c","reference")
        self.assertEqual(a,b)
    def test_video_upsert_is_idempotent(self):
        a=self.store.upsert_video(self.channel,"abc123","Changed","https://youtube.com/watch?v=abc123")
        self.assertEqual(a,self.video); self.assertEqual(1,len(self.store.inventory()))
    def test_transcript_hash_deduplication(self):
        a,inserted=self.store.add_transcript(self.video,"Hello world","user_supplied")
        b,inserted_again=self.store.add_transcript(self.video,"Hello world","user_supplied")
        self.assertEqual(a,b); self.assertTrue(inserted); self.assertFalse(inserted_again)
    def test_zip_ingest_and_path_traversal_rejection(self):
        path=os.path.join(self.tmp.name,"captions.zip")
        with zipfile.ZipFile(path,"w") as z:
            z.writestr("abc123.en.vtt","WEBVTT\\n\\n00:00:01.000 --> 00:00:02.000\\nHello")
            z.writestr("../escape.txt","unsafe")
        report=self.store.ingest_zip(path,{"abc123.en":"abc123"})
        self.assertEqual(1,report.added); self.assertEqual(1,len(report.rejected))
        again=self.store.ingest_zip(path,{"abc123.en":"abc123"})
        self.assertEqual(1,again.duplicates)
    def test_vtt_cleaning(self):
        self.assertEqual("Hello",clean_transcript("WEBVTT\\n\\n00:00:01.000 --> 00:00:02.000\\n<b>Hello</b>"))

if __name__=="__main__": unittest.main()
