from PyQt5.QtCore import QFileSystemWatcher, QIODevice, QObject, QSaveFile, QTimer, pyqtSignal

from path import SETTINGS_FILE
import json
import math


# ---------- TEST PARAMETERS ----------
NUMBERS = {
    "tests", "nominalCount", "nominalTwist", "twistConstant",
    "twistWheel", "elongation", "length"
}

FIELDS = NUMBERS | {
    "operator", "department", "machine", "lot", "countType",
    "twistUnit", "lengthUnit", "direction", "yarnType", "shift"
}


def finite(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("Non-finite number in settings")
    return number


def display(value):
    if value is None:
        return ""

    if isinstance(value, str):
        return value

    return json.dumps(value)


def convert(key, text, previous):

    if isinstance(previous, bool):
        if text not in ("true", "false"):
            raise ValueError(f"{key} must be true or false")
        return text == "true"

    if isinstance(previous, str):
        return text

    if isinstance(previous, float):
        return finite(text)

    if isinstance(previous, int) or key in NUMBERS:
        try:
            return int(text)
        except ValueError:
            return finite(text)
    return text


# ---------- SETTINGS FILE ----------
class Settings(QObject):
    changed = pyqtSignal(str)

    def __init__(self, parent, path=SETTINGS_FILE):
        super().__init__(parent)

        self.path = path
        self.raw = None
        self.document = {}
        self.values = {}
        self.error = ""

        # Watch settings.json
        self.watcher = QFileSystemWatcher([str(path.parent)], self)
        self.watcher.fileChanged.connect(self.reload)
        self.watcher.directoryChanged.connect(self.reload)

        # Check again if the editor replaces settings.json
        self.retry = QTimer(self)
        self.retry.timeout.connect(self.reload)
        self.retry.start(1000)
        self.reload()

    def snapshot(self):
        return json.dumps({
            "values": self.values,
            "error": self.error
        })

    def reload(self):
        old_settings = self.snapshot()

        try:
            if str(self.path) not in self.watcher.files():
                self.watcher.addPath(str(self.path))

            raw = self.path.read_bytes()
            if raw == self.raw:
                return

            self.raw = raw
            data = json.loads(
                raw.decode("utf-8-sig"),
                parse_constant=finite,
                parse_float=finite
            )

            if not isinstance(data, dict) or not isinstance(data.get("test_parameters", {}), dict):
                raise ValueError("Expected a JSON object with a test_parameters object")

            params = data.get("test_parameters", {})
            values = {}

            for key in FIELDS:
                if key not in params:
                    print(f"Warning: missing test_parameters.{key}")
                    continue

                if isinstance(params[key], (list, dict)):
                    raise ValueError(f"{key} must be a scalar")

                values[key] = display(params[key])

            self.document = data
            self.values = values
            self.error = ""

        except (OSError, ValueError, RecursionError) as error:
            if isinstance(error, OSError):
                self.raw = None
            self.error = f"Cannot load settings.json: {error}"

        new_settings = self.snapshot()

        if old_settings != new_settings:
            self.changed.emit(new_settings)

    def save(self, values, baseline):
        self.reload()

        if self.error:
            raise ValueError(self.error)

        if baseline != self.values:
            raise ValueError("Settings changed. Review the updated fields and confirm again.")

        # Update changed parameters
        params = self.document.get("test_parameters", {}).copy()
        for key in FIELDS:
            if values[key] != baseline.get(key):
                params[key] = convert(key, values[key], params.get(key))

        if params == self.document.get("test_parameters"):
            return params

        # Save settings.json
        data = self.document.copy()
        data["test_parameters"] = params

        json_data = json.dumps(data, indent=4, allow_nan=False).encode("utf-8")
        file = QSaveFile(str(self.path))

        if not file.open(QIODevice.WriteOnly):
            raise OSError(file.errorString())

        if file.write(json_data) != len(json_data) or not file.commit():
            raise OSError(file.errorString())

        self.reload()

        return params
