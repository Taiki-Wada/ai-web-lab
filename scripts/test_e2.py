from datetime import date, timedelta
import unittest
import json
from unittest.mock import patch

import e2


class DailyCheck(unittest.TestCase):
    @patch("e2.time.sleep")
    @patch("e2.subprocess.check_output")
    @patch("e2.subprocess.run")
    def test_only_request_missing_build(self, post, query, sleep):
        def results(status):
            return json.dumps({"workflow_runs": [{"head_sha": "sample",
                "path": "dynamic/pages/pages-build-deployment", "conclusion": status}]})
        for state in (None, "success"):
            query.return_value = results(state)
            e2.request_if_missing("sample")
        query.return_value = results("failure")
        with self.assertRaisesRegex(ValueError, "Pages build stopped"):
            e2.request_if_missing("sample")
        post.assert_not_called()
        query.return_value = '{"workflow_runs":[]}'
        e2.request_if_missing("sample")
        post.assert_called_once()

    def setUp(self):
        self.template = {name: e2.git("show", "HEAD:site/" + name) for name in e2.FILES}
        self.day = date(2026, 12, 16)

    def test_fixed_input_and_window(self):
        template = self.template
        live, rows = template, []
        for i in range(9):
            day = self.day + timedelta(days=i)
            new = e2.candidate(template, live, rows, day, 321)
            self.assertEqual(new, e2.candidate(template, live, rows, day, 321))
            rows = e2.validate(template, new)
            self.assertIsNone(e2.candidate(template, new, rows, day, 900))
            live = new
        self.assertEqual(len(rows), 7)
        self.assertEqual(rows[-1][0], self.day + timedelta(days=2))

    def test_reject_invalid_measurements_and_unexpected_changes(self):
        for value in (None, 0, 60001, True, "<script>"):
            with self.assertRaises(ValueError):
                e2.render(self.template["index.html"], [(self.day, value)])
        valid = e2.candidate(self.template, self.template, [], self.day, 25)
        for name in (*e2.FILES, "extra"):
            with self.assertRaises(ValueError):
                e2.validate(self.template, {**valid, name: valid.get(name, b"") + b"x"})

    @patch("e2.publish")
    @patch("e2.commit")
    def test_fault_stops_before_writes(self, commit, publish):
        with patch("e2.read_state", return_value=(self.template, self.template.copy(), [])):
            with self.assertRaisesRegex(ValueError, "missing or unexpected"):
                e2.run(e2.BASE, write=True, inject=True)
            with patch("e2.measure", side_effect=ValueError("unexpected content")):
                with self.assertRaisesRegex(ValueError, "unexpected content"):
                    e2.run(e2.BASE, write=True)
        commit.assert_not_called()
        publish.assert_not_called()

    def test_stale_site_stops_after_bounded_checks(self):
        with patch("e2.read_state", return_value=(self.template, self.template, [])), \
             patch("e2.measure", side_effect=[100] + [None]*12), \
             patch("e2.commit", return_value="sample"), patch("e2.publish") as publish, \
             patch("e2.time.sleep") as sleep:
            with self.assertRaises(TimeoutError):
                e2.run(e2.BASE, write=True)
            publish.assert_called_once()
            self.assertEqual(sleep.call_count, 12)
