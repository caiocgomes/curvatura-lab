# Laboratório de curvatura

Um experimento pequeno para testar conjecturas de geometria diferencial com um verificador barato. A ideia não é provar um teorema de imediato. É construir uma máquina de refutação: o LLM propõe uma desigualdade, o script calcula os invariantes e um único contraexemplo mata a conjectura.

O alvo inicial é a relação entre escalar de Ricci, Ricci ao quadrado, Kretschmann e Weyl ao quadrado em métricas exatas.

## O que está aqui

- `curvatura.py`: define quatro métricas, calcula Christoffel, Riemann, Ricci, escalar de Ricci, Kretschmann e Weyl, e avalia em um ponto.
- `conjecturas.py`: testa uma lista de conjecturas contra a biblioteca. Uma conjectura universal morre no primeiro contraexemplo.
- `resultados_curvatura.txt`: saída numérica das quatro métricas.
- `resultados_conjecturas.txt`: veredito de cada conjectura.
- `run.sh`: roda tudo e regenera os resultados.
- `PROMPT.md`: prompt para um LLM propor novas conjecturas no formato do laboratório.

## Métricas da primeira rodada

1. **Schwarzschild**: vácuo esférico. Serve para calibrar o código. O valor conhecido é `K = 48 M^2 / r^6`.
2. **Reissner-Nordström**: esférico com carga. Tem `R = 0`, mas `Ricci2 != 0`, então não é vácuo. É o caso que separa `K` de `C2`.
3. **de Sitter no patch estático**: maximamente simétrico. Tem `R = 12 H^2`, `Ricci2 = 36 H^4`, `K = 24 H^4` e `C2 = 0`.
4. **FLRW de poeira com `a(t) = t^(2/3)`**: cosmologia espacialmente plana. Tem `R = 4/(3 t^2)` e `C2 = 0`.

A biblioteca é pequena de propósito. Ela não cobre Kerr, Bianchi, ondas gravitacionais ou soluções com matéria. O objetivo é ter um ciclo de teste que rode em segundos e que possa crescer.

## Invariantes

Com a convenção

```text
R^a_{bcd} = d_c Gamma^a_{bd} - d_d Gamma^a_{bc}
            + Gamma^a_{ce} Gamma^e_{bd}
            - Gamma^a_{de} Gamma^e_{bc}
```

o script calcula:

- `R = g^{ab} R_{ab}`
- `Ricci2 = R_{ab} R^{ab}`
- `K = R_{abcd} R^{abcd}`
- `C2 = C_{abcd} C^{abcd}`

O tensor de Weyl usa a decomposição padrão

```text
C_{abcd} = R_{abcd}
  - 1/(n-2) (g_ac R_bd - g_ad R_bc + g_bd R_ac - g_bc R_ad)
  + R/((n-1)(n-2)) (g_ac g_bd - g_ad g_bc)
```

O caso de Sitter é o teste de sanidade: `C2` tem que dar zero. Se a decomposição ou o sinal estiverem errados, esse teste falha.

## Como rodar

```bash
cd /opt/data/projetos/fisica/curvatura
./setup.sh
./run.sh
```

Para um caso só:

```bash
.venv/bin/python curvatura.py --metric rn --point r=0.2
```

Para saída JSON:

```bash
.venv/bin/python curvatura.py --metric all --json
.venv/bin/python conjecturas.py --json
```

## Resultados da primeira rodada

Pontos usados: `M=1`, `Q=0.5`, `H=1`, `r=3` para Schwarzschild e RN, `r=0.5` para de Sitter, `t=1` para FLRW.

```text
Schwarzschild      R=0          Ricci2=0          K=0.065844     C2=0.065844
Reissner-Nordström R=0          Ricci2=3.81e-05   K=0.055403     C2=0.055327
de Sitter          R=12         Ricci2=36         K=24           C2=0
FLRW poeira        R=1.333333   Ricci2=1.777778   K=2.962963     C2=0
```

Conjecturas testadas:

- `R = 0` em todas as métricas: **morta** em de Sitter.
- `K = C2` em todas as métricas: **morta** em de Sitter.
- `K >= Ricci2` em todas as métricas: **morta** em de Sitter, onde `24 < 36`.
- `K = C2` no vácuo: **sobrevive** em Schwarzschild.
- `C2 = 0` em métricas conformemente planas: **sobrevive** em de Sitter e FLRW.
- `R^2 <= 4 Ricci2` em todas as métricas: **sobrevive** na biblioteca.
- `K >= |C2|` em todas as métricas: **sobrevive** na biblioteca.

Sobreviver não é prova. Significa que a conjectura passou pelos casos testados e merece uma tentativa de demonstração ou uma busca mais ampla por contraexemplo.

## Critério de refutação

Uma conjectura é considerada morta quando existe pelo menos um caso da biblioteca, em um ponto admissível, em que o predicado é falso fora da tolerância numérica.

- Para conjecturas universais, basta um contraexemplo.
- Para conjecturas restritas a uma classe, basta um membro da classe falhar.
- Para conjecturas simbólicas, o ideal é `simplify(predicado) == 0` ou uma identidade equivalente para parâmetros arbitrários.
- Para conjecturas numéricas, use mais de um ponto por métrica. Um ponto só é um teste, não uma varredura.

O script usa tolerância `1e-8` ou `1e-9`, dependendo da conjectura. Ajuste se o problema tiver escalas muito grandes.

Para adicionar uma conjectura, inclua um item em `CONJECTURES`:

```python
Conjecture(
    "K >= 0 no vácuo esférico",
    {"schwarzschild"},
    lambda inv, val: val["K"] >= -1e-9,
    "O Kretschmann não fica negativo no caso testado.",
)
```

O predicado recebe a expressão simbólica e os valores numéricos. Use `inv` quando quiser uma identidade exata e `val` quando quiser comparar números.

## O que o LLM faz e o que ele não faz

O LLM é útil para:

- propor novas desigualdades e ansätze;
- traduzir uma ideia física em uma expressão simbólica;
- escrever o código de teste;
- sugerir métricas que separam duas conjecturas;
- resumir onde a conjectura falhou.

O LLM não é o juiz. A decisão é do CAS e do cálculo explícito. Uma frase plausível não vale nada se `K - C2` não simplifica a zero.

## Próximos passos

1. Adicionar Kerr em coordenadas de Boyer-Lindquist. O cálculo simbólico é mais pesado, mas o caso é essencial para separar vácuo estacionário de vácuo esférico.
2. Adicionar Bianchi I com fatores de escala independentes. É o primeiro caso anisotrópico e deve quebrar algumas conjecturas que sobrevivem por simetria demais.
3. Adicionar uma onda pp ou uma métrica com matéria, para testar `K >= |C2|` fora de simetria esférica.
4. Testar conjecturas envolvendo o tensor de Weyl e o tipo de Petrov, não só escalares.
5. Para cada conjectura sobrevivente, tentar uma prova simbólica para a classe inteira ou uma varredura numérica em uma grade de parâmetros.
6. Só depois pensar em dimensões maiores. Em `D > 4`, a classificação de Weyl é mais rica e o espaço de invariantes cresce.

## Limitações

- O script calcula tudo em coordenadas e com SymPy. Para métricas grandes, isso fica lento. xAct ou Cadabra são mais adequados.
- A biblioteca não é uma amostra aleatória de soluções. Ela é enviesada para casos com simetria e forma fechada.
- As tolerâncias numéricas não substituem uma prova.
- O sinal de `C2` depende da convenção de Riemann. O teste de de Sitter fixa a convenção usada aqui.
