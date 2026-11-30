#!/usr/bin/env python3
"""Build the per-tour SEO pages from index.html.

index.html is the single source of truth for tour packages. Run this after
changing any package content on the homepage:

    python3 tools/build-pages.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://bajovibes.com'

TOURS = [
    {
        'id': 'scuba',
        'file': 'scuba-diving.html',
        'slug': 'scuba-diving',
        'name': 'Scuba Diving',
        'eyebrow': 'Komodo underwater',
        'image': 'assets/img/scuba-diving.jpg',
        'image_alt': 'Divers exploring a coral reef in Komodo',
        'title': 'Scuba Diving in Komodo – Try Scuba, Fun Dive & Courses | Bajovibes',
        'description': 'Dive Komodo with Bajovibes: Try Scuba, Fun Dive, Open Water and Advanced Open Water courses, plus the Dive & Stay Komodo 3D2N package. Fun Dive from IDR 2.750.000.',
        'from': 'From <strong>IDR 2.750.000</strong>',
        'offers': {'@type': 'AggregateOffer', 'priceCurrency': 'IDR', 'lowPrice': 2750000, 'highPrice': 8500000},
    },
    {
        'id': 'komodo',
        'file': 'komodo-island-hopping.html',
        'slug': 'komodo-island-hopping',
        'name': 'Komodo Island Hopping',
        'eyebrow': 'Komodo National Park',
        'image': 'assets/img/komodo-island-hopping.jpg',
        'image_alt': 'Bays and hills of the Komodo islands',
        'title': 'Komodo Island Hopping – Open Trip & Private Trip | Bajovibes',
        'description': 'Explore the islands, beaches and seascapes of Komodo National Park by shared or private boat. Open trip from IDR 1.500.000 per person, departing 7:00 am from the harbour.',
        'from': 'From <strong>IDR 1.500.000</strong>',
        'offers': {'@type': 'Offer', 'priceCurrency': 'IDR', 'price': 1500000},
    },
    {
        'id': 'flores',
        'file': 'flores-overland-tour.html',
        'slug': 'flores-overland-tour',
        'name': 'Flores Overland Tours',
        'eyebrow': 'Labuan Bajo to Kelimutu',
        'image': 'assets/img/flores-overland.jpg',
        'image_alt': 'Traveler walking a mountain trail in Flores',
        'title': 'Flores Overland Tour 5D/4N & 4D/3N – Labuan Bajo to Kelimutu | Bajovibes',
        'description': 'An overland journey across Flores from Labuan Bajo through Ruteng, Bajawa and Moni to the Kelimutu crater lakes. Choose a 5D/4N or 4D/3N itinerary with a local team.',
        'from': 'Price <strong>on request</strong>',
        'offers': None,
    },
]


def element_at(html, start):
    """Return the full element (balanced <div>) that starts at index `start`."""
    depth = 0
    for m in re.finditer(r'<div\b|</div>', html[start:]):
        depth += 1 if m.group() == '<div' else -1
        if depth == 0:
            return html[start:start + m.end()]
    raise ValueError('unbalanced div at %d' % start)


def between(html, start_marker, end_marker):
    a = html.index(start_marker)
    b = html.index(end_marker, a) + len(end_marker)
    return html[a:b]


def dedent(block, spaces):
    pad = ' ' * spaces
    return '\n'.join(line[spaces:] if line.startswith(pad) else line.lstrip() for line in block.split('\n'))


def main():
    index = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()

    fonts_css = re.search(r'  <link rel="preconnect" href="https://fonts.googleapis.com">.*?<link rel="stylesheet" href="assets/css/style\.css\?v=\d+">', index, re.S).group()
    script = re.search(r'  <script src="assets/js/main\.js\?v=\d+"></script>', index).group()
    header = between(index, '  <!-- Header -->', '  </header>')
    for a, b in [('href="#top" class="brand"', 'href="index.html" class="brand"'),
                 ('<a href="#top">Home</a>', '<a href="index.html">Home</a>'),
                 ('<a href="#tours">Tours</a>', '<a href="index.html#tours">Tours</a>'),
                 ('<a href="#about">About Us</a>', '<a href="index.html#about">About Us</a>')]:
        assert a in header, a
        header = header.replace(a, b)
    cta = between(index, '    <!-- CTA -->', '    </section>')
    footer = between(index, '  <!-- Footer -->', '  </footer>')
    wa = re.search(r'  <a [^>]*class="wa-float".*?</a>', index, re.S).group()
    agency = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', index, re.S).group(1))

    for tour in TOURS:
        drop = element_at(index, index.index('<div class="pkg-drop" id="%s-1"' % tour['id']))
        lead = re.search(r'<p class="pkg-lead">(.*?)</p>', drop, re.S).group(1)
        opt_start = drop.index('<div class="pkg-options">')
        options = element_at(drop, opt_start)
        # "Close package options" has no meaning on a standalone page
        options = re.sub(r'\n *<button type="button" class="btn btn-outline" data-close="[^"]+">Close package options</button>', '', options)
        options = re.sub(r'\n *<div class="pkg-actions">\s*</div>', '', options)
        options = dedent(options, 20)
        options = '\n'.join(('          ' + l) if l else l for l in options.split('\n')).lstrip()

        others = [t for t in TOURS if t is not tour]
        other_cards = ''.join('''
          <a class="other-card" href="{file}">
            <img src="{image}" alt="{image_alt}" loading="lazy" width="366" height="248">
            <span class="other-body"><span class="other-name">{name}</span><span class="other-from">{from_}</span></span>
          </a>'''.format(file=t['file'], image=t['image'], image_alt=t['image_alt'], name=t['name'], from_=t['from']) for t in others)

        url = '%s/%s' % (SITE, tour['slug'])
        trip = {
            '@context': 'https://schema.org',
            '@type': 'TouristTrip',
            'name': tour['name'],
            'description': re.sub(r'<[^>]+>', '', lead),
            'url': url,
            'image': '%s/%s' % (SITE, tour['image']),
            'touristType': 'Leisure travelers',
            'provider': {k: agency[k] for k in ('@type', 'name', 'url', 'telephone', 'email') if k in agency},
        }
        if tour['offers']:
            trip['offers'] = dict(tour['offers'], url=url, availability='https://schema.org/InStock')
        crumbs = {
            '@context': 'https://schema.org',
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'Tours', 'item': SITE + '/#tours'},
                {'@type': 'ListItem', 'position': 3, 'name': tour['name'], 'item': url},
            ],
        }
        ld = '\n'.join('  <script type="application/ld+json">\n%s\n  </script>' % json.dumps(d, indent=2, ensure_ascii=False) for d in (trip, crumbs))

        page = f'''<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <script>document.documentElement.classList.remove('no-js');</script>
  <!-- Generated by tools/build-pages.py from index.html — edit index.html, then rebuild. -->
  <title>{tour['title']}</title>
  <meta name="description" content="{tour['description']}">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#0f2536">
  <link rel="canonical" href="{url}">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Bajovibes">
  <meta property="og:title" content="{tour['title']}">
  <meta property="og:description" content="{tour['description']}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/{tour['image']}">
  <meta name="twitter:card" content="summary_large_image">

  <link rel="icon" type="image/png" href="assets/img/logo-bajovibes-296.png">

{ld}

{fonts_css}
</head>
<body id="top" class="tour-page">

{header}

  <main>

    <!-- Tour hero -->
    <section class="page-hero">
      <div class="hero-media" aria-hidden="true">
        <img src="{tour['image']}" alt="" fetchpriority="high">
      </div>
      <div class="container page-hero-content">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="index.html">Home</a><span aria-hidden="true">/</span><a href="index.html#tours">Tours</a><span aria-hidden="true">/</span><span aria-current="page">{tour['name']}</span>
        </nav>
        <p class="eyebrow eyebrow-light"><span>{tour['eyebrow']}</span></p>
        <h1>{tour['name']}</h1>
        <p class="hero-lead">{lead}</p>
        <div class="page-hero-meta">
          <p class="page-hero-from">{tour['from']}</p>
          <a href="#packages" class="btn btn-gold">View Packages</a>
        </div>
      </div>
    </section>

    <!-- Packages -->
    <section class="section tour-packages" id="packages">
      <div class="container">
        <div class="section-head">
          <div>
            <p class="eyebrow">Packages</p>
            <h2>Choose your <em>package.</em></h2>
          </div>
        </div>
        {options}
      </div>
    </section>

    <!-- Other tours -->
    <section class="section other-tours">
      <div class="container">
        <p class="eyebrow">Keep exploring</p>
        <h2>Other <em>adventures.</em></h2>
        <div class="other-grid">{other_cards}
        </div>
      </div>
    </section>

{cta}

  </main>

{footer}

{wa}

{script}
</body>
</html>
'''
        open(os.path.join(ROOT, tour['file']), 'w', encoding='utf-8').write(page)
        print('built', tour['file'])


if __name__ == '__main__':
    main()
