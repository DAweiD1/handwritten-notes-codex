"""Formula grouping measures aligned rows separately and groups actual wraps."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import formula_groups
import ink


def make_formula(tex):
    doc = BeautifulSoup('<div class="frow"><span class="math"></span></div>', "html.parser")
    node = doc.select_one(".math")
    node["idx"] = "0"
    node["data-tex"] = tex
    expressions = [(tex, True)]
    formula_groups.prepare([doc.div], expressions)
    return node, expressions


class FormulaGroups(unittest.TestCase):
    def test_detects_multiline_environments_and_keeps_existing_braces(self):
        aligned = r"\begin{aligned}x+y&=4\\x-y&=2\end{aligned}"
        node, expressions = make_formula(aligned)
        self.assertEqual(node.get("data-guide-multiline"), "1")
        self.assertEqual(node["data-guide-rows"], ["0", "1"])
        self.assertEqual(expressions, [("x+y=4", True), ("x-y=2", True)])

        gathered = r"\begin{gathered}a=b\\b=c\\c=d\end{gathered}"
        node, expressions = make_formula(gathered)
        self.assertEqual(node.get("data-guide-multiline"), "1")
        self.assertEqual(node["data-guide-rows"], ["0", "1", "2"])
        self.assertEqual(expressions, [("a=b", True), ("b=c", True), ("c=d", True)])

        for tex in (
            r"\begin{aligned}x&=y\end{aligned}",
            r"\left\{\begin{aligned}x+y&=4\\x-y&=2\end{aligned}\right.",
            r"x=\begin{cases}1&x>0\\0&x\le0\end{cases}",
        ):
            with self.subTest(tex=tex):
                node, expressions = make_formula(tex)
                self.assertFalse(node.has_attr("data-guide-multiline"))
                self.assertEqual(expressions, [(tex, True)])

    def test_aligned_rows_split_at_qquad_and_drop_alignment_tabs(self):
        tex = r"\begin{aligned}a&=x,\qquad b&=y\\c&=z\end{aligned}"
        node, expressions = make_formula(tex)
        self.assertEqual(node["data-guide-rows"], ["0", "1", "2"])
        self.assertEqual(expressions, [("a=x,", True), ("b=y", True), ("c=z", True)])

        tex = r"\begin{aligned}\text{A \& B}&=C\\[4pt] D&=E\end{aligned}"
        node, expressions = make_formula(tex)
        self.assertEqual(expressions, [(r"\text{A \& B}=C", True), ("D=E", True)])

    def test_nested_alignment_tabs_are_preserved(self):
        tex = (
            r"\begin{aligned}A&=\begin{pmatrix}a&b\\c&d\end{pmatrix}"
            r"\\B&=I\end{aligned}"
        )
        node, expressions = make_formula(tex)
        self.assertEqual(
            expressions,
            [(r"A=\begin{pmatrix}a&b\\c&d\end{pmatrix}", True), ("B=I", True)],
        )
        tex = (
            r"\begin{aligned}f(x)&=\begin{cases}x^2,&x\ge0\\-x,&x<0\end{cases}"
            r"\\g(x)&=x\end{aligned}"
        )
        node, expressions = make_formula(tex)
        self.assertEqual(expressions[0][0], r"f(x)=\begin{cases}x^2,&x\ge0\\-x,&x<0\end{cases}")

    def test_multiple_alignment_columns_keep_spacing(self):
        tex = r"\begin{alignedat}{2}a&=1&b&=2\\c&=3&d&=4\end{alignedat}"
        node, expressions = make_formula(tex)
        self.assertEqual(expressions[0][0], r"a\quad =1\quad b\quad =2")
        self.assertEqual(expressions[1][0], r"c\quad =3\quad d\quad =4")

    def test_align_and_gather_environments_are_recognized(self):
        node, expressions = make_formula(r"\begin{align}a&=1\\b&=2\end{align}")
        self.assertEqual(expressions, [("a=1", True), ("b=2", True)])
        node, expressions = make_formula(r"\begin{gather*}a=1\\b=2\end{gather*}")
        self.assertEqual(expressions, [("a=1", True), ("b=2", True)])

    def test_trailing_breaks_and_empty_wrap_points_are_ignored(self):
        tex = r"\begin{aligned}a&=x\\b&=y\\\end{aligned}"
        node, expressions = make_formula(tex)
        self.assertEqual(node["data-guide-rows"], ["0", "1"])
        self.assertEqual(expressions, [("a=x", True), ("b=y", True)])

        tex = r"a=x\qquad\qquad b=y"
        node, expressions = make_formula(tex)
        self.assertEqual(node["data-guide-rows"], ["1", "2"])
        self.assertEqual(expressions[1:], [("a=x", True), ("b=y", True)])

    def test_wrap_points_respect_optional_arguments_and_big_delimiters(self):
        for tex in (r"\sqrt[a\qquad b]{x}=y", r"\bigl(a\qquad b\bigr)=c"):
            with self.subTest(tex=tex):
                node, expressions = make_formula(tex)
                self.assertFalse(node.has_attr("data-guide-rows"))
                self.assertEqual(expressions, [(tex, True)])

        tex = r"\left[0,1\right)\qquad f=0"
        node, expressions = make_formula(tex)
        self.assertEqual(
            expressions[1:],
            [(r"\left[0,1\right)", True), ("f=0", True)],
        )

    def test_auto_wrap_ignores_nested_spacing(self):
        tex = r"f\left(x\qquad y\right)=z\qquad\frac{a\qquad b}{c}=d"
        node, expressions = make_formula(tex)
        self.assertEqual(node["data-guide-rows"], ["1", "2"])
        self.assertEqual(expressions[1:], [
            (r"f\left(x\qquad y\right)=z", True),
            (r"\frac{a\qquad b}{c}=d", True),
        ])

    def test_auto_wrap_indices_follow_existing_expressions(self):
        doc = BeautifulSoup(
            '<div class="frow"><span class="math" idx="2" data-tex="a=x\\qquad b=y"></span></div>',
            "html.parser",
        )
        expressions = [("first", False), ("second", False), ("a=x\\qquad b=y", True)]
        formula_groups.prepare([doc.div], expressions)
        self.assertEqual(doc.select_one(".math")["data-guide-rows"], ["3", "4"])
        self.assertEqual(expressions[3:], [("a=x", True), ("b=y", True)])

    def test_brace_spans_explicit_and_wrapped_rows(self):
        explicit, _ = make_formula(r"\begin{aligned}a&=x\\b&=y\end{aligned}")
        automatic, _ = make_formula(r"a=x\qquad b=y")

        def measured(node, size):
            width, height = ((210, 15), (85, 9), (60, 10))[int(node["idx"])]
            return ink.Box(width, 0, height, [])

        with patch.object(ink, "eq", side_effect=measured):
            self.assertEqual(formula_groups.equation(automatic, 10, 220).ops, [])
            for node in (explicit, automatic):
                with self.subTest(node=node):
                    grouped = formula_groups.equation(node, 10, 160)
                    [(x, y, width, height, style)] = grouped.ops
                    self.assertEqual(style[0], "{")
                    self.assertEqual(height, grouped.h)
                    self.assertEqual(x, 0)
                    self.assertGreater(width, 0)
