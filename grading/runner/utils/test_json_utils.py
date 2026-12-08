import unittest

from runner.utils.json_utils import load_first_json_object


class LoadFirstJsonObjectTests(unittest.TestCase):
    def test_loads_bare_json_object(self) -> None:
        self.assertEqual(
            load_first_json_object('{"rationale":"ok","is_criteria_true":true}'),
            {"rationale": "ok", "is_criteria_true": True},
        )

    def test_loads_json_object_in_markdown_fence(self) -> None:
        self.assertEqual(
            load_first_json_object(
                '```json\n{"rationale":"ok","is_criteria_true":true}\n```'
            ),
            {"rationale": "ok", "is_criteria_true": True},
        )

    def test_loads_json_object_with_surrounding_text(self) -> None:
        self.assertEqual(
            load_first_json_object(
                'Result:\n```\n{"rationale":"ok","is_criteria_true":false}\n```\nDone.'
            ),
            {"rationale": "ok", "is_criteria_true": False},
        )

    def test_rejects_json_that_is_not_an_object(self) -> None:
        with self.assertRaisesRegex(ValueError, "JSON object"):
            load_first_json_object('["not", "an", "object"]')


if __name__ == "__main__":
    unittest.main()
