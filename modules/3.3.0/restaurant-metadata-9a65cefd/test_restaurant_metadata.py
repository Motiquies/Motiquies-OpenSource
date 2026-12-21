"""Verify the actual candidate and rejection of unreviewed release structures."""

import hashlib
import os
import io
from pathlib import Path
import sys
import unittest
import zipfile


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "release-3.2.3" / "maidsoul-upgrade" / "maid_restaurant-0.2.9.jar"
CANDIDATE = Path(os.environ.get("RESTAURANT_CANDIDATE", str(SOURCE)))
METADATA = "META-INF/neoforge.mods.toml"


class CandidateContract(unittest.TestCase):
    def test_original_matches_reviewed_official_release(self):
        """Assert the local source JAR matches the reviewed official SHA-256."""
        self.assertEqual(
            hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            "cc80278a000b3c7abb91ac923bfebacc60afc7cc7e605d0a63e6eb75373c98a0",
        )

    def test_candidate_expands_versions_and_labels_maintenance_build(self):
        """Assert the candidate expands all placeholders and marks the maintenance version."""
        with zipfile.ZipFile(CANDIDATE) as archive:
            metadata = archive.read(METADATA).decode("utf-8")
            self.assertNotIn("${", metadata)
            self.assertIn('loaderVersion="[1,)"', metadata)
            self.assertIn('versionRange="[21.1.217,)"', metadata)
            self.assertIn('versionRange="[1.21.1]"', metadata)
            self.assertIn('version="0.2.9+motiquies.metadata.1"', metadata)
            self.assertIsNone(archive.testzip())

    def test_every_other_entry_is_unchanged(self):
        """Assert entry order and all non-metadata payloads are byte-identical."""
        with zipfile.ZipFile(SOURCE) as original, zipfile.ZipFile(CANDIDATE) as candidate:
            self.assertEqual(original.namelist(), candidate.namelist())
            for name in original.namelist():
                if name != METADATA:
                    self.assertEqual(original.read(name), candidate.read(name), name)


class RejectionContract(unittest.TestCase):
    def test_unknown_metadata_variable_is_rejected(self):
        """Assert an unreviewed metadata placeholder raises ValueError."""
        from build_restaurant_metadata import expand_metadata

        with zipfile.ZipFile(SOURCE) as archive:
            metadata = archive.read(METADATA).decode("utf-8")
        with self.assertRaises(ValueError):
            expand_metadata(metadata + '\nunknown="${unreviewed}"\n')

    def test_unreviewed_dependency_range_is_rejected(self):
        """Assert a changed dependency version range raises ValueError."""
        from build_restaurant_metadata import expand_metadata

        with zipfile.ZipFile(SOURCE) as archive:
            metadata = archive.read(METADATA).decode("utf-8")
        with self.assertRaises(ValueError):
            expand_metadata(metadata.replace('[1.1.2,)', '[1.0,)'))

    def test_signed_archive_is_rejected(self):
        """Assert archives containing signature entries are rejected."""
        from build_restaurant_metadata import validate_source

        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as archive:
            archive.writestr("META-INF/AUTHOR.SF", "signature")
        with self.assertRaisesRegex(ValueError, "signature"):
            validate_source(data.getvalue())

    def test_unreviewed_release_hash_is_rejected(self):
        """Assert source bytes differing from the pinned release hash are rejected."""
        from build_restaurant_metadata import validate_source

        with self.assertRaisesRegex(ValueError, "SHA256"):
            validate_source(SOURCE.read_bytes() + b"unreviewed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
