from model import reconcile, run
import sqlite3
import unittest


class TestModel(unittest.TestCase):
    def test_split(self):
        r = reconcile([(1,100,10,2)],[(1,88)],[(1,40),(1,48)])
        assert len(r) == 1 and r.variance.iloc[0] == 0
        assert r.status.iloc[0] == 'Multiple credits'

    def test_duplicate(self):
        with self.assertRaises(sqlite3.IntegrityError):
            reconcile([(1,100,0,2)]*2,[],[])

    def test_control(self):
        r = run()
        assert r.records.sum() == 10001
        assert r.loc['Matched','records'] == 9900
        assert r.loc['Missing gateway','absolute_paise'] == 0
        assert r.loc['Unknown reference','net_paise'] == 25800
