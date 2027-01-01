"""Regression tests for the agent-facing surface.

The Server Card follows SEP-2127. The published schema lives at
https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json,
which currently returns 404, so its constraints are asserted here directly
rather than fetched at test time.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARD_PATH = ROOT / '.well-known' / 'mcp' / 'server-card.json'
SCHEMA_URL = 'https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json'


class AgentSurfaceTests(unittest.TestCase):
    def test_server_card_matches_the_v1_schema(self):
        card = json.loads(CARD_PATH.read_text(encoding='utf-8'))
        self.assertEqual(card['$schema'], SCHEMA_URL)
        for key in ('$schema', 'description', 'name', 'version'):
            self.assertIn(key, card)
        self.assertRegex(card['name'], r'^[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+$')
        self.assertLessEqual(len(card['description']), 100)
        # Fields from the superseded SEP-1649 draft must not come back.
        for stale in ('endpoint', 'serverInfo', 'transport', 'protocolVersion', 'capabilities'):
            self.assertNotIn(stale, card)
        for icon in card.get('icons', []):
            self.assertIn('src', icon)
            self.assertIn('mimeType', icon)

    def test_worker_card_has_the_same_identity(self):
        card = json.loads(CARD_PATH.read_text(encoding='utf-8'))
        worker = (ROOT / 'worker.js').read_text(encoding='utf-8')
        self.assertIn(card['$schema'], worker)
        self.assertIn(card['name'], worker)

    def test_llms_txt_lists_the_machine_surfaces(self):
        text = (ROOT / 'llms.txt').read_text(encoding='utf-8')
        for path in ('/.well-known/mcp/server-card.json', '/agent/index.markdown', '/sitemap.xml'):
            self.assertIn(path, text)
        # The static host does not serve /mcp; never promise it there.
        self.assertNotIn('https://orrbiologicals.com/mcp', text)

    def test_robots_declares_content_signals(self):
        text = (ROOT / 'robots.txt').read_text(encoding='utf-8')
        self.assertRegex(text, r'(?m)^Content-Signal:.*search=yes')

    def test_markdown_alternates_exist_for_the_pages_that_negotiate(self):
        for name in ('index', 'algae', 'culturekits', 'company'):
            path = ROOT / 'agent' / f'{name}.markdown'
            self.assertTrue(path.is_file(), name)
            self.assertGreater(len(path.read_text(encoding='utf-8')), 500, name)

    def test_homepage_carries_the_organization_and_webmcp_tools(self):
        text = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn('"@type": "Organization"', text)
        self.assertIn('"contactPoint"', text)
        self.assertIn('"sameAs"', text)
        self.assertIn('/assets/agent-tools.js', text)

    def test_about_page_reuses_the_organization_identity(self):
        text = (ROOT / 'company.html').read_text(encoding='utf-8')
        home = '/homepage' if (ROOT / '.arcade-live').is_file() else '/'
        self.assertIn(f'https://orrbiologicals.com{home}#organization', text)
        self.assertNotIn('#business', text)


if __name__ == '__main__':
    unittest.main()
