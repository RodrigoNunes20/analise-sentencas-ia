# Feedback de TI — análise de temas

**[Abrir demonstração pública](https://rodrigo-nunes-portfolio-ti.charmingpigeon128.chatgpt.site/feedback-ti/)** · [Vitrine do portfólio](https://rodrigo-nunes-portfolio-ti.charmingpigeon128.chatgpt.site/)

O antigo exercício de análise de sentenças foi reformulado para apoiar a leitura de feedbacks de suporte técnico. É um classificador determinístico por palavras-chave: não usa LLM nem afirma prever sentimentos ou causalidade.

- Leitura de mensagens UTF-8, uma por linha.
- Classificação multirrótulo em temas de redes, acesso, impressão, desempenho, e-mail, segurança e atendimento.
- Frequências de temas e termos, exportação JSON/CSV e relatório HTML e Markdown.
- Dados sintéticos, sem informações de clientes ou credenciais.

## Executar

Python 3.10+ (biblioteca padrão).

```bash
python src/analyze.py --input inputs/sentences.txt --outdir outputs
python -m unittest discover -s tests -v
```

Abra `outputs/report.html` para ver o relatório. Os arquivos de exemplo são derivados das mensagens fictícias em `inputs/sentences.txt`.

## Limitações

A classificação usa vocabulário explícito e pode ignorar sinônimos, ironia e contexto. Uma mensagem pode contar em vários temas. Resultados servem de apoio à revisão humana.
