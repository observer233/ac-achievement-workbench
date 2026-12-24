import tempfile
import unittest
import uuid
from pathlib import Path
from ubi_sync import cache_account, cycle, GAME_ID


class FakeSdk:
    def __init__(self, account, startup=0, connected=True, quit_result=1):
        self._account=account; self._startup=startup; self._connected=connected; self._quit=quit_result
        self.calls=[]
    def startup(self, game): self.calls.append(('startup',game)); return self._startup
    def connected(self): return self._connected
    def account(self): return str(self._account).encode('ascii')
    def quit(self): self.calls.append(('quit',)); return self._quit


class UbiSyncTests(unittest.TestCase):
    def test_cache_rejects_other_game_or_export(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'spool'; account=uuid.uuid4(); folder=root/str(account); folder.mkdir(parents=True)
            path=folder/'7013.spool'; path.write_bytes(b'cache')
            self.assertEqual(cache_account(path,[root]),account)
            with self.assertRaises(ValueError): cache_account(path,[root.parent])
            other=folder/'13504.spool'; other.write_bytes(b'cache')
            with self.assertRaises(ValueError): cache_account(other,[root])
    def test_success_is_not_server_confirmation(self):
        account=uuid.uuid4(); sdk=FakeSdk(account)
        report=cycle(sdk,account,lambda _:None)
        self.assertEqual(sdk.calls,[('startup',GAME_ID),('quit',)])
        self.assertTrue(report['account_match']); self.assertEqual(report['quit'],1)
        self.assertFalse(report['server_confirmed'])
    def test_rejected_start_has_no_quit(self):
        account=uuid.uuid4(); sdk=FakeSdk(account,startup=7)
        report=cycle(sdk,account,lambda _:None)
        self.assertIsNone(report['quit']); self.assertEqual(sdk.calls,[('startup',GAME_ID)])
    def test_mismatch_still_closes_owned_session(self):
        account=uuid.uuid4(); sdk=FakeSdk(uuid.uuid4())
        report=cycle(sdk,account,lambda _:None)
        self.assertFalse(report['account_match']); self.assertEqual(report['quit'],1); self.assertIn('error',report)
    def test_offline_still_closes_owned_session(self):
        account=uuid.uuid4(); sdk=FakeSdk(account,connected=False)
        report=cycle(sdk,account,lambda _:None)
        self.assertFalse(report['connected']); self.assertEqual(report['quit'],1)
    def test_unsuccessful_quit(self):
        account=uuid.uuid4(); sdk=FakeSdk(account,quit_result=0)
        report=cycle(sdk,account,lambda _:None)
        self.assertEqual(report['quit'],0); self.assertFalse(report['server_confirmed'])
