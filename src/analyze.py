"Análise determinística de feedbacks fictícios de TI, uma mensagem por linha."
import argparse
import csv
import html
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

STOP = set('a o as os de da do das dos em no na nos nas e ou que um uma uns umas para por com sem ao aos foi ficou durante apos mais menos muito varios usuario equipe durante'.split())
TOPICS = {
    'Redes': {'internet','rede','wifi','conexao','wi fi','conectividade'},
    'Acesso': {'senha','acesso','conta','bloqueado','login'},
    'Impressão': {'impressora','impressao','fila','papel'},
    'Desempenho': {'lento','lentidao','travando','memoria','cpu'},
    'E-mail': {'email','e mail','sincronizou','sincronizacao','outlook'},
    'Segurança': {'phishing','suspeita','fraude','golpe'},
    'Atendimento': {'atendimento','suporte','comunicacao','procedimento'},
}
def normalize(text):
    return ''.join(ch for ch in unicodedata.normalize('NFKD',text.lower()) if not unicodedata.combining(ch))

def tokenize(text):
    return [t for t in re.findall(r'[a-z]+',normalize(text)) if len(t)>2 and t not in STOP]

def classify(line):
    text=' '+re.sub(r'[^a-z0-9]+',' ',normalize(line)).strip()+' '
    return [topic for topic,words in TOPICS.items() if any(' '+word+' ' in text for word in words)] or ['Sem categoria']

def analyze(text):
    lines=[l.strip() for l in text.splitlines() if l.strip()]
    if not lines: raise ValueError('O arquivo não contém mensagens.')
    if len(lines)>100000: raise ValueError('Máximo de 100 mil mensagens.')
    categories=Counter()
    keywords=Counter()
    for line in lines:
        categories.update(classify(line))
        keywords.update(tokenize(line))
    return {'messages':len(lines),'topics':dict(sorted(categories.items(),key=lambda x:(-x[1],x[0]))),'keywords':dict(sorted(keywords.items(),key=lambda x:(-x[1],x[0]))[:15])}

def safe_cell(s):
    return "'"+s if s.lstrip().startswith(('=','+','-','@')) else s

def write_report(data,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    (out/'summary.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for name in ('topics','keywords'):
        with (out/f'{name}.csv').open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f);w.writerow(['termo','frequencia']);w.writerows((safe_cell(k),v) for k,v in data[name].items())
    rows='\n'.join(f'| {k} | {v} |' for k,v in data['topics'].items())
    (out/'report.md').write_text(f"# Relatório de feedback de TI\n\nMensagens analisadas: {data['messages']}\n\n| Categoria | Menções |\n|---|---:|\n{rows}\n\nUma mensagem pode pertencer a várias categorias. Contagem descritiva por palavras-chave, não causalidade ou análise de sentimento.\n",encoding='utf-8')
    bars=''.join(f'<li><span>{html.escape(k)}</span><meter min="0" max="{data["messages"]}" value="{v}"></meter><b>{v}</b></li>' for k,v in data['topics'].items())
    kws=''.join(f'<tr><td>{html.escape(k)}</td><td>{v}</td></tr>' for k,v in data['keywords'].items())
    template='''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Feedback de TI</title><style>*{box-sizing:border-box}body{font:16px/1.55 system-ui;margin:0;background:#eef3f8;color:#16304b}main{max-width:920px;margin:auto;padding:30px 18px}section{background:white;padding:20px;border:1px solid #d1dce7;border-radius:12px;margin:14px 0}h1{letter-spacing:-.03em}ul{list-style:none;padding:0}li{display:grid;grid-template-columns:1fr 1fr 35px;gap:10px;align-items:center;padding:8px 0}meter{width:100%;height:25px}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:9px;border-bottom:1px solid #dbe4ec}</style></head><body><main><h1>Feedback de TI — análise de temas</h1><p>Relatório demonstrativo de classificação por palavras-chave. Uma mensagem pode pertencer a múltiplas categorias.</p><section><h2>Mensagens: __COUNT__</h2><ul>__BARS__</ul></section><section><h2>Termos mais frequentes</h2><table><thead><tr><th>Termo</th><th>Contagem</th></tr></thead><tbody>__WORDS__</tbody></table></section><p>Contagem descritiva; não implica causalidade ou sentimento. Dados sintéticos de portfólio.</p></main></body></html>'''
    (out/'report.html').write_text(template.replace('__COUNT__',str(data['messages'])).replace('__BARS__',bars).replace('__WORDS__',kws),encoding='utf-8')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',default='inputs/sentences.txt');p.add_argument('--outdir',default='outputs');a=p.parse_args()
    try:
        source=Path(a.input)
        if source.stat().st_size>10_000_000: raise ValueError('Arquivo excede 10 MB.')
        data=analyze(source.read_text(encoding='utf-8-sig'));write_report(data,a.outdir)
    except (OSError,UnicodeError,ValueError) as exc:p.exit(2,f'Erro: {exc}\n')
    print(f"{data['messages']} mensagens analisadas; relatórios em {a.outdir}")
if __name__=='__main__':main()
