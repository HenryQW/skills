#!/usr/bin/env python3
"""Regression tests, also called by the repository validator."""
import unittest

from verify_stack import publication_table


class StackTests(unittest.TestCase):
    def setUp(self):
        self.plan = [dict(number=1, base='main', head='first', sha='a' * 40),
                     dict(number=2, base='first', head='second', sha='b' * 40)]
        self.members = [dict(number=1, base={'ref': 'main'}, head={'ref': 'first', 'sha': 'a' * 40}, state='open', merged_at=None),
                        dict(number=2, base={'ref': 'first'}, head={'ref': 'second', 'sha': 'b' * 40}, state='open', merged_at=None)]

    def table(self):
        return publication_table('owner/repo', self.plan, {'pull_requests': self.members})

    def test_report_contains_checked_head_and_link(self):
        self.assertIn(f"| [#2](https://github.com/owner/repo/pull/2) | <code>first</code> | <code>second</code> | `{'b' * 40}` | open |", self.table())

    def test_missing_member(self):
        self.members.pop()
        with self.assertRaisesRegex(ValueError, 'membership'):
            self.table()

    def test_wrong_order(self):
        self.members.reverse()
        with self.assertRaisesRegex(ValueError, 'order'):
            self.table()

    def test_wrong_base(self):
        self.members[1]['base']['ref'] = 'main'
        with self.assertRaisesRegex(ValueError, '#2 base'):
            self.table()

    def test_stale_head(self):
        self.members[1]['head']['sha'] = 'c' * 40
        with self.assertRaisesRegex(ValueError, '#2 sha'):
            self.table()

    def test_closed_unmerged(self):
        self.members[1]['state'] = 'closed'
        with self.assertRaisesRegex(ValueError, 'without merge'):
            self.table()


if __name__ == '__main__':
    unittest.main()
