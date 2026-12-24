"""Offline checks for rebuilds after a plan shrinks."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pipe
import verify


class AssetTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        shutil.copytree(pipe.R / 'templates', root / 'templates')
        for p in (patch.object(pipe, 'R', root), patch.dict(pipe.CFG, S=pipe.CFG['DEMO-S01'])):
            p.start()
            self.addCleanup(p.stop)
        self.p = pipe.Pipe('S')
        self.web = self.p.web
        pipe.wr(self.web / 'story.md', '## 2. Sections\n### S1. Start\n## 3. Widgets\n### W1. Current')
        pipe.wr(self.web / 'gem/S1.out.md', '<div class="widget-slot" data-widget="W1"></div>')
        pipe.wr(self.web / 'gem/S2.out.md', 'old section')
        pipe.wr(self.web / 'widgets/W1.html', 'current widget')
        pipe.wr(self.web / 'widgets/W2.html', 'old widget')

    def test_removed_figures_are_preserved_but_not_assembled_or_audited(self):
        work = self.p.W
        pipe.wr(work / 'outline.md', '## G1. Start\n## Diagram plan\nD10 only')
        pipe.wr(work / 'gem/1.out.md', 'text\n%FIG: D1\n%FIG: D10')
        figs = work / 'tex/figs'
        pipe.wr(figs / 'D1.tex', 'old figure')
        pipe.wr(figs / 'D10.tex', 'current figure')
        with patch.object(self.p, 'tex'), patch.object(pipe, 'chat', return_value='NO ERRORS'):
            self.p.assemble()
            self.p.audit()
        tex = work / 'tex/S01.tex'
        self.assertIn('figs/D10}', pipe.rd(tex))
        self.assertNotIn('figs/D1}', pipe.rd(tex))
        for text in (pipe.rd(work / 'audit_p1.md'), verify.pdf(tex, figs)):
            self.assertIn('current figure', text)
            self.assertNotIn('old figure', text)
        self.assertEqual(pipe.rd(figs / 'D1.tex'), 'old figure')

    def test_removed_widgets_are_not_rendered_audited_or_fixed(self):
        with patch.object(pipe.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, '{}')) as render:
            text = verify.web('S', 1)
            self.assertIn('current widget', text)
            self.assertNotIn('old widget', text)
            self.assertEqual(render.call_args.args[0][3:], ['W1.html'])
        with patch.object(self.p, '_fix') as fix:
            self.p.webfix()
        self.assertNotIn(self.web / 'widgets/W2.html', fix.call_args.args[2])
        self.assertEqual(pipe.rd(self.web / 'widgets/W2.html'), 'old widget')
        page = pipe.rd(self.web / 'page.html')
        self.assertIn('current widget', page)
        self.assertNotIn('old section', page)

    def test_failed_or_missing_output_preserves_previous_page(self):
        page = self.web / 'page.html'
        pipe.wr(page, 'previous')
        for template in ('raise SystemExit(2)', 'pass'):
            pipe.wr(pipe.R / 'templates/build.py', template)
            with self.assertRaises(RuntimeError):
                self.p.build()
            self.assertEqual(pipe.rd(page), 'previous')

    def test_removed_widget_slot_cannot_load_old_file(self):
        pipe.wr(self.web / 'gem/S1.out.md', '<div class="widget-slot" data-widget="W2"></div>')
        with self.assertRaises(RuntimeError):
            self.p.build()

    def test_section_gap_cannot_substitute_old_section(self):
        pipe.wr(self.web / 'story.md', '## 2. Sections\n### S1. Start\n### S3. End\n## 3. Widgets')
        with self.assertRaises(RuntimeError):
            self.p.build()

    def test_missing_or_empty_sections_block_build(self):
        section = self.web / 'gem/S1.out.md'
        section.unlink()
        with self.assertRaises(RuntimeError):
            self.p.build()
        pipe.wr(section, '   ')
        with self.assertRaises(RuntimeError):
            self.p.build()

    def test_standalone_verification_without_plan(self):
        self.web.joinpath('story.md').unlink()
        with patch.object(pipe.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, '{}')):
            self.assertIn('old widget', verify.web('S', 1))
        pipe.wr(self.p.W / 'sheet.tex', 'hand-written')
        pipe.wr(self.p.W / 'figs/D1.tex', 'figure')
        self.assertIn('D1.tex', verify.pdf(self.p.W / 'sheet.tex', self.p.W / 'figs'))
