import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
MANIFEST = """\
@aicp v=0.5.0 id=sample kind=cli
@development as_of=2026-12-02 cross_module_change_share_30d=0.20 line_coverage=unknown test_construct_validity_share=0.75 evidence="Git history, 8 of 40 eligible commits. Behavioral review, 18 of 24 audited scenarios." reason="No coverage report"
@entropy change_entropy_30d=0.75 module_size_entropy=0 evidence="Git history and source lines"
@coupling module_edges=0 module_density=na cyclic_module_share=0 max_fan_out=0 evidence="Source imports" reason="Only one source module"
@deployment runtime_components=4 deployable_units=4 independent_unit_share=1 cross_process_component_share=0 ci_cd_unit_share=0.75 evidence="Release configuration and CI/CD jobs for 3 of 4 units"
@modularity modules=1 largest_module_share=1 boundary_crossing_share=na evidence="Source files" reason="No dependency edges"
"""


class IndicatorSchemaTest(unittest.TestCase):
    def test_required_records_and_fields_in_cli(self):
        manifest = MANIFEST
        cases = [(manifest, None)]
        for directive in ("development", "entropy", "coupling", "deployment", "modularity"):
            pattern = rf"^@{directive} .*\n"
            record = re.search(pattern, manifest, re.MULTILINE)[0]
            cases.extend([
                (manifest.replace(record, ""), f"expected exactly one @{directive} record"),
                (manifest + record, f"expected exactly one @{directive} record"),
            ])

        cases.extend([
            (manifest.replace("cross_module_change_share_30d=0.20", "commits_30d=40 active_days_30d=8"),
             "@development requires cross_module_change_share_30d"),
            (manifest.replace("cross_module_change_share_30d=0.20", "cross_module_change_share_30d=-0.01"),
             "invalid cross_module_change_share_30d"),
            (manifest.replace("cross_module_change_share_30d=0.20", "cross_module_change_share_30d=1.01"),
             "invalid cross_module_change_share_30d"),
            (manifest.replace("as_of=2026-12-02", "as_of=2026-02-30"), "invalid as_of"),
            (manifest.replace(" test_construct_validity_share=0.75", ""),
             "@development requires test_construct_validity_share"),
            (manifest.replace("test_construct_validity_share=0.75", "test_construct_validity_share=1.01"),
             "invalid test_construct_validity_share"),
            (manifest.replace("largest_module_share=1", "largest_module_share=1.01"),
             "invalid largest_module_share"),
            (manifest.replace("largest_module_share=1", "largest_module_share=int:0.5"),
             "invalid largest_module_share"),
            (manifest.replace(" ci_cd_unit_share=0.75", ""), "@deployment requires ci_cd_unit_share"),
            (manifest.replace("ci_cd_unit_share=0.75", "ci_cd_unit_share=1.01"),
             "invalid ci_cd_unit_share"),
            (manifest.replace('evidence="Source files"', 'evidence=" "'), "invalid evidence"),
            (re.sub(r' reason="[^"]*"', "", manifest),
             "@development requires reason for unknown or na"),
            (manifest.replace("largest_module_share=1", "largest_module_share=float:1.0"), None),
        ])

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.aicp"
            for index, (content, error) in enumerate(cases):
                with self.subTest(error=error, case=index):
                    path.write_text(content, encoding="utf-8")
                    result = subprocess.run(
                        [sys.executable, str(ROOT / "checker.py"), str(path)],
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(result.returncode, int(error is not None), result.stderr)
                    if error is not None:
                        self.assertIn(error, result.stderr)


if __name__ == "__main__":
    unittest.main()
