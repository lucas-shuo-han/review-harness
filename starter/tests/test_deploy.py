"""Offline deploy checks. Run from starter/ with python -m unittest discover -s tests."""
import json
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import deploy_build
import pipe
import run_all


class DeployTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(redirect_stdout(StringIO()))
        root = self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        stack.enter_context(patch.multiple(deploy_build, R=root, D=root / 'deploy'))
        stack.enter_context(patch.object(run_all, 'R', root))
        stack.enter_context(patch.object(deploy_build.restyle, 'convert', side_effect=lambda t: t))
        self.sh = stack.enter_context(patch.object(run_all, 'sh', return_value=(0, '')))
        self.config = root / 'configs/S.json'
        self.d = dict(course='graphs', slug='paths', title='Paths',
                      page='work/S/web/page.html', pdf='work/S/tex/S01.pdf')
        self.p = SimpleNamespace(id='S', W=root / 'work/S', web=root / 'work/S/web',
                                 c=dict(id='S', tex='S01', deploy=self.d))
        pipe.wr(self.config, json.dumps(self.p.c))
        self.page = root / 'deploy/graphs/paths.html'
        self.pdf = root / 'deploy/graphs/graphs-paths.pdf'
        self.qa = root / 'work/S/qa.json'
        pipe.wr(self.page, 'old page')
        pipe.wr(self.pdf, 'old pdf')
        pipe.wr(self.qa, '{"pass": true}')
        pipe.wr(root / self.d['page'], '<main><h1>Paths</h1></main>')
        pipe.wr(root / self.d['pdf'], '%PDF-new')

    def test_missing_input_never_checks_previous_deployment(self):
        (self.root / self.d['pdf']).unlink()
        self.assertFalse(run_all.deploy_and_qa(self.p))
        self.sh.assert_not_called()
        self.assertFalse(self.qa.exists())
        self.assertEqual(pipe.rd(self.page), 'old page')
        self.assertEqual(pipe.rd(self.pdf), 'old pdf')

    def test_standalone_rejects_stale_target_and_required_unknown_id(self):
        pipe.wr(self.root / self.d['page'], '')
        with self.assertRaisesRegex(ValueError, 'no current source'):
            deploy_build.build()
        with self.assertRaisesRegex(ValueError, 'unknown'):
            deploy_build.build('unknown')

    def test_empty_inputs_skip_qa(self):
        for key in ('page', 'pdf'):
            with self.subTest(key=key):
                path = self.root / self.d[key]
                original = pipe.rd(path)
                pipe.wr(path, '')
                self.assertFalse(run_all.deploy_and_qa(self.p))
                pipe.wr(path, original)
        self.sh.assert_not_called()

    def test_invalid_or_changed_deploy_config_stops_before_qa(self):
        for cfg in ['{', '{}', '{"id":"S","deploy":{}}',
                    json.dumps(dict(id='S', deploy=dict(self.d, slug='new')))]:
            with self.subTest(cfg=cfg):
                pipe.wr(self.config, cfg)
                self.assertFalse(run_all.deploy_and_qa(self.p))
        self.sh.assert_not_called()

    def test_duplicate_id_or_destination_stops_before_writing(self):
        for other in [dict(id='S', deploy=dict(self.d, slug='other')),
                      dict(id='T', deploy=self.d)]:
            with self.subTest(other=other):
                pipe.wr(self.config.with_name('second.json'), json.dumps(other))
                self.assertFalse(run_all.deploy_and_qa(self.p))
                self.assertEqual(pipe.rd(self.page), 'old page')
        self.sh.assert_not_called()

    def test_configured_copies_must_match_session_artifacts(self):
        for key in ('page', 'pdf'):
            self.d[key] = f'copies/session.{key}'
            pipe.wr(self.config, json.dumps(self.p.c))
            pipe.wr(self.root / self.d[key], '<main>Old</main>' if key == 'page' else '%PDF-old')
            with self.subTest(key=key):
                self.assertFalse(run_all.deploy_and_qa(self.p))
                self.sh.assert_not_called()
            source = self.p.web / 'page.html' if key == 'page' else self.p.W / 'tex/S01.pdf'
            pipe.wr(self.root / self.d[key], pipe.rd(source))
        self.sh.side_effect = self.passing_checker
        self.assertTrue(run_all.deploy_and_qa(self.p))

    def test_success_requires_current_passing_report_for_this_page(self):
        self.assertFalse(run_all.deploy_and_qa(self.p))  # rc=0, no fresh report
        for report in ['{', '{"pass":true,"page":"other"}',
                       json.dumps({'page': str(self.page), 'pass': False})]:
            with self.subTest(report=report):
                def checker(cmd):
                    pipe.wr(self.qa, report)
                    return 0, ''
                self.sh.side_effect = checker
                self.assertFalse(run_all.deploy_and_qa(self.p))

    def passing_checker(self, cmd):
        self.assertEqual(cmd[2], str(self.page))
        self.assertIn('Paths', pipe.rd(self.page))
        self.assertEqual(pipe.rd(self.pdf), '%PDF-new')
        self.assertFalse(self.qa.exists())
        pipe.wr(self.qa, json.dumps({'page': cmd[2], 'pass': True}))
        return 0, ''

    def test_rebuild_before_qa_skips_unbuilt_example(self):
        demo = dict(id='DEMO', deploy=dict(self.d, page='work/DEMO/missing.html'))
        pipe.wr(self.config.with_name('example.json'), json.dumps(demo))
        self.sh.side_effect = self.passing_checker
        self.assertTrue(run_all.deploy_and_qa(self.p))
        self.sh.assert_called_once()

    def test_no_deploy_block_skips_browser(self):
        self.assertTrue(run_all.deploy_and_qa(SimpleNamespace(c={})))
        self.sh.assert_not_called()

    def test_invalid_page_and_conflicting_extra_stop_before_qa(self):
        pipe.wr(self.root / self.d['page'], '   ')
        self.assertFalse(run_all.deploy_and_qa(self.p))
        pipe.wr(self.root / self.d['page'], '<main><h1>Paths</h1></main>')
        extras = {'graphs': [dict(src='README.md', file='paths.html', title='Other')]}
        pipe.wr(self.config.with_name('_deploy_extras.json'), json.dumps(extras))
        self.assertFalse(run_all.deploy_and_qa(self.p))
        self.sh.assert_not_called()
