import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from PyQt5.QtTest import QTest, QSignalSpy
from app import QApplication, MainWindow
from classes import database, bridge
from classes.settings import FIELDS, NUMBERS, Settings, display


class SyncTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.application = QApplication.instance() or QApplication([])

    def javascript(self, script):
        result = []
        self.window.view.page().runJavaScript(script, result.append)
        for _ in range(100):
            QTest.qWait(10)
            if result:
                return result[0]
        self.fail("JavaScript timeout")

    def expect(self, expression, expected):
        for _ in range(100):
            actual = self.javascript(expression)
            if actual == expected:
                return
            QTest.qWait(25)
        self.assertEqual(actual, expected)

    def test_login_session(self):
        self.window = MainWindow()
        self.expect("!$('login').hidden", True)

        self.javascript("$('username').value = 'admin'; $('password').value = 'wrong'; submit.click()")
        self.expect("!$('login-error').hidden", True)
        self.assertFalse(self.window.bridge.isLoggedIn())

        self.javascript("$('password').value = 'admin123'; submit.click()")
        self.expect("!$('application').hidden", True)

        loaded = QSignalSpy(self.window.view.loadFinished)
        self.window.view.reload()
        self.assertTrue(loaded.wait(5000))
        self.expect("!$('application').hidden", True)

        self.window.close()
        self.window.deleteLater()
        QTest.qWait(50)

        self.window = MainWindow()
        self.expect("!$('login').hidden", True)
        self.assertFalse(self.window.bridge.isLoggedIn())
        self.window.close()
        self.window.deleteLater()
        QTest.qWait(50)

    def test_sync(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            params = {key: 7 if key in NUMBERS else key.upper() for key in FIELDS}
            doc = {"test_parameters": params}
            path.write_text(json.dumps(doc))
            with patch.object(bridge, "Settings", lambda parent: Settings(parent, path)), \
                    patch.object(database, "DB_PATH", Path(directory) / "test.db"):
                database.create_tables()
                self.window = MainWindow()
                read = "Object.fromEntries(controls.map(f=>[f.name,f.value]))"
                self.expect("typeof baseline === 'object' && baseline !== null", True)
                self.expect(read, {k: display(v) for k, v in params.items()})
                original = params.copy()
                for key, value in original.items():
                    params[key] = value + 1 if isinstance(value, (float, int)) else value + "x"
                params.update(operator=False, nominalCount=12.25)
                doc["extra"] = [True, 42]
                replacement = path.with_suffix(".tmp")
                replacement.write_text(json.dumps(doc))
                replacement.replace(path)
                self.expect(read, {k: display(v) for k, v in params.items()})
                path.write_text("{")
                self.expect("settingsError.hidden", False)
                self.expect(read, {k: display(v) for k, v in params.items()})
                self.javascript("$('confirm-parameters').click()")
                self.expect("saving", False)
                self.assertEqual(path.read_text(), "{")
                del params["shift"]
                params["unknown"] = "keep"
                path.write_text(json.dumps(doc))
                self.expect("settingsError.hidden", True)
                self.expect("fields.shift.value", "")
                self.javascript("fields.machine.value='draft'")
                params["lot"] = "changed"
                path.write_text(json.dumps(doc))
                self.expect("fields.lot.value", "changed")
                self.expect("fields.machine.value", "draft")
                original.update(operator=True, nominalCount=9.75)
                self.javascript("populate(" + json.dumps({k: display(v) for k,v in original.items()}) +
                                "); $('confirm-parameters').click()")
                self.expect("!!confirmed", True)
                self.assertEqual(json.loads(path.read_bytes()), dict(doc, test_parameters=dict(original, unknown="keep")))
                stamp = path.stat().st_mtime_ns
                self.javascript("$('edit-parameters').click(); $('confirm-parameters').click()")
                self.expect("!!confirmed", True)
                self.assertEqual(path.stat().st_mtime_ns, stamp)
                doc["test_parameters"] = dict(original, machine="new machine")
                path.write_text(json.dumps(doc))
                self.expect("fields.machine.value", "new machine")
                self.expect("confirmed", None)
                self.window.close()
                self.window.deleteLater()
                QTest.qWait(50)
