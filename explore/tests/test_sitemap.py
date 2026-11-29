"""Crawlers receive content URLs rather than redirects or application assets."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from sitemap import NAMESPACE, ORIGIN, write_sitemap


class SitemapTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name)

    def page(self, name, content='<html><head></head><body>Mathematics</body></html>'):
        path = self.site / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def locations(self, name='sitemap.xml'):
        root = ET.parse(self.site / name).getroot()
        return [node.text for node in root.iter('{' + NAMESPACE + '}loc')]

    def test_content_urls_are_encoded_and_exclusions_are_respected(self):
        self.page('index.html', '<link rel="canonical" href="https://nla-lib.org/">')
        self.page('about/index.html')
        self.page('design/routines.html')
        self.page('explore/statements/a/index.html')
        self.page('explore/library/declarations/ρ & sum/index.html')
        self.page('explore/index.html', '<script>location.replace("/")</script>')
        self.page('old/index.html', '<meta http-equiv="refresh" content="0;url=/">')
        self.page('alias/index.html', '<link rel="canonical" href="/about/">')
        self.page('private/index.html', '<meta name="robots" content="nofollow, NOINDEX">')
        self.page('google/index.html', '<meta name="googlebot" content="none">')
        self.page('404.html')
        self.page('explore/editor-assets/example.html')
        self.page('explore/api/example.html')
        self.page('vendor/example.html')
        self.assertEqual(write_sitemap(self.site), 5)
        self.assertEqual(self.locations(), sorted([
            ORIGIN + '/', ORIGIN + '/about/', ORIGIN + '/design/routines.html',
            ORIGIN + '/explore/statements/a/',
            ORIGIN + '/explore/library/declarations/%CF%81%20%26%20sum/',
        ]))
        self.assertFalse(list(ET.parse(self.site / 'sitemap.xml').getroot().iter('{' + NAMESPACE + '}lastmod')))

    def test_large_sites_split_and_repeat_builds_remove_obsolete_parts(self):
        for name in ['one', 'two', 'three']:
            self.page(name + '/index.html')
        with patch('sitemap.MAX_URLS', 2):
            self.assertEqual(write_sitemap(self.site), 3)
            self.assertEqual(self.locations(), [ORIGIN + '/sitemap-1.xml', ORIGIN + '/sitemap-2.xml'])
            self.assertEqual(len(self.locations('sitemap-1.xml')), 2)
            self.assertEqual(len(self.locations('sitemap-2.xml')), 1)
        write_sitemap(self.site)
        self.assertEqual(len(self.locations()), 3)
        self.assertFalse(list(self.site.glob('sitemap-*.xml')))

    def test_sitemaps_also_split_on_serialized_size(self):
        self.page('one/index.html')
        self.page('two/index.html')
        with patch('sitemap.MAX_BYTES', 1100):
            write_sitemap(self.site)
        self.assertEqual(self.locations(), [ORIGIN + '/sitemap-1.xml', ORIGIN + '/sitemap-2.xml'])
