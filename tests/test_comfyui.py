"""Tests for the optional ComfyUI workflow adapter."""

import unittest

from comfyui_client import ComfyUIError, build_workflow


class ComfyUIWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.template = {
            "6": {"inputs": {"text": "old positive"}},
            "7": {"inputs": {"text": "old negative"}},
            "3": {"inputs": {"seed": 123}},
        }

    def test_prompts_are_inserted_without_mutating_template(self):
        result = build_workflow(
            self.template, "A dark bedroom", "blurry", "6", "7"
        )
        self.assertEqual(result["6"]["inputs"]["text"], "A dark bedroom")
        self.assertEqual(result["7"]["inputs"]["text"], "blurry")
        self.assertEqual(result["3"]["inputs"]["seed"], 123)
        self.assertEqual(self.template["6"]["inputs"]["text"], "old positive")

    def test_missing_node_is_rejected(self):
        with self.assertRaises(ComfyUIError):
            build_workflow(self.template, "positive", "negative", "99", "7")

    def test_node_without_text_input_is_rejected(self):
        with self.assertRaises(ComfyUIError):
            build_workflow(self.template, "positive", "negative", "3", "7")


if __name__ == "__main__":
    unittest.main()
