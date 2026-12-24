"""Offline tests. Never connect a Steam account or write real achievements."""
import json
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest import mock

import steam_bridge as b


class TestLocalDiscovery(unittest.TestCase):
    def test_vdf_and_login_selection(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"config").mkdir()
            account=b.STEAM64_BASE+101
            (root/"config"/"loginusers.vdf").write_text(
                f'"users" {{ "{account}" {{ "MostRecent" "1" "AccountName" "LOCAL_ONLY" }} }}',encoding="utf-8")
            self.assertEqual(b.login_accounts(root),[{"steamid":account,"recent":True}])
            with mock.patch.object(b,"active_steamid",return_value=account):
                self.assertEqual(b.suggested_account([root]),(account,"active"))
            with mock.patch.object(b,"active_steamid",return_value=None):
                self.assertEqual(b.suggested_account([root]),(account,"recent"))
            self.assertEqual(b.parse_text_vdf('// hi\n"libraryfolders" {"0" {"path" "C:\\\\Steam"}}')["libraryfolders"]["0"]["path"],r"C:\Steam")

    def test_manifest_absent_does_not_create_install(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"steamapps").mkdir()
            self.assertFalse(b.installed(2208920,[root]))
            (root/"steamapps"/"appmanifest_2208920.acf").write_text("fixture")
            self.assertTrue(b.installed(2208920,[root]))

    def test_schema_flags_and_unknown(self):
        schema={"2208920":{"stats":{
            "a":{"bits":{"1":{"name":"locked","permission":2},"2":{"name":"available"}}},
            "b":{"permission":1,"bits":{"3":{"name":"parent_protected"}}},
            "c":{"bits":{"4":{"name":"bad","permission":"unknown"}}}
        }}}
        self.assertEqual(b.schema_permissions(schema,2208920),
            {"locked":2,"available":0,"parent_protected":1,"bad":-1})
        self.assertEqual(b.permission_label(2),"protected")
        self.assertEqual(b.permission_label(None),"unknown")
        self.assertEqual(b.permission_label(0),"client")
        self.assertEqual(b.schema_permissions(schema,201870),{})

    def test_preflight_blocks_protected_unknown_and_existing(self):
        rows=[{"api":"ok","unlocked":False},{"api":"protected","unlocked":False},
              {"api":"old","unlocked":True},{"api":"uncertain","unlocked":None}]
        perm={"ok":0,"protected":2,"old":0,"uncertain":0}
        self.assertEqual(b.choose_targets(rows,["ok"],perm),["ok"])
        for selection in (["protected"],["ok","protected"],["old"],["uncertain"],
            ["missing"],["ok","ok"],[]):
            with self.subTest(selection=selection),self.assertRaises(ValueError):
                b.choose_targets(rows,selection,perm)
        with self.assertRaises(ValueError):b.choose_targets(rows,["ok"],{})

    def test_callback_matches_app_and_user(self):
        sess=object.__new__(b.SteamSession);sess.appid=2208920;sess.expected_id=b.STEAM64_BASE+101
        sess.messages=lambda:[(1101,struct.pack("<Qi4xQ",201870,1,sess.expected_id)),
            (1101,struct.pack("<Qi4xQ",sess.appid,1,sess.expected_id+1)),
            (1101,struct.pack("<Qi4xQ",sess.appid,1,sess.expected_id))]
        self.assertEqual(sess.wait_result(1101,1),1)


@unittest.skipUnless(os.name=="nt","Windows worker")
class TestIsolatedWorker(unittest.TestCase):
    def run_case(self,action,selected,permission):
        active=b.STEAM64_BASE+101
        with tempfile.TemporaryDirectory(prefix="acwb-steam-") as d, tempfile.TemporaryDirectory() as s:
            work=Path(d);steam=Path(s);sdk=steam/"steam_api64.dll";sdk.write_bytes(b"synthetic runtime")
            stats=steam/"appcache"/"stats";stats.mkdir(parents=True)
            fixture={"2208920":{"stats":{"a":{"bits":{"1":{"name":"demo","permission":permission}}}}}}
            (stats/"UserGameStatsSchema_2208920.bin").write_text(json.dumps(fixture))
            req=work/"request.json";res=work/"response.json"
            req.write_text(json.dumps({"appid":2208920,"steamid":active,"sdk":str(sdk),
                "action":action,"selected":selected}))
            session=mock.MagicMock()
            session.__enter__.return_value=session
            session.read.return_value=[{"api":"demo","unlocked":False,"title":"demo","timestamp":None}]
            session.write.return_value={"accepted":["demo"],"rejected":[],"submitted":True,"store_result":1}
            orig=Path.cwd();old_app=os.environ.get("SteamAppId");old_game=os.environ.get("SteamGameId")
            try:
                os.chdir(work)
                with mock.patch.object(b,"looks_like_sdk",return_value=True),mock.patch.object(b,"valve_signed",return_value=True),mock.patch.object(b,"SteamSession",return_value=session):
                    b.run_worker(req,res,[steam],json.loads)
            finally:
                os.chdir(orig)
                for key,val in (("SteamAppId",old_app),("SteamGameId",old_game)):
                    if val is None:os.environ.pop(key,None)
                    else:os.environ[key]=val
            return json.loads(res.read_text()),session.write.call_count

    def test_read_never_writes(self):
        result,calls=self.run_case("read",[],2)
        self.assertTrue(result["ok"])
        self.assertEqual(calls,0)

    def test_protected_never_writes(self):
        result,calls=self.run_case("apply",["demo"],2)
        self.assertFalse(result["ok"])
        self.assertEqual(calls,0)

    def test_client_permission_dispatch_and_callback(self):
        result,calls=self.run_case("apply",["demo"],0)
        self.assertTrue(result["ok"])
        self.assertEqual(calls,1)
        self.assertEqual(result["write"]["store_result"],1)


if __name__=="__main__":unittest.main()
