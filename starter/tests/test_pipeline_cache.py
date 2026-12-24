"""Exercise real pipeline stages with offline adapters."""
import os
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pipe


class PipelineCacheTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.adapter = self.root / 'chat.js'
        pipe.wr(self.adapter, 'v1')
        pipe.wr(self.root / 'q.js', 'v1')
        stack.enter_context(patch.object(pipe, 'CHAT', str(self.adapter)))
        stack.enter_context(patch.object(pipe, 'R', self.root))
        stack.enter_context(patch.dict(os.environ, ALLOW_GPT='0', WIDGET_MODEL='ds', QODER_MODEL_DS='ds1'))
        stack.enter_context(patch.dict(pipe.CFG, S=dict(course='CS', tex='sheet')))
        self.session = pipe.Pipe('S')
        self.prompt, self.out = self.root / 'ask.md', self.root / 'reply.md'
        pipe.wr(self.prompt, 'prompt one')
        self.reply = 'NO ERRORS'
        self.run = stack.enter_context(patch.object(pipe.subprocess, 'run', side_effect=self.send))

    def send(self, cmd, **kwargs):
        if cmd[2] == 'send':
            if self.reply is not None:
                pipe.wr(Path(cmd[5]), self.reply)
        else:
            cwd = Path(kwargs['cwd'])
            if Path(cmd[3]).name == 'ds_figs.txt':
                pipe.wr(cwd / 'tex/figs/D1.tex', pipe.rd(cwd / 'diagrams.md'))
            else:
                pipe.wr(cwd / 'widgets/W1.html', pipe.rd(cwd / 'widgets/W1.spec.md'))
                pipe.wr(cwd / 'widgets/W1.png', 'image')
        return SimpleNamespace(returncode=0, stdout='SAVED', stderr='')

    def test_request_and_reply_identity(self):
        pipe.wr(self.out, 'unverified legacy reply')
        for _ in range(2):
            self.assertEqual(pipe.chat('gemini', self.prompt, self.out), 'NO ERRORS')
        self.assertEqual(self.run.call_count, 1)
        pipe.wr(self.out, 'altered verdict')
        pipe.chat('gemini', self.prompt, self.out)
        pipe.wr(self.prompt, 'prompt two')
        pipe.chat('gemini', self.prompt, self.out)
        pipe.chat('gpt', self.prompt, self.out)  # Gemini with fenced Markdown
        pipe.wr(self.adapter, 'v2')
        pipe.chat('gpt', self.prompt, self.out)
        with patch.dict(os.environ, ALLOW_GPT='1'):
            pipe.chat('gpt', self.prompt, self.out)
        self.assertEqual(self.run.call_count, 6)

    def test_missing_raw_cannot_reuse_previous_answer(self):
        pipe.chat('gemini', self.prompt, self.out)
        self.reply = None
        pipe.wr(self.prompt, 'changed')
        with self.assertRaises(RuntimeError):
            pipe.chat('gemini', self.prompt, self.out)
        self.assertEqual(pipe.rd(self.out), 'NO ERRORS')
        self.reply = '### A1. finding'
        self.assertEqual(pipe.chat('gemini', self.prompt, self.out), self.reply)

    def test_notes_drive_outline_sections_and_assembled_draft(self):
        p = self.session
        p.c.update(cdesc='course', topic='graphs', pages=1, extra='', secs=1, L='G',
                   words=200, nfig=0, name='Graphs')
        pipe.wr(p.P / 'sheet_base.tex', '%%TITLE%%')
        sheet = p.W / 'tex/sheet.tex'
        for step, (notes, calls) in enumerate([('first', 2), ('first', 2), ('updated', 4)]):
            pipe.wr(p.W / 'notes00.md', notes)
            self.reply = f'~~~markdown\n## G1. {notes}\n## Diagram plan\n~~~'
            p.outline()
            self.reply = 'section ' + notes
            p.sections()
            with patch.object(p, 'tex'):
                p.assemble()
            self.assertEqual(self.run.call_count, calls)
            if step == 0:
                self.assertIn('section first', pipe.rd(sheet))
                pipe.wr(sheet, 'corrected')
            elif step == 1:
                self.assertEqual(pipe.rd(sheet), 'corrected')
            else:
                self.assertIn('section updated', pipe.rd(sheet))
                self.assertEqual(pipe.rd(Path(str(sheet) + '.previous')), 'corrected')

    def test_same_fix_cannot_be_applied_twice(self):
        pipe.wr(self.prompt, '### A1. bad statement')
        pipe.wr(self.out, 'bad')
        self.reply = 'OLD: bad\nNEW: not bad'
        for _ in range(2):
            self.session._fix(self.prompt, str(self.root / 'fix'), [self.out], 'HTML', 'article')
        self.assertEqual(self.run.call_count, 1)
        self.assertEqual(pipe.rd(self.out), 'not bad')

    def test_webtext_preserves_corrections_until_input_changes(self):
        p = self.session
        p.c.update(cdesc='course', topic='graphs')
        pipe.wr(p.P / 'web_header.md', '%%TOPIC%%')
        pipe.wr(p.web / 'story.md', '## 2. Sections\n### S1. Intro\n## 3. Widgets')
        p.webtext()
        out = p.web / 'gem/S1.out.md'
        pipe.wr(out, 'edited article')
        p.webtext()
        self.assertEqual(pipe.rd(out), 'edited article')
        p.c['topic'] = 'trees'
        self.reply = 'new article'
        p.webtext()
        self.assertEqual(pipe.rd(out), 'new article')
        self.assertEqual(self.run.call_count, 2)

    def test_figures_and_widgets_follow_specs_and_models(self):
        p = self.session
        for name in ('ds_figs.txt', 'preamble.tex', 'widget_prompt.txt'):
            pipe.wr(p.P / name, 'template')
        for spec in ('first', 'first', 'second'):
            pipe.wr(p.W / 'outline.md', '## Diagram plan\nD1 ' + spec)
            pipe.wr(p.web / 'story.md', '## 2. Sections\n### S1. Intro W1\n## 3. Widgets\n### W1. ' + spec)
            p.figs()
            p.widgets()
        self.assertEqual(self.run.call_count, 4)
        widget = p.web / 'widgets/W1.html'
        self.assertIn('second', pipe.rd(widget))
        pipe.wr(widget, 'manual correction')
        p.widgets()
        self.assertEqual(pipe.rd(widget), 'manual correction')
        os.environ['QODER_MODEL_DS'] = 'ds2'
        p.widgets()
        p.figs()
        self.assertEqual(self.run.call_count, 6)
        widget.unlink()
        p.widgets()
        self.assertTrue(widget.is_file())

    def test_missing_pdf_or_compile_error_preserves_previous_file(self):
        pdf = self.session.W / 'tex/sheet.pdf'
        pipe.wr(pdf, 'previous PDF')
        pipe.wr(pdf.with_suffix('.tex'), 'current source')
        for returncode in (0, 1):
            with patch.object(pipe, 'compile_tex', return_value=returncode):
                with self.assertRaisesRegex(RuntimeError, 'compile'):
                    self.session.tex()
            self.assertEqual(pipe.rd(pdf), 'previous PDF')

    def test_widget_fallback_resumes_and_missing_new_output_fails(self):
        p = self.session
        pipe.wr(p.P / 'widget_prompt.txt', 'template')
        pipe.wr(p.web / 'story.md', '## 2. Sections\n### S1. Intro W1\n## 3. Widgets\n### W1. spec')
        def fallback(cmd, **kwargs):
            if cmd[2] == 'glm': return SimpleNamespace(returncode=1, stdout='', stderr='failed')
            return self.send(cmd, **kwargs)

        self.run.side_effect = fallback
        with patch.dict(os.environ, WIDGET_MODEL='glm'):
            p.widgets()
            p.widgets()
        self.assertEqual(self.run.call_count, 2)
        self.run.side_effect = None
        self.run.return_value = SimpleNamespace(returncode=0, stdout='done', stderr='')
        with self.assertRaisesRegex(RuntimeError, 'did not produce'):
            p.widgets()
        self.assertIn('spec', pipe.rd(p.web / 'widgets/W1.html'))
