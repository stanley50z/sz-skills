import re
import unittest
from pathlib import Path

import setup
import update


ROOT = Path(setup.REPO_ROOT)
SKILLS = ROOT / "skills"


# Compare the linked directories in each catalog section with the installer and updater.
def readme_section(heading: str) -> set[str]:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    body = readme.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]
    return set(re.findall(r"\]\(skills/([a-z0-9-]+)/\)", body))


class SkillCatalogTests(unittest.TestCase):
    def test_catalog_matches_installer_and_updater(self):
        installed = set(setup.discover_skills())
        vendor = set(update.UPSTREAM)
        customized = set(update.PATCHED)

        self.assertLessEqual(customized, vendor)
        self.assertLessEqual(vendor, installed)
        self.assertEqual(installed.intersection(setup.RETIRED_SKILLS), set())
        self.assertEqual(readme_section("My Skills"), installed - vendor)
        self.assertEqual(readme_section("Vendor Skills"), vendor - customized)
        self.assertEqual(readme_section("Vendor Skills (customized)"), customized)

    def test_skill_metadata_matches_directory_and_invocation_policy(self):
        for name in setup.discover_skills():
            with self.subTest(skill=name):
                directory = SKILLS / name
                source = (directory / "SKILL.md").read_text(encoding="utf-8")
                header = re.match(r"---\n(.*?)\n---", source, re.DOTALL)
                self.assertIsNotNone(header)
                fields = header.group(1)
                self.assertRegex(fields, rf"(?m)^name:[ \t]+{re.escape(name)}[ \t]*$")
                self.assertRegex(fields, r"(?m)^description:[ \t]+\S")

                policy = directory / "agents" / "openai.yaml"
                if policy.is_file():
                    self.assertEqual(
                        "disable-model-invocation: true" in fields,
                        "allow_implicit_invocation: false" in policy.read_text(encoding="utf-8"),
                    )

    def test_skill_references_resolve(self):
        for doc in SKILLS.glob("*/*.md"):
            # Fenced examples can link to files in the reader's project.
            source = re.sub(r"^```.*?^```", "", doc.read_text(encoding="utf-8"), flags=re.M | re.S)
            links = re.findall(r"\]\(([^)#:]+\.md)(?:#[^)]*)?\)", source)
            links.extend(re.findall(r"`(\.\./[a-z0-9-]+/SKILL\.md)`", source))
            for target in links:
                with self.subTest(doc=doc.relative_to(ROOT), target=target):
                    self.assertTrue((doc.parent / target).is_file())

    def test_global_instruction_pointers_resolve(self):
        source = (ROOT / "global" / "AGENTS.md").read_text(encoding="utf-8")
        for target in re.findall(r"~/sz-skills/([\w./-]+\.md)", source):
            with self.subTest(target=target):
                self.assertTrue((ROOT / target).is_file())

    def test_ask_matt_routes_to_installed_skills(self):
        source = (SKILLS / "ask-matt" / "SKILL.md").read_text(encoding="utf-8")
        routes = set(re.findall(r"`/([a-z][a-z0-9-]*)", source)) - {"clear", "compact"}
        self.assertTrue(routes)
        self.assertLessEqual(routes, set(setup.discover_skills()))
