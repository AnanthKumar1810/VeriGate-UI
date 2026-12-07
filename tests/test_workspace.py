import tempfile
import unittest
from pathlib import Path
from verigate.workspace import Workspace

class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = Workspace(Path(self.temp.name) / 'state.db')
    def tearDown(self):
        self.temp.cleanup()
    def test_gates_execution_and_persistence(self):
        state = self.store.apply('a')
        r = next(r for r in state['records'] if not r['approval'])
        with self.assertRaises(ValueError):
            self.store.apply('a', {'action':'execute','id':r['id']})
        self.store.apply('a', {'action':'approval','id':r['id'],'value':True})
        self.store.apply('a', {'action':'security','id':r['id'],'value':True})
        state = self.store.apply('a', {'action':'execute','id':r['id']})
        done = next(x for x in state['records'] if x['id']==r['id'])
        self.assertTrue(done['complete'])
        self.assertFalse(done['eligible'])
        other = Workspace(self.store.path).apply('a')
        self.assertEqual(other, state)
        for action in ('execute','approval','security'):
            with self.assertRaises(ValueError):
                self.store.apply('a', {'action':action,'id':r['id'],'value':False})
    def test_isolation_create_and_reset(self):
        self.store.apply('a', {'action':'create','domain':'finance','name':'Test vendor'})
        self.assertEqual(len(self.store.apply('a')['records']),8)
        self.assertEqual(len(self.store.apply('b')['records']),7)
        self.assertEqual(len(self.store.apply('a',{'action':'reset'})['records']),7)
        for bad in ({'action':'nope'},{'action':'create','domain':'bad','name':'abc'},{'action':'create','domain':'cloud','name':' '},{'action':'security','id':'missing','value':True},{'action':'security','id':'REL-401','value':'false'}):
            with self.assertRaises(ValueError):self.store.apply('a',bad)
