import tempfile
import os
import unittest
from pathlib import Path
from unittest.mock import patch
import ac_workbench as w


class SpoolTests(unittest.TestCase):
    def test_roundtrip_with_variable_length(self):
        rows=[w.Record(1,1750000000),w.Record(127,1750000001),w.Record(140,1750000002)]
        b=b''.join(w.encode_record(r) for r in rows)
        self.assertEqual(len(b),37)
        self.assertEqual(w.parse_spool(b),rows)

    def test_append_and_preserve_bytes(self):
        old=w.encode_record(w.Record(1,1700000000))
        result=w.build_spool(old,{57:1750000000,140:1750000001})
        self.assertTrue(result.startswith(old))
        self.assertEqual(w.parse_spool(result),[w.Record(1,1700000000),w.Record(57,1750000000),w.Record(140,1750000001)])

    def test_change_timestamp_requires_explicit_flag(self):
        old=w.encode_record(w.Record(1,1700000000))
        with self.assertRaises(ValueError):w.build_spool(old,{1:1750000000})
        self.assertEqual(w.parse_spool(w.build_spool(old,{1:1750000000},True)),[w.Record(1,1750000000)])

    def test_corruption_stops(self):
        b=w.encode_record(w.Record(1,1700000000))
        for broken in (b[:-1],b'\xff'+b,b+b'\x00',bytes([10,100])+b[2:]):
            with self.assertRaises(ValueError):w.parse_spool(broken)

    def test_export_backup_and_apply_disposable_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);p=d/'7013.spool';old=w.encode_record(w.Record(1,1700000000));p.write_bytes(old)
            with patch.object(w,'OUTPUT',d/'exports'):
                folder,new=w.make_export(p,old,{2:1750000000},False)
                self.assertEqual(p.read_bytes(),old)
                self.assertEqual((folder/'original.spool.bak').read_bytes(),old)
                self.assertEqual((folder/p.name).read_bytes(),new)
                w.apply_local(p,old,new)
                self.assertEqual(p.read_bytes(),new)
                with self.assertRaises(ValueError):w.apply_local(p,old,new)


class CatalogTests(unittest.TestCase):
    def test_id_pattern_not_list_order(self):
        self.assertEqual(w.numeric_id('ACRevelations_Ach_12'),12)
        self.assertEqual(w.numeric_id('ACShadows_Ach_57'),57)
        self.assertIsNone(w.numeric_id('PROLOGUE'))
        self.assertIsNone(w.numeric_id('ACH_1'))
        self.assertEqual(w.numeric_id('067',582160),67)
        self.assertEqual(w.numeric_id('093',812140),93)
        self.assertIsNone(w.numeric_id('067',3159330))

    def test_public_catalog_exact_ranges(self):
        expected={208480:44,260210:30,277590:12,289650:57,311560:46,368500:56,354380:18,359610:18,359600:17,582160:67,812140:93,911400:84,3035570:61,3751950:49}
        self.assertEqual({app:len(w.public_catalog(app)) for app in expected},expected)
        self.assertNotIn(32,[r['id'] for r in w.public_catalog(208480)])
        self.assertTrue(all(r['id'] is not None for app in expected for r in w.public_catalog(app)))

    def test_duplicate_candidates_are_not_assigned(self):
        rows=[{'api':'A','id':1},{'api':'B','id':1}]
        self.assertTrue(all(r['id'] is None for r in w.unique_achievements(rows)))

    @unittest.skipUnless(os.environ.get('AC_WORKBENCH_TEST_LOCAL') == '1', 'Local data diagnostics are opt-in; CI uses synthetic fixtures.')
    def test_real_local_schema_and_spool_read_only(self):
        result,*_=w.scan()
        for g in w.GAMES:
            info=result[g.appid]
            for p in info['spools']:
                before=p.read_bytes(); records=w.parse_spool(before)
                self.assertEqual(b''.join(map(w.encode_record,records)),before)
                self.assertEqual(p.read_bytes(),before)
            for schema in info['schemas']:
                rows=w.schema_achievements(schema,g.appid)
                self.assertTrue(rows)
                self.assertTrue(all(r['title'] for r in rows))


if __name__=='__main__':unittest.main(verbosity=2)

class SyncObservationTests(unittest.TestCase):
    def test_observe(self):
        import sync_watch as w, ac_workbench as ac
        from pathlib import Path
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'7013.spool'
            def read(): return w.snapshot(p,ac.parse_spool)
            self.assertEqual(read()[0],'missing')
            p.write_bytes(b'bad')
            self.assertEqual(read()[0],'invalid')
            p.write_bytes(ac.build_spool(b'',{93:100,94:101}))
            old=read()
            self.assertEqual(old,read())
            data=ac.build_spool(b'',{93:102,95:103})
            p.write_bytes(data)
            self.assertEqual(w.changes(old[2],read()[2]),([95],[94],[93]))
            self.assertEqual(p.read_bytes(),data)
