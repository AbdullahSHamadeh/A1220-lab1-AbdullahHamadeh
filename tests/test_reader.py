"""Offline tests. No account, uploads or paid requests are used."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from receipt_reader.fields import parse_fields, sanitize_amount
from receipt_reader.file_io import list_files
from receipt_reader.main import main, process_directory


class Fields(unittest.TestCase):
    def test_grouping_currency_and_zero(self):
        for value, expected in [
            ("AED 1,050.25", 1050.25),
            ("$7.00", 7),
            (0, 0),
            (-2.1, -2.1),
        ]:
            with self.subTest(value=value):
                self.assertEqual(sanitize_amount(value), expected)

    def test_ambiguous_amounts_are_null(self):
        for value in [
            "12,50",
            "1?5.00",
            "1.2.3",
            None,
            True,
            "NaN",
            float("inf"),
            "1,00,000",
            [],
            1.765,
        ]:
            with self.subTest(value=value):
                self.assertIsNone(sanitize_amount(value))

    def test_trims_values_and_discards_extra_fields(self):
        text = '{"vendor":" Cafe ", "note":"discard me", "category":"Meals","amount":"28.50"}'
        self.assertEqual(
            parse_fields(text),
            {"date": None, "vendor": "Cafe", "category": "Meals", "amount": 28.5},
        )

    def test_unrecognized_fields_are_null(self):
        result = parse_fields('{"date":true, "vendor":" ", "category":"Weekend"}')
        self.assertEqual(list(result.values()), [None] * 4)

    def test_invalid_non_object(self):
        for text in ("[]", "not JSON", "null"):
            with self.assertRaises(ValueError):
                parse_fields(text)


class LocalFiles(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        (self.folder / "b.jpg").write_bytes(b"\xff\xd8\xffexample")
        (self.folder / "a.PNG").write_bytes(b"\x89PNG\r\n\x1a\nexample")

    def test_only_visible_matching_images_in_order(self):
        (self.folder / "c.png").write_text("not a PNG")
        (self.folder / "d.csv").write_text("ignore")
        (self.folder / ".hidden.jpg").write_bytes(b"\xff\xd8\xffhidden")
        (self.folder / "subfolder.jpg").mkdir()
        self.assertEqual([n for n, _ in list_files(self.folder)], ["a.PNG", "b.jpg"])

    def test_symlinks_are_not_followed(self):
        try:
            (self.folder / "linked.jpg").symlink_to(self.folder / "b.jpg")
        except OSError:
            self.skipTest("This system does not allow creating symlinks")
        self.assertNotIn("linked.jpg", dict(list_files(self.folder)))

    def test_empty_folder_never_calls_model(self):
        empty = self.folder / "empty"
        empty.mkdir()
        client = Mock()
        with self.assertRaisesRegex(ValueError, "No eligible"):
            process_directory(empty, client=client)
        client.chat.completions.create.assert_not_called()

    def test_mime_types_and_independent_failure(self):
        client = Mock()

        def reply(text):
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=text))]
            )

        action = client.chat.completions.create
        action.side_effect = [reply("malformed"), reply('{"amount":"AED 42.50"}')]
        results = process_directory(self.folder, client=client)
        self.assertIn("error", results["a.PNG"])
        self.assertEqual(results["b.jpg"]["amount"], 42.5)
        urls = [
            c.kwargs["messages"][0]["content"][1]["image_url"]["url"]
            for c in action.call_args_list
        ]
        self.assertTrue(urls[0].startswith("data:image/png;base64,"))
        self.assertTrue(urls[1].startswith("data:image/jpeg;base64,"))

    def test_demo_never_calls_online_path(self):
        stream = io.StringIO()
        with (
            patch("receipt_reader.main.process_directory") as online,
            contextlib.redirect_stdout(stream),
        ):
            self.assertEqual(main(["--demo"]), 0)
            online.assert_not_called()
        result = json.loads(stream.getvalue())
        self.assertEqual(result["sample-cafe.jpg"]["amount"], 28.5)
        self.assertIsNone(result["faded.png"]["amount"])

    def test_folder_requires_explicit_send(self):
        for args in (
            [],
            [str(self.folder)],
            ["--demo", "--send", str(self.folder)],
            ["--demo", str(self.folder)],
        ):
            with (
                patch("receipt_reader.main.process_directory") as online,
                contextlib.redirect_stderr(io.StringIO()),
            ):
                with self.assertRaises(SystemExit) as error:
                    main(args)
                self.assertEqual(error.exception.code, 2)
                online.assert_not_called()


if __name__ == "__main__":
    unittest.main()
