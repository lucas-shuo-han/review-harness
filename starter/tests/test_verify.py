"""Offline audit regressions. Run from starter with python -m unittest discover -s tests."""
import io
import os
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pipe
import run_all
import verify


class VerifyTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.v = root / 'work/verify'
        self.tex = root / 'sheet.tex'
        pipe.wr(self.tex, 'first draft')
        pipe.wr(root / 'work/S/web/gem/S1.out.md', 'web article')
        self.reply = 'NO ERRORS'

        def send(cmd, **kwargs):
            self.assertEqual(cmd[:3], ['node', pipe.CHAT, 'send'])
            pipe.wr(Path(cmd[5]), self.reply)
            return SimpleNamespace(stdout='SAVED', stderr='')

        stack.enter_context(patch.object(pipe, 'R', root))
        stack.enter_context(patch.object(verify, 'V', self.v))
        stack.enter_context(patch.object(run_all, 'V', self.v))
        stack.enter_context(patch.dict(os.environ, SITE='gemini', TAG=''))
        stack.enter_context(redirect_stdout(io.StringIO()))
        # Keep pipe.chat's real cache and cleanup logic; replace only the Node adapter.
        self.send = stack.enter_context(patch.object(pipe.subprocess, 'run', side_effect=send))

    def audit(self, mode='pdf', topic='graphs'):
        args = ['sheet.tex'] if mode == 'pdf' else ['S', '1']
        return verify.main([mode, 'S', *args, '--topic', topic])

    def test_pdf_cannot_pass_web_with_same_key(self):
        self.assertEqual(self.audit(), 0)
        self.reply = '### A1. web finding'
        self.assertEqual(self.audit('web'), 1)
        self.assertEqual(self.send.call_count, 2)

    def test_resume_requires_same_input_topic_and_site(self):
        self.assertEqual(self.audit(), 0)
        self.assertEqual(self.audit(), 0)
        self.assertEqual(self.send.call_count, 1)
        pipe.wr(self.tex, 'second draft')
        self.assertEqual(self.audit(), 0)
        self.assertEqual(self.audit(topic='trees'), 0)
        with patch.dict(os.environ, SITE='gpt', ALLOW_GPT='1'):
            self.assertEqual(self.audit(topic='trees'), 0)
        self.assertEqual(self.send.call_count, 4)

    def test_legacy_or_changed_output_is_not_trusted(self):
        out = self.v / 'S.0.audit.md'
        self.reply = '### A1. incorrect value'
        for state in ('legacy', 'edited'):
            with self.subTest(state=state):
                pipe.wr(out, 'NO ERRORS')
                self.assertEqual(self.audit(), 1)

    def test_interrupted_refresh_cannot_reuse_old_pass(self):
        self.assertEqual(self.audit(), 0)
        pipe.wr(self.tex, 'new content')
        with patch.object(pipe.subprocess, 'run', side_effect=RuntimeError('offline')):
            with self.assertRaisesRegex(RuntimeError, 'offline'):
                self.audit()
        self.assertIn('first draft', pipe.rd(self.v / 'S.0.md'))
        self.assertEqual(pipe.rd(self.v / 'S.0.audit.md'), 'NO ERRORS')
        self.reply = '### A1. new finding'
        self.assertEqual(self.audit(), 1)

    def test_only_changed_chunk_is_sent_again(self):
        first = 'x' * 15600
        pipe.wr(self.tex, first + 'original tail')
        self.assertEqual(self.audit(), 0)
        self.assertEqual(self.send.call_count, 2)
        pipe.wr(self.tex, first + 'updated tail')
        self.reply = '### A1. tail finding'
        self.assertEqual(self.audit(), 1)
        self.assertEqual(self.send.call_count, 3)
        self.assertEqual(pipe.rd(self.v / 'S.0.audit.md'), 'NO ERRORS')

    def test_figures_cannot_pass_a_blank_sheet(self):
        pipe.wr(self.tex, '  \n')
        pipe.wr(pipe.R / 'figs/D1.tex', 'graph')
        self.assertEqual(verify.main(['pdf', 'S', 'sheet.tex', '--figs', 'figs']), 1)
        self.send.assert_not_called()

    def test_widgets_cannot_pass_a_blank_article(self):
        pipe.wr(pipe.R / 'work/S/web/gem/S1.out.md', '  \n')
        pipe.wr(pipe.R / 'work/S/web/widgets/W1.html', '<button>Next</button>')
        with patch.object(pipe, 'widget_text', return_value='Next'):
            self.assertEqual(self.audit('web'), 1)
        self.send.assert_not_called()

    def test_gate_requires_exact_verdict_and_nonempty_input(self):
        self.reply = '  NO ERRORS  \n'
        self.assertEqual(self.audit(), 0)
        self.reply = 'I cannot certify NO ERRORS.'
        self.assertEqual(self.audit(topic='trees'), 1)
        pipe.wr(self.tex, '')
        self.assertEqual(self.audit(), 1)

    def run_loop(self):
        session = SimpleNamespace(id='S', W=pipe.R / 'work/S', c={'tex': 'sheet'})
        pipe.wr(session.W / 'tex/sheet.tex', 'draft')
        with patch.dict(os.environ, TAG='-new'):
            return run_all.verify_loop(session, 'pdf', 'graphs', 1)

    @patch.object(run_all, 'apply_fixes')
    def test_fix_only_current_failed_chunks(self, fix):
        def correct(session, *args):
            pipe.wr(session.W / 'tex/sheet.tex', 'corrected')
            self.reply = 'NO ERRORS'

        for name in ('S-PDF.0-old.audit.md', 'S-PDF.1-new.audit.md'):
            pipe.wr(self.v / name, '### A1. stale finding')
        self.reply = '### A1. wrong claim of NO ERRORS'
        fix.side_effect = correct
        self.assertTrue(self.run_loop())
        fix.assert_called_once()
        self.assertEqual(fix.call_args.args[3], ['### A1. wrong claim of NO ERRORS'])

    @patch.object(run_all, 'apply_fixes')
    def test_adapter_failure_never_triggers_fix(self, fix):
        pipe.wr(self.v / 'S-PDF.1-new.audit.md', '### A1. stale finding')
        self.send.side_effect = RuntimeError('offline')
        self.assertFalse(self.run_loop())
        fix.assert_not_called()
