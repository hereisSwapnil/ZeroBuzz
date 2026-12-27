import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ml.anonymizer import anonymize_text
from ml.datasets import _split_train_val, load_device_history
from ml.features import normalize_template_key
from ml.training.solver import fit


class TrainingTests(unittest.TestCase):
    def test_redaction_is_stable(self):
        value = anonymize_text("Hey Test user@example.com 9876543210")
        self.assertEqual(value, anonymize_text(value))
        self.assertNotIn("example.com", value)
        self.assertNotIn("9876543210", value)

    def test_correction_wins_and_unlabeled_history_is_excluded(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            row = {"title": "Example", "text": "repeat"}
            (path / "app.json").write_text(json.dumps({
                "records": [dict(row, corrected_label=1, timestamp=2)],
                "history": [dict(row, title="Auto", is_blocked=True)],
            }))
            (path / "past.json").write_text(json.dumps([
                dict(row, label=0), dict(row, corrected_label=0, timestamp=1),
                dict(row, title="Unknown", is_blocked=False),
            ]))
            records = load_device_history(folder, path / "missing")
            self.assertEqual([r["label"] for r in records], [1])

    def test_split_and_reproducibility(self):
        rows = [dict(title=name, text=str(i), label=label)
                for label, names in enumerate([("meeting", "lunch", "message"), ("sale", "discount", "offer")])
                for name in names for i in range(5)]
        correction = dict(title="sale", text="9", label=0, corrected=True)
        train, validation = _split_train_val(rows + [correction], 0.2, 42)
        self.assertIn(correction, train)
        def keys(items):
            return {normalize_template_key(r["title"], r["text"]) for r in items}
        self.assertTrue(keys(train).isdisjoint(keys(validation)))
        self.assertEqual(fit(train, validation), fit(train, validation))
