"""Classificação dos autores das publicações exibidas na janela de cada dia.

Só entram perfis públicos: instituições, imprensa e páginas de notícia,
páginas de entretenimento, profissionais de saúde e figuras públicas.
Publicações que expõem o diagnóstico de pessoas comuns ficam de fora.
"""
import re

FIG = {
    'gildovigor': 'Gil do Vigor', 'padilhando': 'Alexandre Padilha', 'rafachalub': 'Rafa Chalub',
    'janjalula': 'Janja Lula da Silva', 'leolinshumor': 'Léo Lins', 'paulopinheirorj': 'Paulo Pinheiro',
    'paulopinheirorio': 'Paulo Pinheiro', 'danielsoranz': 'Daniel Soranz', 'nataliabonavides': 'Natália Bonavides',
    'fabiofelixdf': 'Fábio Felix', 'leoprates': 'Leo Prates', 'luizbacci': 'Luiz Bacci',
    'doutormaravilha': 'Doutor Maravilha', 'cortezpsol': 'Guilherme Cortez', 'erikakhilton': 'Erika Hilton',
    'tainadepaularj': 'Tainá de Paula', 'taliriapetrone': 'Talíria Petrone', 'pabllovittar': 'Pabllo Vittar',
    'thelminha': 'Thelma Assis',
}
POP = {
    'hugogloss': 'Hugo Gloss', 'choquei': 'Choquei', 'updatecharts': 'Update Charts', 'alfinetei': 'Alfinetei',
    'fuxiquemos': 'Fuxiquemos', 'repassamos': 'Repassamos', 'bregapope': 'Brega Pope',
    'bombadosartistas': 'Bomba dos Artistas', 'noticianasredes': 'Notícia nas Redes', 'poptime': 'POPTime',
    'bchartsnet': 'BCharts', 'centralreality': 'Central Reality', 'bralternativo_': 'Brasil Alternativo',
    'qgdopop': 'QG do POP', 'teatualizou': 'Te Atualizou', 'maisbrasil': 'Mais Brasil',
    'sitepheeno': 'Site Pheeno', 'obahiapost': 'O Bahia Post',
}
EXTRA = {
    'midianinja': 'imprensa', 'guiadeniteroi': 'imprensa', '9nemaranhao': 'imprensa', 'prefjoaopessoa': 'inst',
    'estadao': 'imprensa', 'gazetadeitauna': 'imprensa', 'piauitv2': 'imprensa', 'programainteressa': 'imprensa',
    'osulmatogrossense': 'imprensa', 'rianeazevedo.md': 'saude', 'frednicacio': 'saude',
    'drfrednicacio': 'saude', 'agencia_lupa': 'imprensa',
}
# perfis que nunca entram (pessoas comuns que relataram a própria infecção, etc.)
BLOCK = {'raphaeldumaresq', 'zediogopt', 'lucasraniel_', 'vandersonpiresof', 'vitormencarelli', 'raphagomess'}

INST = re.compile(r'(prefeitura|saude|sesa|secretaria|^gov|governo|semus|sesau|ufrj|ufc|unasus|conselho|coren|crf|cfo_|universidade|canalgov|minsaude|riosaude|promocaodasaude|sesap)', re.I)
NEWS = re.compile(r'(news|noticia|jornal|^tv|tv$|\.globo|^g1|globo|portal|folha|metropoles|cnn|radio|band|record|sbt|uol|^icl|lupa|diario|informa|^agora|post$|feed|foco|flash|^rj|^bd|enfoco|tribuna|opovo|correio|olhovivo|reporter|bastidores|acontece|online|24h|cidade|mirante|aratu|arapuan|jangadeiro|brasiliense|deolhoem|pauta|tvbrasil|vivabem)', re.I)
HEALTH = re.compile(r'^(dr|dra)[._a-z]|infecto|enferm|medic', re.I)
PRIV = re.compile(r'(Josu[eé]|Vitor|Victor|Caio Dias|jovem Caio|Vanderson|empres[aá]rio com mpox|empres[aá]rio Jos|tive mpox|j[aá] tive|imunizadoh|morador de Mag[eé]|LUTO EM MAG|DJ carioca|relatam momentos|diagnosticado com mpox, o|internado h[aá]|est[aá] internad[oa])', re.I)

KIND_LABEL = {'inst': 'Instituição', 'imprensa': 'Imprensa', 'pop': 'Página de notícias pop',
              'saude': 'Profissional de saúde', 'figura': 'Figura pública'}


def kind(author):
    a = (author or '').lower()
    if a in BLOCK:
        return None, None
    if a in FIG:
        return 'figura', FIG[a]
    if a in POP:
        return 'pop', POP[a]
    if a in EXTRA:
        return EXTRA[a], None
    if INST.search(a):
        return 'inst', None
    if NEWS.search(a):
        return 'imprensa', None
    if HEALTH.search(a):
        return 'saude', None
    return None, None


def platform(url):
    u = url or ''
    if 'twitter.com' in u or 'x.com' in u:
        return 'X'
    if 'instagram' in u:
        return 'Instagram'
    if 'facebook' in u:
        return 'Facebook'
    if 'youtube' in u:
        return 'YouTube'
    return 'Web'


def public_post(p):
    """Devolve o post no formato do site, ou None se não puder ser exibido."""
    k, nome = kind(p.get('author'))
    t = (p.get('text') or '').strip()
    if not k or not p.get('post_url') or not t or PRIV.search(t):
        return None
    t = re.sub(r'\s*https://t\.co/\w+', '', t)
    return {'a': p['author'], 'n': nome or p['author'], 'k': KIND_LABEL[k], 't': t[:420], 'u': p['post_url'],
            'sh': p.get('shares') or 0, 'lk': p.get('likes') or 0, 'c': platform(p['post_url'])}
