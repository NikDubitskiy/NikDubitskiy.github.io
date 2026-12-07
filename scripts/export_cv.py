"""Build both full academic CVs from the shared site data and a Chromium print layout."""
from html import escape as esc
from pathlib import Path
import functools
import http.server
import os
import threading

from playwright.sync_api import sync_playwright
from academic_profile import GRANTS, INTERESTS
from build import BASE, PAPERS, PROFILES, TEXT, THESIS
from content import CONFERENCES, EMAIL
from proceedings import PROCEEDINGS

ROOT = Path(__file__).resolve().parents[1]
CSS = """
.pdf-contact {font-size:11px; margin:9px 0 0; color:#333}
.pdf-contact a, .cv-appendix a {overflow-wrap:anywhere}
.page-heading .eyebrow {font-size:10px}
.article-section {margin-top:18px}
.article-section>h2 {margin-bottom:10px}
#path,#conferences,.cv-downloads {display:none!important}
#cv-profiles a {white-space:nowrap}
.cv-appendix {display:block; break-inside:auto!important; margin:18px 0 0; color:#182336}
.cv-appendix h2 {border-top:1px solid #c5d0dc; padding-top:9px; margin:0 0 9px; break-after:avoid}
.cv-appendix p {margin:0 0 7px; font-size:12px; line-height:1.45}
.cv-appendix ol {padding-left:24px; margin:0}
.cv-appendix li {margin:0 0 8px; font-size:12px; line-height:1.45; break-inside:avoid}
.cv-appendix li strong {font-weight:650}
.cv-appendix .detail {color:#39495e}
.cv-appendix .doi {white-space:nowrap}
#recognition {break-inside:auto!important} #recognition li {break-inside:avoid}
"""
FOOTER = '<div style="font:9px Arial;color:#526174;width:100%;margin:0 14mm;text-align:right"><span class="pageNumber"></span> / <span class="totalPages"></span></div>'


def anchor(url, label, cls=''):
    return f'<a href="{esc(url, quote=True)}" class="{esc(cls, quote=True)}">{esc(label)}</a>'


def section(key, title, inside, intro=''):
    return f'<section class="cv-appendix" id="{key}"><h2>{esc(title)}</h2>{intro}{inside}</section>'


def list_html(items):
    return '<ol>' + ''.join(f'<li>{item}</li>' for item in items) + '</ol>'


def appendix(lang):
    ru = lang == 'ru'
    def tr(r, e):
        return r if ru else e

    research = section('pdf-interests', tr('Научные интересы', 'Research interests'),
                       '<p>' + esc(' · '.join(tr(r, e) for r, e in INTERESTS)) + '</p>')
    projects = section('pdf-projects', tr('Проекты РНФ', 'Russian Science Foundation projects'),
        list_html([anchor(f'https://rscf.ru/project/{n}/', n) + ' · ' + esc(tr(r,e)) for n,r,e in GRANTS]))
    thesis = section('pdf-thesis', tr('Магистерская диссертация', 'Master’s thesis'),
        '<p><strong>' + esc(TEXT[lang]['thesistitle']) + '</strong><br>' +
        tr('НИУ ВШЭ, 2026.', 'HSE University, 2026.') + ' ' + anchor(THESIS, 'DOI: '+THESIS.rsplit('org/',1)[1]) + '</p>')

    articles = []
    for p in sorted(PAPERS, key=lambda p:p['year'], reverse=True):
        title = p['ru_title'] if ru else p['title']
        desc = f'{p["journal"]}, {p["year"]}, {p["details"]}.'
        if p.get('type') == 'communication':
            desc += ' Communication.'
        articles.append(f'<strong>{esc(title)}</strong><br>{esc(p["authors"])}<br>'
                        f'<span class="detail">{esc(desc)}</span> {anchor("https://doi.org/"+p["doi"],"DOI: "+p["doi"],"doi")}')
    article_section = section('pdf-articles', tr('Журнальные публикации', 'Journal publications'), list_html(articles))

    published = []
    for _year,r,e,ar,ae,vr,ve,edn in PROCEEDINGS:
        link = ' ' + anchor('https://elibrary.ru/'+edn.lower(), tr('Карточка РИНЦ','eLIBRARY record')) if edn else ''
        published.append(f'<strong>{esc(tr(r,e))}</strong><br>{esc(tr(ar,ae))}<br>'
                         f'<span class="detail">{esc(tr(vr,ve))}</span>{link}')
    notes = '' if ru else '<p>English titles of Russian-language proceedings are translations.</p>'
    proceedings_section = section('pdf-proceedings', tr('Публикации в сборниках конференций', 'Conference proceedings'), list_html(published), notes)

    presentations = []
    for year,dr,de,nr,ne,lr,le,br,be,sr,se,url in CONFERENCES:
        date = ' '.join(x for x in (tr(dr,de),year) if x)
        presentations.append(f'<strong>{esc(tr(br,be))}</strong><br>{esc(tr(nr,ne))}<br>'
                             f'<span class="detail">{esc(tr(lr,le))} · {esc(date)} · {esc(tr(sr,se))}</span> '
                             + anchor(url,tr('Источник','Source')))
    talks = section('pdf-talks', tr('Личные выступления на конференциях', 'Personal conference presentations'), list_html(presentations))
    return research + projects + thesis + article_section + proceedings_section + talks


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def export():
    server = http.server.ThreadingHTTPServer(('127.0.0.1',0), functools.partial(Quiet,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'), args=['--no-sandbox'])
            page = browser.new_page(color_scheme='light')
            for lang,route in [('en','/cv/'),('ru','/ru/cv/')]:
                ru = lang == 'ru'
                page.goto(f'http://127.0.0.1:{server.server_port}'+route,wait_until='networkidle')
                contact = '<p class="pdf-contact">' + anchor('mailto:'+EMAIL,EMAIL) + ' · ' + anchor(BASE+('/ru/' if ru else '/'),'nikdubitskiy.github.io') + '</p>'
                contact += '<p class="pdf-contact">' + ('Персональная страница НИУ ВШЭ: ' if ru else 'HSE University profile: ') + anchor(PROFILES['HSE University'],'hse.ru/staff/dubitskiy') + '</p>'
                page.evaluate("""({name, contact, appendix, base})=>{
                    document.documentElement.dataset.theme='light';
                    document.querySelector('h1').textContent=name;
                    document.querySelector('.page-heading .eyebrow').textContent='Curriculum vitae';
                    document.querySelector('.page-heading').insertAdjacentHTML('beforeend',contact);
                    document.querySelector('#cv-profiles').insertAdjacentHTML('afterend',appendix);
                    for (const a of document.querySelectorAll('a[href^="/"]')) {
                        a.setAttribute('href',new URL(a.getAttribute('href'),base).href);
                    }
                }""", {'name':TEXT[lang]['name'],'contact':contact,'appendix':appendix(lang),'base':BASE})
                page.add_style_tag(content=CSS)
                page.evaluate('document.fonts.ready')
                page.pdf(path=str(ROOT/'assets'/f'nikita-dubitskiy-cv-{lang}.pdf'),format='A4',
                         scale=0.88,print_background=True,display_header_footer=True,
                         header_template='<span></span>',footer_template=FOOTER,
                         margin={'top':'13mm','bottom':'15mm','left':'14mm','right':'14mm'})
                print('Exported full CV:',lang)
            browser.close()
    finally:
        server.shutdown()


if __name__ == '__main__':
    export()
