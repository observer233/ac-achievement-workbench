import unittest
from pathlib import Path
import json
from unittest.mock import patch
import achievement_localization as loc
import ac_workbench as w


class LocalizationTests(unittest.TestCase):
    def test_official_translation_preferred_and_title_preserved(self):
        row={'api':'test',**loc.fields(1,'test','Original Title','','','Complete Sequence 9.','官方说明','')}
        self.assertEqual(loc.display(row)['title'],'Original Title')
        self.assertEqual(loc.display(row)['description'],'官方说明')
        self.assertEqual(loc.display(row,'en')['description'],'Complete Sequence 9.')
        self.assertEqual(row['description_source'],'official-zh')

    def test_revelations_no_chinese_title(self):
        row={'api':'ACRevelations_Ach_12',**loc.fields(201870,'ACRevelations_Ach_12','The Early Years','','','Complete Desmond Sequence 1.')}
        self.assertEqual(loc.display(row)['title'],'The Early Years')
        self.assertEqual(loc.display(row)['description'],'完成戴斯蒙德序列 1。')
        self.assertEqual(row['description_source'],'community-zh')

    def test_same_title_different_game(self):
        india=loc.fields(359610,'x','Gone In A Flash','','','Have 100 enemies pass by you whilst using Helix Blend.')
        russia=loc.fields(359600,'x','Gone In A Flash','','','Use Helix Blade on 25 enemies.')
        self.assertNotEqual(india['description_zh'],russia['description_zh'])
        self.assertIn('100',india['description_zh']);self.assertIn('25',russia['description_zh'])

    def test_online_joins_exact_api_and_preserves_english_name(self):
        def fetch(app,lang):
            return {'B':{'localized_name':'Name B','localized_desc':'An unfamiliar task'},'A':{'localized_name':'Name A','localized_desc':'Complete Sequence 1.'}} if lang=='english' else {'A':{'localized_name':'Name A','localized_desc':'完成第一章'},'B':{'localized_name':'Name B','localized_desc':'An unfamiliar task'}} if lang=='schinese' else {'B':{'localized_name':'名稱 B','localized_desc':'完成任務'}}
        rows={r['api']:r for r in loc.public_fields(1,fetch)}
        self.assertEqual(loc.display(rows['A'])['title'],'Name A')
        self.assertEqual(rows['A']['description_zh'],'完成第一章')
        self.assertTrue(loc.han(rows['B']['description_zh']))
        self.assertEqual(rows['B']['description_source'],'official-tw')

    def test_live_merge_does_not_modify_mapping_or_state(self):
        live={'api':'x','id':9,'unlocked':False,'timestamp':None,'title':'Old','description':'Old'}
        meta={'api':'x','id':100,'unlocked':True,'timestamp':22,'title_en':'Name','description_zh':'达成条件'}
        row=loc.merge_display(live,meta,'zh')
        self.assertEqual((row['id'],row['unlocked'],row['timestamp']),(9,False,None))
        self.assertEqual(row['description'],'达成条件')

    def test_missing_source_does_not_fake_translation(self):
        row={'api':'new',**loc.fields(1,'new','New','','','Unrecognized condition.')}
        self.assertFalse(row['description_zh'])
        self.assertIn('Unrecognized condition.',loc.display(row)['description'])

    def test_bundled_four_games_full_coverage(self):
        data=json.loads(w.SEED.read_text(encoding='utf-8'))
        counts={'201870':48,'242050':60,'2208920':94,'3159330':75}
        for app,count in counts.items():
            rows=data[app];self.assertEqual(len(rows),count)
            self.assertEqual(len({r['api'] for r in rows}),count)
            self.assertTrue(all(loc.han(r['description_zh']) for r in rows))
            self.assertTrue(all(r['description_en'] for r in rows))
        self.assertTrue(all(not r['title_zh'] for r in data['201870']))

if __name__=='__main__':unittest.main()
