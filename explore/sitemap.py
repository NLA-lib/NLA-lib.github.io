"""Generate crawlable page URLs from the assembled static site."""
from html.parser import HTMLParser
import os
from pathlib import Path
import re
from urllib.parse import quote, unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

ORIGIN = 'https://nla-lib.org'
NAMESPACE = 'http://www.sitemaps.org/schemas/sitemap/0.9'
MAX_URLS = 50_000
MAX_BYTES = 50 * 1024 * 1024
ET.register_namespace('', NAMESPACE)


class PageHints(HTMLParser):
    def __init__(self):
        super().__init__()
        self.excluded = False
        self.canonicals = []
        self.in_script = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'meta':
            if attrs.get('http-equiv', '').lower() == 'refresh':
                self.excluded = True
            if attrs.get('name', '').lower() in {'robots', 'googlebot'}:
                rules = re.split(r'[\s,]+', attrs.get('content', '').lower())
                self.excluded |= bool({'noindex', 'none'} & set(rules))
        if tag == 'link' and 'canonical' in attrs.get('rel', '').lower().split():
            self.canonicals.append(attrs.get('href', ''))
        if tag == 'script':
            self.in_script = True

    def handle_endtag(self, tag):
        if tag == 'script':
            self.in_script = False

    def handle_data(self, data):
        if self.in_script and re.search(r'\b(?:window\.)?location\.(?:replace|assign)\s*\(', data):
            self.excluded = True


def page_urls(site):
    site = Path(site)
    urls = set()
    for folder, directories, files in os.walk(site):
        directories[:] = sorted(name for name in directories
                                if not name.startswith('.') and name not in
                                {'api', 'vendor', 'font', 'css', 'editor-assets', 'setup'})
        for name in sorted(files):
            if not name.endswith('.html') or name == '404.html':
                continue
            path = Path(folder) / name
            relative = path.relative_to(site).as_posix()
            route = relative.removesuffix('index.html') if name == 'index.html' else relative
            url = ORIGIN + '/' + quote(route, safe='/')
            hints = PageHints()
            hints.feed(path.read_text(encoding='utf-8'))
            if hints.excluded:
                continue
            current = urlsplit(url)
            if any((target.scheme, target.netloc, unquote(target.path), target.query) !=
                   (current.scheme, current.netloc, unquote(current.path), current.query)
                   for target in (urlsplit(urljoin(url, value)) for value in hints.canonicals)):
                continue
            urls.add(url)
    return sorted(urls)


def write_sitemap(site):
    site = Path(site)
    urls = page_urls(site)
    batches = [[]]
    size = 1024  # Reserve the XML declaration and root element.
    for url in urls:
        entry = ET.Element('url')
        ET.SubElement(entry, 'loc').text = url
        entry_size = len(ET.tostring(entry, encoding='utf-8'))
        if batches[-1] and (len(batches[-1]) >= MAX_URLS or size + entry_size > MAX_BYTES):
            batches.append([])
            size = 1024
        batches[-1].append(entry)
        size += entry_size
    written = set()
    for index, entries in enumerate(batches, 1):
        name = 'sitemap.xml' if len(batches) == 1 else f'sitemap-{index}.xml'
        root = ET.Element('urlset', xmlns=NAMESPACE)
        root.extend(entries)
        ET.ElementTree(root).write(site / name, encoding='utf-8', xml_declaration=True)
        written.add(name)
    if len(batches) > 1:
        root = ET.Element('sitemapindex', xmlns=NAMESPACE)
        for index in range(1, len(batches) + 1):
            ET.SubElement(ET.SubElement(root, 'sitemap'), 'loc').text = f'{ORIGIN}/sitemap-{index}.xml'
        ET.ElementTree(root).write(site / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    for path in site.glob('sitemap-*.xml'):
        if re.fullmatch(r'sitemap-\d+\.xml', path.name) and path.name not in written:
            path.unlink()
    return len(urls)
