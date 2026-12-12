# Prompt para gerar conjecturas

Use este prompt com um LLM que tenha acesso à pasta ou ao conteúdo de `curvatura.py` e `resultados_curvatura.txt`.

```text
Você é um físico teórico trabalhando em relatividade geral exata.

Abaixo estão quatro métricas e quatro invariantes: R, Ricci2, K (Kretschmann) e C2 (Weyl ao quadrado). Os valores numéricos estão em resultados_curvatura.txt. O código que calcula os invariantes está em curvatura.py.

Sua tarefa é propor 10 conjecturas novas que relacionem esses invariantes ou que caracterizem uma classe de métricas. Para cada conjectura, entregue:

1. uma frase precisa, com quantificadores;
2. o domínio: todas as métricas, vácuo, esférico, conformemente plano, etc.;
3. o motivo físico ou geométrico para acreditar nela;
4. um possível contraexemplo, se você suspeitar que ela falha;
5. uma forma de testar em menos de 30 segundos.

Regras:
- Não proponha conjecturas que sejam identidades algébricas triviais.
- Não use "provavelmente" como se fosse teorema.
- Se a conjectura só vale em um subconjunto, diga o subconjunto.
- Se ela precisa de uma métrica que não está na biblioteca, diga qual.
- Separe o que é consequência dos dados do que é intuição sua.
```

Depois, transforme as melhores em `Conjecture` dentro de `conjecturas.py` e rode:

```bash
.venv/bin/python conjecturas.py
```

O LLM propõe. O CAS decide.
