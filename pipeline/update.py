"""Atualiza site/data/observatorio.json a partir das consultas feitas pelo Claude ao MCP da Stilingue.

Uso:  python3 pipeline/update.py [--agora 2026-12-18T08:00]

Lê todos os .json de pipeline/in/ (salvos pelas ferramentas do MCP) e reconhece cada um pelo conteúdo:
  - warroom_query path=linechart ............ total diário de publicações do grupo
  - data_chart postedAt x channel ........... publicações por dia e canal
  - data_chart postedAt com filtro de tema .. publicações por dia de um assunto
  - warroom_query path=publicacoes .......... publicações mais compartilhadas de um dia
O que não vier nas consultas é mantido do arquivo atual (ex.: rede, perfis, eventos).
"""
import argparse, collections, datetime as dt, glob, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from classify import public_post

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'site', 'data', 'observatorio.json')
INDIR = os.path.join(ROOT, 'pipeline', 'in')
META = os.path.join(ROOT, 'pipeline', 'temas_meta.json')
INICIO = '2026-11-06'
TZ = dt.timezone(dt.timedelta(hours=-3))
CHN = {'Twitter': 'X', 'Instagram': 'Instagram', 'News': 'Portais', 'Facebook': 'Facebook', 'YouTube': 'YouTube',
       'FacebookComments': 'Comentários no Facebook', 'YouTubeComments': 'Comentários no YouTube'}
CH_ORDER = ['X', 'Instagram', 'Portais', 'Facebook', 'YouTube', 'Comentários no Facebook', 'Comentários no YouTube', 'Outros']
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']


def ms_to_day(ms):
    return (dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc) + dt.timedelta(hours=-3)).date().isoformat()


def scale(cnt, total):
    s = sum(cnt.values())
    if not s:
        return {k: (total if k == 'X' else 0) for k in CH_ORDER}
    raw = {k: cnt.get(k, 0) * total / s for k in CH_ORDER}
    out = {k: int(v) for k, v in raw.items()}
    for k in sorted(raw, key=lambda k: -(raw[k] - int(raw[k])))[:total - sum(out.values())]:
        out[k] += 1
    return out


def load_inputs():
    totals, chd, temas, posts = {}, collections.defaultdict(collections.Counter), {}, []
    for f in sorted(glob.glob(os.path.join(INDIR, '*'))):
        try:
            j = json.load(open(f))
        except Exception:
            print('  ignorado (não é JSON):', os.path.basename(f)); continue
        if isinstance(j, list):
            if j and isinstance(j[0], dict) and 'post_url' in j[0]:
                posts += j; continue
        if isinstance(j, dict) and isinstance(j.get('data'), list) and j['data'] and j['data'][0][0] == 'total_posts':
            for d, n in j['data'][1]:
                totals[d[:10].replace('/', '-')] = n
            continue
        if isinstance(j, dict) and 'points' in j:
            flt = json.loads(j.get('filter') or '{}')
            pts = j['points']
            if 'themes' in flt:
                nome = flt['themes']['value'][0].rsplit('_', 1)[0].replace('MPOX · ', '')
                c = collections.Counter()
                for p in pts:
                    c[ms_to_day(p['x'])] += p['z']
                temas[nome] = c
            elif pts and isinstance(pts[0].get('y'), str):
                for p in pts:
                    chd[ms_to_day(p['x'])][CHN.get(p['y'], 'Outros')] += p['z']
            continue
        print('  ignorado (formato desconhecido):', os.path.basename(f))
    return totals, chd, temas, posts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--agora', help='data e hora da atualização (padrão: agora, horário de Brasília)')
    args = ap.parse_args()
    agora = dt.datetime.fromisoformat(args.agora) if args.agora else dt.datetime.now(TZ).replace(tzinfo=None)
    hoje = agora.date().isoformat()

    D = json.load(open(DATA))
    totals, chd, temas_in, posts = load_inputs()
    print(f'Entradas: {len(totals)} dias de total, {len(chd)} dias por canal, {len(temas_in)} assuntos, {len(posts)} publicações')

    # ---------- série diária ----------
    base = {e['d']: e for e in D['serie']}
    dias = sorted(set(base) | {d for d in totals if INICIO <= d <= hoje})
    serie = []
    for d in dias:
        b = base.get(d, {})
        painel = totals.get(d, b.get('painel', 0))
        if d in chd:
            canais, dc = scale(chd[d], painel), sum(chd[d].values())
        elif b.get('canais') and b.get('painel') == painel:
            canais, dc = b['canais'], b.get('dc', painel)
        else:
            canais, dc = scale(collections.Counter(b.get('canais') or {}), painel), b.get('dc', painel)
        e = {'d': d, 'painel': painel, 'canais': canais, 'dc': dc or painel, 'parcial': d == hoje}
        for k in ('x_orig', 'autores'):
            if k in b:
                e[k] = b[k]
        serie.append(e)
    D['serie'] = serie
    completos = [e for e in serie if not e['parcial']]
    ultimo = completos[-1]['d']

    # ---------- assuntos ----------
    meta = json.load(open(META)) if os.path.exists(META) else {}
    antigos = {t['tema']: t for t in D['temas']}
    dc = {e['d']: e['dc'] for e in serie}
    mes_cur = ultimo[:7]
    y, m = int(mes_cur[:4]), int(mes_cur[5:7])
    mes_prev = f'{y - (m == 1)}-{(m - 2) % 12 + 1:02d}'
    temas = []
    for nome in set(antigos) | set(temas_in):
        old = antigos.get(nome, {})
        cnt = temas_in.get(nome) or collections.Counter({z['d']: z['n'] for z in old.get('serie', [])})
        ser = [{'d': e['d'], 'n': cnt.get(e['d'], 0), 'pct': round(100 * cnt.get(e['d'], 0) / dc[e['d']], 1) if dc[e['d']] else 0} for e in serie]
        total = sum(z['n'] for z in ser)
        if not total:
            continue
        def pct_mes(mm):
            n = sum(z['n'] for z in ser if z['d'].startswith(mm))
            b = sum(dc[z['d']] for z in ser if z['d'].startswith(mm))
            return round(100 * n / b, 1) if b else 0
        info = meta.get(nome, {})
        temas.append({'tema': nome, 'total': total, 'pct': round(100 * total / sum(dc.values()), 1),
                      'pct_prev': pct_mes(mes_prev), 'pct_cur': pct_mes(mes_cur), 'serie': ser,
                      'desc': info.get('desc') or old.get('desc', ''), 'termos': info.get('termos') or old.get('termos', [])})
    temas.sort(key=lambda t: -t['total'])
    D['temas'] = temas
    D['ranking'] = {'temas': [{'tema': t['tema']} for t in temas]}

    # ---------- publicações por dia ----------
    novos = collections.defaultdict(list)
    for p in posts:
        try:
            d = dt.datetime.strptime(p['date'][:10], '%d/%m/%Y').date().isoformat()
        except Exception:
            continue
        x = public_post(p)
        if x:
            novos[d].append(x)
    for d, L in novos.items():
        seen, R = set(), []
        for x in sorted(L, key=lambda z: -z['sh']):
            if x['t'][:80] in seen:
                continue
            seen.add(x['t'][:80]); R.append(x)
        D['dias'][d] = R[:5]

    # ---------- números do topo ----------
    pico = max(completos, key=lambda e: e['painel'])
    ult30 = [e['painel'] for e in completos[-30:]]
    K = D['kpi']
    K.update({
        'painel_total': sum(e['painel'] for e in serie),
        'hoje': serie[-1]['painel'] if serie[-1]['parcial'] else 0,
        'media30': round(sum(ult30) / len(ult30)),
        'pico': pico,
        'atualizado': agora.strftime('%d/%m/%Y %Hh'),
        'periodo': f"{dias[0][8:10]}/{dias[0][5:7]} a {ultimo[8:10]}/{ultimo[5:7]}/{ultimo[:4]}",
        'mes_cur': MESES[m - 1], 'mes_prev': MESES[int(mes_prev[5:7]) - 1],
    })
    D['canais'] = {k: sum(e['canais'][k] for e in serie) for k in CH_ORDER}
    D['canais_ordem'] = CH_ORDER

    json.dump(D, open(DATA, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'OK · {len(serie)} dias ({dias[0]} a {dias[-1]}) · total {K["painel_total"]:,} · hoje {K["hoje"]:,} · '
          f'pico {pico["d"]} ({pico["painel"]:,}) · {len(temas)} assuntos · {len(novos)} dias com publicações novas'.replace(',', '.'))


if __name__ == '__main__':
    main()
