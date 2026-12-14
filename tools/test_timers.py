"""Run with python3 tools/test_timers.py before packaging MurderMystery."""

from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src/main/java/plugily/projects/murdermystery"


class FoliaTimers(unittest.TestCase):
    def test_all_game_timers_use_ticks(self):
        for path in SRC.rglob("*.java"):
            source = path.read_text(encoding="utf-8")
            with self.subTest(file=path.name):
                self.assertNotRegex(source, r"getAsyncScheduler\(\)\s*\.(?:runAtFixedRate|runDelayed)")

    def test_visual_task_identity_and_retirement(self):
        arena = (SRC / "arena/Arena.java").read_text(encoding="utf-8")
        self.assertRegex(arena, r"(?s)visualTask = .*?runAtFixedRate\(.+?20L,\s*20L\)")
        self.assertIn("visualTask != null && !visualTask.isCancelled()", arena)
        self.assertIn("visualTask = null;", arena)
        self.assertIn("task.cancel();", arena)
        self.assertRegex(arena, r"(?s)getRegionScheduler\(\).execute\(.+?visualTask == task")
        self.assertNotIn("getOnlinePlayers().forEach", arena)

    def test_entity_timers_do_not_use_zero_periods(self):
        for file in ("events/PluginEvents.java", "handlers/trails/BowTrailsHandler.java"):
            source = (SRC / file).read_text(encoding="utf-8")
            self.assertRegex(source, r"(?s)getScheduler\(\)\.runAtFixedRate\(.+?null,\s*1L,\s*1L\)")
        respawn = (SRC / "arena/ArenaEvents.java").read_text(encoding="utf-8")
        self.assertRegex(respawn, r"(?s)player.getScheduler\(\).runDelayed\(.+?null,\s*5L\)")

    def test_bundled_folia_dependency(self):
        pom = ET.parse(ROOT / "pom.xml")
        versions = [dep.findtext("{*}version") for dep in pom.findall("{*}dependencies/{*}dependency")
                    if dep.findtext("{*}artifactId") == "MiniGamesBox-Classic"]
        self.assertEqual(versions, ["1.4.0-Folia.1"])


if __name__ == "__main__":
    unittest.main()
