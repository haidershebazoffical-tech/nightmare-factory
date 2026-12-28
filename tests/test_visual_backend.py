import unittest

from visual_backend import BackendReadiness, MockVisualBackend, VisualJob


class VisualJobTests(unittest.TestCase):
    def test_valid_job_is_serializable_by_mock_backend(self):
        job = VisualJob(
            prompt="A silhouette slowly appears at the end of a dark corridor",
            language="it",
            duration_seconds=8,
            continuity_id="shadow-entity-01",
        )
        receipt = MockVisualBackend().submit(job)
        self.assertEqual(receipt["status"], "mock_queued")
        self.assertIsNone(receipt["output_uri"])
        self.assertFalse(receipt["production_usable"])
        self.assertEqual(receipt["job"]["continuity_id"], "shadow-entity-01")

    def test_empty_prompt_is_rejected(self):
        with self.assertRaises(ValueError):
            VisualJob(prompt=" ", language="it", duration_seconds=8).validate()

    def test_unsupported_language_is_rejected(self):
        with self.assertRaises(ValueError):
            VisualJob(prompt="A dark hallway", language="es", duration_seconds=8).validate()

    def test_long_shot_is_rejected(self):
        with self.assertRaises(ValueError):
            VisualJob(prompt="A dark hallway", language="en", duration_seconds=30).validate()

    def test_landscape_output_is_rejected(self):
        with self.assertRaises(ValueError):
            VisualJob(
                prompt="A dark hallway",
                language="en",
                duration_seconds=8,
                resolution="1280x720",
            ).validate()

    def test_backend_requires_every_production_gate(self):
        readiness = BackendReadiness(
            provider_name="unverified-browser-tool",
            has_documented_api=False,
            commercial_rights_verified=False,
            predictable_free_quota=False,
            unattended_execution_authorized=False,
            account_eligibility_verified=False,
        )
        self.assertFalse(readiness.production_ready)
        with self.assertRaises(RuntimeError):
            readiness.require_production_ready()

    def test_fully_verified_backend_passes_gate(self):
        readiness = BackendReadiness(
            provider_name="verified-provider",
            has_documented_api=True,
            commercial_rights_verified=True,
            predictable_free_quota=True,
            unattended_execution_authorized=True,
            account_eligibility_verified=True,
        )
        self.assertTrue(readiness.production_ready)
        readiness.require_production_ready()


if __name__ == "__main__":
    unittest.main()
