"""417: 며칠 동안 숫자 출처 경고와 판정 데이터 경고가 한 번도 사용자에게 올라가지 않았다.
세션 시작 알림이 확인하지 않은 경고 수를 주고, 보고 모양에 '남은 경고' 줄을 둔다.
표준 라이브러리 unittest만 사용한다."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from _studio import SAMPLE, STUDIO, claude

TELL = STUDIO / "references/telling-the-user.md"


def context(out):
    return json.loads(out)["hookSpecificOutput"]["additionalContext"]


def strip_acks(node):
    if isinstance(node, dict):
        node.pop("acknowledged", None)
        for v in node.values():
            strip_acks(v)
    elif isinstance(node, list):
        for v in node:
            strip_acks(v)


class StartSaysWhatIsLeft(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="studio-417-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        shutil.copytree(SAMPLE, self.root, dirs_exist_ok=True)
        patch = mock.patch.object(claude, "STATE_DIR", self.root.parent / f"{self.root.name}-state")
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(shutil.rmtree, self.root.parent / f"{self.root.name}-state", ignore_errors=True)

    def start(self, session="s417"):
        code, out, err = claude.session_start(json.dumps({"session_id": session, "source": "startup"}), self.root)
        self.assertEqual((code, err), (0, ""))
        return context(out)

    def test_clean_project_has_no_warning_line(self):
        self.assertNotIn("확인하지 않은 경고", self.start())

    def test_unacknowledged_check_warnings_are_counted(self):
        for f in (self.root / "data").glob("*.json"):
            data = json.loads(f.read_text(encoding="utf-8"))
            strip_acks(data)
            f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        line = self.start()
        self.assertIn("확인하지 않은 경고", line)
        self.assertIn("check", line)
        self.assertIn("남은 경고", line)          # 보고 모양을 가리킨다

    def test_untagged_numbers_in_design_are_counted(self):
        (self.root / "design/content").mkdir(parents=True, exist_ok=True)
        (self.root / "design/content/skills.md").write_text("# 스킬\n\n검의 피해는 30이고 대기는 10초다.\n", encoding="utf-8")
        line = self.start()
        self.assertIn("숫자 출처", line)

    def untagged(self, text="검의 피해는 30이고 대기는 10초다.\n"):
        (self.root / "design/content").mkdir(parents=True, exist_ok=True)
        (self.root / "design/content/skills.md").write_text("# 스킬\n\n" + text, encoding="utf-8")

    def test_same_warnings_are_not_told_again_1(self):
        # 검토 1: 사용자가 그대로 둔 경고를 대화마다 다시 알리면 흘려보게 된다
        self.untagged()
        self.assertIn("첫 보고 끝에", self.start("a"))
        again = self.start("b")
        self.assertIn("숫자 출처", again)          # 에이전트는 알고 있다
        self.assertNotIn("첫 보고 끝에", again)     # 다시 알리라고 하지 않는다
        self.assertIn("이미 알린", again)

    def test_more_warnings_are_told_again_1(self):
        self.untagged()
        self.start("a")
        self.untagged("검의 피해는 30이고 대기는 10초다.\n\n쿨다운은 8초다.\n")
        self.assertIn("첫 보고 끝에", self.start("b"))

    def test_errors_are_always_told_1(self):
        self.untagged("피해는 30이다 [계산].\n")
        self.start("a")
        self.assertIn("첫 보고 끝에", self.start("b"))

    def test_provenance_errors_and_warnings_are_split_3(self):
        self.untagged("피해는 30이다 [계산]. 대기는 10초다.\n")
        line = self.start()
        self.assertIn("숫자 출처(design/) 오류 1", line)

    def test_crashing_check_keeps_the_lessons_line_2(self):
        self.untagged()
        with mock.patch.object(claude, "_run", side_effect=SystemExit(2)):
            line = self.start()
        self.assertIn("lessons.md", line)

    def test_lessons_line_stays(self):
        self.assertIn("lessons.md", self.start())


class ReportShape(unittest.TestCase):
    def test_telling_the_user_has_left_warnings_section(self):
        text = TELL.read_text(encoding="utf-8")
        self.assertIn("## 남은 경고", text)
        section = text.split("## 남은 경고", 1)[1].split("\n## ", 1)[0]
        self.assertIn("남은 경고: ", section)        # 한 줄 모양
        self.assertIn("verdict_data", section)       # 판정 데이터 경고는 정할 것으로
        self.assertIn("값을 바꾸지 않는다", section)  # 경고를 없애려고 값을 바꾸지 않는다


if __name__ == "__main__":
    unittest.main()
