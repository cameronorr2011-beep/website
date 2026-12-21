"""Idempotent topic links; stable article and guide URLs remain intact."""
import html
import re
from seo_audit import ROOT


def block_for(path):
    if path.parent == ROOT / 'applications' and path.name == 'index.html':
        return '<p>Each guide states the mechanism, the evidence, the limits and the sources. Open the full guide on aquaculture live feeds, or start with <a href="/microalgae-cultivation/">cultivation conditions</a>, <a href="/photobioreactors/">photobioreactor design</a> and <a href="/research/">research methods</a>.</p>'
    if ROOT / 'applications' in path.parents:
        topic = path.parent.name
        current = html.escape(path.parent.parent.name + '/' + path.parent.name + '/', quote=False)
        return f'<p>This guide is part of <a href="/algae-biotechnology/">algae biotechnology</a>. For background, read <a href="/microalgae-cultivation/">cultivation conditions and monitoring</a> and <a href="/research/">research methods</a>. These pages are educational starting points, not validated production protocols.</p>'
    imaging = path.stem in ('vision-contamination-detection', 'edge-ai-biological-systems')
    if imaging:
        return '<p>Image measurements relate to both <a href="/cyanoflow">Cyanoflow single-cell research</a> and <a href="/algaephyte/">Algaephyte cultivation monitoring</a>, but the two ask different questions. Read <a href="/blog/single-cell-microalgae-microfluidics">single-cell tracking and phenotype validation</a> before you interpret candidates found from images.</p>'
    return '<p>This note supports <a href="/microalgae-cultivation/">microalgae cultivation</a>, <a href="/photobioreactors/">photobioreactor design and measurement</a>, and <a href="/algaephyte/">Algaephyte’s proposed cultivation system</a>. Those pages explain light, chemistry, sensors and control in more detail.</p>'


TRAILER = '<p><a href="/research/">Research methods</a> · <a href="/glossary">Glossary</a> · <a href="/disclaimer">Safety and disclaimer</a>.</p><!-- SEO:TOPICS:END --></section>\n'


def section(inner):
    return '<section class="prose" aria-label="Connected topics"><!-- SEO:TOPICS:START --><h2>Related pages</h2>' + inner + TRAILER


def build():
    paths = (sorted((ROOT / 'applications').rglob('*.html'))
             + sorted((ROOT / 'blog').glob('*.html'))
             + [ROOT / 'microalgae-cultivation' / 'index.html'])
    for path in paths:
        if path == ROOT / 'articles/index.html' or path.stem == 'single-cell-microalgae-microfluidics':
            continue
        text = path.read_text(encoding='utf-8')
        block = section(block_for(path))
        if '<!-- SEO:TOPICS:START -->' in text:
            text = re.sub(r'<section class="prose" aria-label="Connected topics">.*?<!-- SEO:TOPICS:END --></section>\n?', block, text, flags=re.S)
        else:
            marker = '</main>'
            if marker not in text:
                raise ValueError('Missing topic insertion point: ' + str(path))
            text = text.replace(marker, block + marker, 1)
        path.write_text(text, encoding='utf-8')
    print('Built contextual topic links across applications, blog and guide pages')


if __name__ == '__main__':
    build()
