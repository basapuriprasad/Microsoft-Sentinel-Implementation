import unittest
from ingestion import drain

EVENT = {"id":"e1","timestamp":"2026-01-01T12:00:00Z","type":"login","severity":"low"}

class IngestionTests(unittest.TestCase):
    def test_page_order(self):
        calls = []
        pages = {"a":{"events":[EVENT],"next_cursor":"b","has_more":True},"b":{"events":[],"next_cursor":"c","has_more":False}}
        self.assertEqual(drain(pages.__getitem__,lambda _: calls.append("upload"),lambda c:calls.append(c),"a"),1)
        self.assertEqual(calls,["upload","b","c"])
    def test_failed_upload_does_not_checkpoint(self):
        saved=[]
        def fail(_): raise RuntimeError("upload failed")
        with self.assertRaises(RuntimeError):
            drain(lambda _: {"events":[EVENT],"next_cursor":"b","has_more":False},fail,saved.append,"a")
        self.assertEqual(saved,[])
    def test_cursor_cycle(self):
        with self.assertRaises(ValueError):
            drain(lambda _: {"events":[EVENT],"next_cursor":"a","has_more":True},self.fail,self.fail,"a")
    def test_idle_page(self):
        self.assertEqual(drain(lambda _: {"events":[],"next_cursor":"a","has_more":False},self.fail,self.fail,"a"),0)
    def test_malformed_event(self):
        with self.assertRaises(ValueError):
            drain(lambda _: {"events":[{}],"next_cursor":"b","has_more":False},self.fail,self.fail,"a")
    def test_page_limit(self):
        saved=[]
        self.assertEqual(drain(lambda c: {"events":[EVENT],"next_cursor":str(int(c)+1),"has_more":True},lambda _:None,saved.append,"0",max_pages=3),3)
        self.assertEqual(saved,["1","2","3"])
    def test_checkpoint_failure_stops(self):
        uploaded=[]
        def fail(_): raise RuntimeError("checkpoint conflict")
        with self.assertRaises(RuntimeError):
            drain(lambda _: {"events":[EVENT],"next_cursor":"b","has_more":True},uploaded.append,fail,"a")
        self.assertEqual(len(uploaded),1)

if __name__ == "__main__": unittest.main()
