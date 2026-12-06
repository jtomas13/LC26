import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _():
    from z3 import Bool, And, Or, Not, Solver, sat, unsat, substitute

    return And, Bool, Not, Or, Solver, sat, substitute, unsat


@app.function
# Código desenvolvido com apoio de LLM.

def tabela_markdown(cabecalhos, linhas):
    """Constrói uma tabela Markdown a partir dos seus dados."""

    def linha(valores):
        return "| " + " | ".join(map(str, valores)) + " |"

    return "\n".join([
        linha(cabecalhos),
        linha(["---"] * len(cabecalhos)),
        *[linha(valores) for valores in linhas]
    ])


@app.cell
def _(mo):
    mo.accordion({
        "Enunciado original do exercício": mo.md(r"""
    # Trabalho Prático 3 — Exercício 1: Exclusão mútua num anel com testemunho

    ## Contexto

    Um dos protocolos mais simples de **exclusão mútua** distribuída organiza
    os processos num anel e faz circular entre eles um único **testemunho**
    (*token*). Um processo só pode entrar na secção crítica quando tem o
    testemunho. Ao sair, passa-o ao vizinho seguinte.

    Como há um só testemunho, nunca podem estar dois processos na secção
    crítica ao mesmo tempo. Este argumento informal apoia-se em factos que
    não estão escritos em nenhuma das regras de transição. Para provar a
    segurança, um algoritmo de verificação tem de descobrir sozinho um
    invariante suficientemente forte.

    Este exercício usa o protocolo para comparar as técnicas de verificação
    de segurança do **Capítulo 4**:

    - a $k$-indução, já usada no TP2;
    - o algoritmo **PDR** (*Property Directed Reachability*);
    - o algoritmo de **interpolantes e invariantes** da 1ª parte;
    - o **Spacer**, o *solver* de CHCs do Z3.

    ## O sistema

    Há $N$ processos, numerados $0,1,\dots,N-1$ e dispostos em anel: o
    sucessor do processo $i$ é o processo $i+1 \bmod N$. O estado do
    processo $i$ é dado por três variáveis booleanas:

    | variável | significado |
    |---|---|
    | $w_i$ | o processo está **à espera** de entrar na secção crítica |
    | $c_i$ | o processo está **na secção crítica** |
    | $t_i$ | o processo **tem o testemunho** |

    Um processo está **inativo** quando $\neg w_i \land \neg c_i$.

    **Estado inicial.** Todos os processos estão inativos e só o processo
    $0$ tem o testemunho:

    $$\mathsf{I} \;\equiv\; \bigwedge_{i}\big(\neg w_i \land \neg c_i\big)\;\land\; t_0 \;\land\; \bigwedge_{i\neq 0}\neg t_i$$

    **Transições.** Em cada transição move-se **um único** processo $i$,
    segundo uma das quatro regras seguintes. As variáveis que a regra não
    menciona mantêm o seu valor.

    | regra | condição | efeito |
    |---|---|---|
    | **pedir** | processo $i$ inativo | $w_i' = \mathtt{True}$ |
    | **entrar** | $w_i \land t_i$ | $w_i' = \mathtt{False}$, $c_i' = \mathtt{True}$ |
    | **sair** | $c_i$ | $c_i' = \mathtt{False}$, $t_i' = \mathtt{False}$, $t_{i+1 \bmod N}' = \mathtt{True}$ |
    | **passar** | processo $i$ inativo e $t_i$ | $t_i' = \mathtt{False}$, $t_{i+1 \bmod N}' = \mathtt{True}$ |

    **Estado de erro.** Dois processos na secção crítica:

    $$\mathsf{E} \;\equiv\; \bigvee_{i<j}\, c_i \land c_j$$

    **Variante com regeneração** (alínea 4). Acrescenta-se uma quinta regra,
    que modela a recuperação de um testemunho perdido:

    | regra | condição | efeito |
    |---|---|---|
    | **regenerar** | $w_i \land \neg t_i$ | $t_i' = \mathtt{True}$ |

    ## Pretende-se

    1. Construir o SFOTS proposicional em Z3, parametrizado por $N$.
    2. Mostrar que a $k$-indução usada no TP2 falha para valores pequenos
       de $k$, mesmo com traços simples. Apresentar o contra-exemplo ao passo
       indutivo e explicar por que não é acessível.
    3. Verificar a segurança do sistema com dois algoritmos:
        - o PDR, usando a implementação `pdr_lia.py` que está no
          [repositório LC](https://github.com/jmvalenca/LC.git);
        - o algoritmo de interpolantes e invariantes da 1ª parte, com os
          interpolantes calculados via CHCs.

        Em ambos os casos extrair o invariante indutivo obtido e verificá-lo
        de forma independente.
    4. Considerar a variante em que um processo à espera e sem testemunho
       pode regenerar um testemunho (recuperação de perda). Ambos os
       algoritmos da alínea anterior devem detetar a insegurança; apresentar
       um traço de erro obtido com BMC.
    5. Comparar, para $N$ crescente, o comportamento do PDR, do algoritmo de
       interpolantes e invariantes e do Spacer: tempo de execução, número de
       iterações e dimensão do invariante obtido.

    ## Requisitos obrigatórios

    O teu notebook tem de expor os elementos seguintes, com o comportamento
    indicado. Os nomes são sugestões que facilitam a correção; podes usar
    outros, desde que documentes a correspondência.

    ### `anel(N, regenera=False)` — o SFOTS (R1, alínea 1)

    Uma função que devolve o SFOTS $\Sigma = \langle \mathsf{X}, \mathsf{I}, \mathsf{T}, \mathsf{E}\rangle$
    do anel com $N$ processos. O resultado deve dar acesso a:

    - o vetor de variáveis de estado $\mathsf{X}$ e o vetor $\mathsf{X}'$ dos seus "clones";
    - os predicados $\mathsf{I}(\mathsf{X})$ e $\mathsf{E}(\mathsf{X})$;
    - a relação de transição $\mathsf{T}(\mathsf{X},\mathsf{X}')$.

    Deve também ser possível instanciar estes predicados sobre outras
    cópias das variáveis (por exemplo $\mathsf{X}_0,\dots,\mathsf{X}_k$),
    porque o BMC, a $k$-indução e o algoritmo de interpolantes precisam
    delas. Com `regenera=True` a relação de transição inclui a regra
    **regenerar**.

    ### `k_inducao(S, k)` — $k$-indução (R2, alínea 2)

    Devolve o resultado do caso base e do passo indutivo para o SFOTS `S`.
    Quando o passo indutivo falha, devolve também o contra-exemplo, isto é,
    a sequência de $k+1$ estados. O notebook deve mostrar esse
    contra-exemplo de forma legível e explicar por que não é acessível a
    partir de $\mathsf{I}$.

    ### PDR e interpolantes (R3, alínea 3)

    - **PDR.** Usa o `PDR` de `pdr_lia.py`, sem o reimplementar. Esse código
      trabalha com variáveis inteiras e com CFAs. Cabe-te construir a
      tradução do teu SFOTS para esse formato e justificá-la.
    - **Interpolantes e invariantes.** Uma função `itp_mc(S, ...)` que
      implementa o algoritmo da 1ª parte do Capítulo 4, incluindo a rotina
      de procura do majorante. Os interpolantes são calculados com a função
      `interpolate` (CHCs/Spacer) da 3ª parte. A função devolve `safe`,
      com o invariante, ou `unsafe`, com o par de índices $(n,m)$ em que a
      insegurança foi detetada.
    - **Verificação independente.** Uma função `e_invariante(S, inv)` que
      verifica, sem recorrer a nenhum dos algoritmos acima, que `inv` é um
      invariante indutivo que separa $\mathsf{I}$ de $\mathsf{E}$. São três
      testes de insatisfazibilidade:
      $\mathsf{I}\land\neg\mathsf{inv}$,
      $\mathsf{inv}\land\mathsf{T}\land\neg\mathsf{inv}'$ e
      $\mathsf{inv}\land\mathsf{E}$.

    ### `bmc(S, K)` — traço de erro (R4, alínea 4)

    Devolve o traço mais curto, de comprimento $\le K$, de um estado inicial
    até um estado de erro, ou `None` se não existir. O traço deve ser
    apresentado indicando, em cada passo, **qual a regra** e **qual o
    processo** que se moveram.

    ### Comparação (R5, alínea 5)

    Uma tabela, com $N = 2, 3, 4, \dots$, que regista para cada algoritmo:

    - o resultado;
    - o tempo de execução;
    - o número de iterações (frames do PDR, pares $(n,m)$ do algoritmo de
      interpolantes);
    - a dimensão do invariante (por exemplo, o número de lemas ou de
      cláusulas).

    A tabela inclui a versão segura e a variante com regeneração.

    ## Notas técnicas

    - **`pdr_lia.py` e variáveis booleanas.** O PDR do repositório só
      aceita variáveis `Int`. Uma tradução possível representa cada
      booleano por um inteiro restringido a $\{0,1\}$. As restrições de
      domínio têm de estar nas relações $\tau$ de **todos** os ramos que
      escrevem em $\mathsf{X}'$. O SFOTS cabe num CFA com um só local de
      trabalho: `system → do` (inicialização), `do → do` (transição) e
      `do → error` (guarda $\mathsf{E}$).
    - **Interpolantes quantificados.** O interpolante devolvido pelo Spacer
      através de `interpolate` pode conter quantificadores. Quando é
      reutilizado numa nova chamada (por exemplo, na rotina do majorante),
      o Spacer responde muitas vezes `unknown`. Num domínio finito, como
      este, os quantificadores podem ser eliminados com `z3.Tactic('qe')`.
    - **Escala.** O PDR de `pdr_lia.py` é didático. Para este problema,
      conta com tempos da ordem de minutos a partir de $N=5$. A comparação
      deve parar num $N$ em que todos os algoritmos ainda respondam num
      tempo razoável, e o notebook deve dizer onde fica esse limite.

    ## Como testar/validar

    O notebook tem de verificar automaticamente:

    - que, para pequenos $N$ (por exemplo $N\le 3$), a resposta de cada
      algoritmo coincide com uma exploração exaustiva dos estados
      acessíveis. Basta uma pesquisa em largura, que serve de referência
      independente;
    - que todo o invariante devolvido passa em `e_invariante`;
    - que o traço de erro devolvido por `bmc` é de facto um traço do SFOTS:
      começa num estado inicial, cada passo satisfaz $\mathsf{T}$ e acaba
      num estado de erro;
    - que os três algoritmos concordam entre si em todos os casos da tabela
      da alínea 5.

    ## O que é deixado ao teu critério

    Desde que justificadas no notebook, ficam ao teu critério:

    - a representação do SFOTS (classe, dicionário, funções sobre listas de
      variáveis…);
    - a estratégia de incremento dos índices $(n,m)$ no algoritmo de
      interpolantes e o limite de iterações da rotina do majorante;
    - os limites de tempo e de iterações usados em cada algoritmo;
    - a forma de apresentar os invariantes. Por exemplo, podes simplificá-los
      e explicar o que dizem sobre o protocolo.

    ## Extensões opcionais (bónus)

    - **Invariante à mão.** Escreve à mão um invariante indutivo que
      traduza o argumento informal da secção "Contexto". Mostra que é
      indutivo e compara-o com os invariantes que os algoritmos encontram.
    - **$k$-indução reforçada.** Mostra que a $k$-indução passa a funcionar
      quando se reforça a propriedade com esse invariante.
    - **Outras variantes.** Por exemplo, dois testemunhos com dois recursos
      distintos, ou um anel bidirecional. Discute quais continuam seguras.
    - **PDR proposicional.** Compara o `pdr_lia.py` com a implementação
      `pysmt` da 2ª parte do Capítulo 4. Explica por que é que esta última
      não termina neste problema e o que lhe falta.
    """)
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Introdução

    Neste trabalho estudamos um protocolo de exclusão mútua
    distribuída, no qual os processos estão organizados em anel
    e partilham um testemunho que controla o acesso à secção crítica.

    O objetivo consiste em modelar formalmente o protocolo e
    verificar a sua segurança através de diferentes técnicas:
    k-indução, PDR, interpolantes e invariantes, e Spacer.
    Estudamos também uma variante com regeneração do testemunho
    e utilizamos Bounded Model Checking (BMC) para obter traços
    de erro de comprimento mínimo.

    A implementação utiliza o Z3 para a representação simbólica
    do sistema e a resolução das consultas lógicas.
    A validação dos resultados inclui a verificação independente
    dos invariantes e a exploração explícita dos estados
    acessíveis através de pesquisa em largura (BFS).

    A comparação experimental analisa os tempos de execução,
    os indicadores de progresso e a dimensão dos invariantes.
    Como extensões opcionais, construímos invariantes à mão
    e estudamos o reforço da propriedade utilizada na k-indução.

    ## Organização do trabalho

    | Requisito | Componente | Secção |
    |---|---|---|
    | R1 | Construção e validação do SFOTS | 1 |
    | R2 | Verificação por k-indução | 2 |
    | R3 | PDR, interpolantes e validação de invariantes | 3 |
    | R4 | Variante com regeneração e BMC | 4 |
    | R5 | Comparação experimental dos algoritmos | 5 |
    | Extensões opcionais | Invariantes manuais e k-indução reforçada | 6 |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 1. Construção do SFOTS

    ## 1.1. Representação do sistema

    O sistema é representado por um SFOTS proposicional

    $$\Sigma = \langle X, I, T, E \rangle$$

    em que:

    - $X$ representa o vetor de variáveis de estado;
    - $I$ representa o predicado inicial;
    - $T$ representa a relação de transição;
    - $E$ representa o predicado de erro.

    Cada processo $i$ possui três variáveis booleanas: $w_i$, $c_i$
    e $t_i$, que indicam, respetivamente, se está à espera, na secção
    crítica ou se possui o testemunho.

    Optámos por representar o SFOTS através de um dicionário,
    mantendo as três listas de variáveis separadas e disponibilizando
    também os vetores completos:

    $$X = w \mathbin{+\!\!+} c \mathbin{+\!\!+} t$$

    $$X' = w' \mathbin{+\!\!+} c' \mathbin{+\!\!+} t'$$

    Consideramos $N \geq 2$, evitando a ambiguidade das regras de
    transferência quando um processo é o seu próprio sucessor.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1.2. Funções auxiliares

    A construção do SFOTS e a sua utilização nos algoritmos
    de verificação recorrem a três funções auxiliares:

    | Função | Finalidade |
    |---|---|
    | `clone` | Criar um vetor de estado identificado por uma etiqueta, mantendo a ordem das variáveis. |
    | `instanciar` | Substituir simultaneamente as variáveis de uma fórmula pelas de outro vetor. |
    | `transicao` | Construir uma regra a partir da guarda e das atualizações, preservando as restantes variáveis. |

    Se $M$ é o conjunto das variáveis atualizadas pela regra,
    a relação de transição correspondente é dada por:

    $$
    T_r(X,X')=
    G(X)
    \land
    \bigwedge_{v\in M}(v'=f_v(X))
    \land
    \bigwedge_{v\in X\setminus M}(v'=v)
    $$

    A última conjunção garante que as variáveis não mencionadas
    na regra mantêm o seu valor.
    """)
    return


@app.cell
def _(And, Bool, substitute):
    # Funções existentes, agrupadas sem alterações lógicas.
    # Código desenvolvido com apoio de LLM.

    def clone(S, tag):
        """Cria um vetor de estado identificado por uma etiqueta."""
        return [Bool(f"{v}__clone_{tag}") for v in S["X"]]


    def instanciar(formula, origem, destino):
        if len(origem) != len(destino):
            raise ValueError("Os vetores devem ter o mesmo comprimento.")

        return substitute(formula, *zip(origem, destino))


    def transicao(X, Xp, guarda, atualizacoes):
        if len(X) != len(Xp):
            raise ValueError("Os vetores devem ter o mesmo comprimento.")

        return And(guarda, *[
            vp == atualizacoes.get(v, v)
            for v, vp in zip(X, Xp)
        ])

    return clone, instanciar, transicao


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1.3. Implementação do SFOTS

    Inicialmente, todos os processos estão inativos e apenas
    o processo 0 possui o testemunho:

    $$
    I(X) =
    \bigwedge_{i=0}^{N-1}(\neg w_i \land \neg c_i)
    \land t_0
    \land \bigwedge_{i=1}^{N-1}\neg t_i
    $$

    Um estado é considerado de erro quando existem pelo menos
    dois processos na secção crítica:

    $$
    E(X) = \bigvee_{i<j}(c_i\land c_j)
    $$

    A relação de transição é obtida através da disjunção das
    fórmulas individuais de cada regra e processo:

    $$
    T(X,X') = \bigvee_{r,i}T_{r,i}(X,X')
    $$

    As fórmulas individuais são também armazenadas no dicionário
    do SFOTS, permitindo posteriormente identificar as regras
    executadas num traço.

    A variante com regeneração é ativada através do parâmetro
    `regenera`.

    Não são impostas restrições adicionais ao espaço de estados,
    uma vez que os invariantes do protocolo deverão ser descobertos
    pelos algoritmos de verificação.
    """)
    return


@app.cell
def _(And, Bool, Not, Or, transicao):
    # Código desenvolvido com apoio de LLM.

    def anel(N, regenera=False):
        if type(N) is not int or N < 2:
            raise ValueError(
                "N deve ser um inteiro maior ou igual a 2."
            )

        w = [Bool(f"w_{i}") for i in range(N)]
        c = [Bool(f"c_{i}") for i in range(N)]
        t = [Bool(f"t_{i}") for i in range(N)]

        wp = [Bool(f"w_{i}_p") for i in range(N)]
        cp = [Bool(f"c_{i}_p") for i in range(N)]
        tp = [Bool(f"t_{i}_p") for i in range(N)]

        X = w + c + t
        Xp = wp + cp + tp

        # Estado inicial
        I = And(
            *[Not(v) for v in w + c],
            t[0],
            *[Not(t[i]) for i in range(1, N)]
        )

        # Predicado de erro
        E = Or(*[
            And(c[i], c[j])
            for i in range(N)
            for j in range(i + 1, N)
        ])

        # Transições individuais
        regras = {}

        for i in range(N):
            j = (i + 1) % N
            inativo = And(Not(w[i]), Not(c[i]))

            regras["pedir", i] = transicao(
                X, Xp,
                inativo,
                {w[i]: True}
            )

            regras["entrar", i] = transicao(
                X, Xp,
                And(w[i], t[i]),
                {w[i]: False, c[i]: True}
            )

            regras["sair", i] = transicao(
                X, Xp,
                c[i],
                {c[i]: False, t[i]: False, t[j]: True}
            )

            regras["passar", i] = transicao(
                X, Xp,
                And(inativo, t[i]),
                {t[i]: False, t[j]: True}
            )

            if regenera:
                regras["regenerar", i] = transicao(
                    X, Xp,
                    And(w[i], Not(t[i])),
                    {t[i]: True}
                )

        # Relação de transição global
        T = Or(*regras.values())

        return {
            "N": N,
            "regenera": regenera,
            "w": w, "c": c, "t": t,
            "wp": wp, "cp": cp, "tp": tp,
            "X": X, "Xp": Xp,
            "I": I, "T": T, "E": E,
            "regras": regras,
        }

    return (anel,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1.4. Validação da construção

    Validamos o SFOTS através da comparação com a representação
    operacional `sucessores`, definida na secção seguinte.

    Para N = 2 e N = 3, nas duas variantes, enumeramos todas
    as valorações booleanas, incluindo estados inacessíveis.

    Para cada regra e processo, construímos a relação operacional:

    $$
    T^{op}_{r,i}=
    \bigvee_{s\xrightarrow{r,i}s'}
    (F_s(X)\land F_{s'}(X'))
    $$

    em que $F_s$ fixa as variáveis aos valores do estado $s$.

    A consulta

    $$T^{op}_{r,i}\not\leftrightarrow T_{r,i}$$

    deve ser insatisfazível, confirmando a equivalência nos dois
    sentidos. Verificamos também a relação global, o estado
    inicial, o predicado de erro, a ausência de transições de
    identidade e as operações de clonagem e instanciação.

    Esta validação confirma a correspondência entre as duas
    representações nas instâncias analisadas, não constituindo
    uma demonstração de segurança para qualquer N.
    """)
    return


@app.cell
def _(And, Not, Solver):
    # Código desenvolvido com apoio de LLM.

    def verificar(formula, esperado, descricao):
        solver = Solver()
        solver.add(formula)
        resultado = solver.check()

        assert resultado == esperado, (
            f"{descricao}: esperado {esperado}, obtido {resultado}"
        )


    def estado_teste(N, espera=(), critica=(), testemunho=()):
        """Representa um estado através de uma lista de booleanos."""
        return (
            [i in espera for i in range(N)]
            + [i in critica for i in range(N)]
            + [i in testemunho for i in range(N)]
        )


    def fixar_estado(X, valores):
        """Constrói um predicado que fixa os valores de um estado."""
        assert len(X) == len(valores)

        return And(*[
            v if valor else Not(v)
            for v, valor in zip(X, valores)
        ])

    return estado_teste, fixar_estado, verificar


@app.cell
def _(
    And,
    Or,
    anel,
    clone,
    estado_teste,
    fixar_estado,
    instanciar,
    mo,
    sat,
    unsat,
    verificar,
):
    # Código desenvolvido com apoio de LLM.

    from itertools import product as _product

    _linhas = []

    # Domínio de N.
    for _N in (0, 1, -1, 2.5):
        try:
            anel(_N)
        except ValueError:
            pass
        else:
            raise AssertionError(f"N inválido aceite: {_N}")

    # Validação sistemática das duas representações.
    for _N in (2, 3):
        for _regenera in (False, True):
            _S = anel(_N, regenera=_regenera)
            _X, _Xp = _S["X"], _S["Xp"]
            _caso = f"N={_N}, regenera={_regenera}"

            assert len(_X) == len(_Xp) == 3 * _N
            assert len(set(_X + _Xp)) == 6 * _N

            _nomes = ["pedir", "entrar", "sair", "passar"]
            if _regenera:
                _nomes.append("regenerar")

            _acoes = {(r, i) for r in _nomes for i in range(_N)}
            assert set(_S["regras"]) == _acoes

            _termos = {acao: [] for acao in _acoes}
            _erros = []
            _n_transicoes = 0

            for _estado in _product((False, True), repeat=3 * _N):
                _A = fixar_estado(_X, _estado)

                if sum(_estado[_N:2*_N]) >= 2:
                    _erros.append(_A)

                for _acao, _seguinte in sucessores(
                    _estado, _N, _regenera
                ):
                    assert _acao in _acoes

                    _D = fixar_estado(_Xp, _seguinte)
                    _termos[_acao].append(And(_A, _D))
                    _n_transicoes += 1

            # Equivalência de cada regra e processo.
            _relacoes = []

            for _acao, _formula in _S["regras"].items():
                _esperada = Or(*_termos[_acao])

                verificar(
                    _formula != _esperada, unsat,
                    f"{_caso}: equivalência de {_acao}"
                )

                _relacoes.append(_esperada)

            # Equivalência da relação de transição global.
            verificar(
                _S["T"] != Or(*_relacoes), unsat,
                f"{_caso}: relação global"
            )

            # Estado inicial e predicado de erro.
            _inicial = estado_teste(_N, testemunho=[0])

            verificar(
                _S["I"] != fixar_estado(_X, _inicial), unsat,
                f"{_caso}: estado inicial"
            )

            verificar(
                _S["E"] != Or(*_erros), unsat,
                f"{_caso}: predicado de erro"
            )

            verificar(
                And(_S["I"], _S["E"]), unsat,
                f"{_caso}: estado inicial sem erro"
            )

            # Ausência de transições de identidade.
            _identidade = And(*[v == vp for v, vp in zip(_X, _Xp)])

            verificar(
                And(_S["T"], _identidade), unsat,
                f"{_caso}: ausência de identidade"
            )

            _linhas.append([
                _N,
                "Regeneração" if _regenera else "Original",
                2 ** (3 * _N),
                len(_acoes),
                _n_transicoes,
                "OK"
            ])

    # Clones e instanciação dos predicados.
    _S = anel(2)
    _X0, _X1 = clone(_S, "X0"), clone(_S, "X1")

    assert len(_X0) == len(_X1) == len(_S["X"])

    _variaveis = _S["X"] + _S["Xp"] + _X0 + _X1
    assert len(set(_variaveis)) == len(_variaveis)

    assert all(a.eq(b) for a, b in zip(_X0, clone(_S, "X0")))

    _I0 = instanciar(_S["I"], _S["X"], _X0)
    _E0 = instanciar(_S["E"], _S["X"], _X0)
    _T01 = instanciar(
        _S["T"], _S["X"] + _S["Xp"], _X0 + _X1
    )

    _antes = estado_teste(2, testemunho=[0])
    _depois = estado_teste(2, espera=[0], testemunho=[0])

    verificar(
        _I0 != fixar_estado(_X0, _antes),
        unsat, "Instanciação de I"
    )

    verificar(
        _E0 != And(_X0[2], _X0[3]),
        unsat, "Instanciação de E"
    )

    verificar(
        And(_I0, _T01, fixar_estado(_X1, _depois)),
        sat, "Instanciação de T"
    )

    verificar(
        And(_I0, _T01, fixar_estado(_X1, _antes)),
        unsat, "Transição de identidade sobre clones"
    )

    mo.md(
        tabela_markdown(
            ["N", "Variante", "Valorações", "Regras",
             "Transições operacionais", "Validação"],
            _linhas
        )
        + "\n\n**Estado inicial, erro, domínio de N, regras, "
        "clones e instanciação: OK.**"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1.5. Exploração dos estados acessíveis

    Utilizamos uma pesquisa em largura (BFS) como referência
    independente para validar os algoritmos de verificação
    nas instâncias pequenas.

    Os estados são representados por tuplos de booleanos,
    seguindo a ordem das variáveis do SFOTS. Os sucessores
    são calculados diretamente a partir das regras do
    protocolo, sem consultar a relação de transição do Z3.

    A exploração utiliza uma fila e regista os predecessores
    e as ações dos estados visitados. O primeiro estado de
    erro encontrado permite reconstruir um traço de
    comprimento mínimo.

    A pesquisa prossegue até esgotar os estados acessíveis,
    permitindo determinar também o número total de estados
    e de estados de erro.

    A BFS é utilizada exclusivamente para validação,
    não fornecendo invariantes ou informação auxiliar aos
    algoritmos de verificação.
    """)
    return


@app.function
# Código desenvolvido com apoio de LLM.

def sucessores(estado, N, regenera=False):
    """Gera as ações permitidas e os respetivos estados sucessores."""

    w = estado[:N]
    c = estado[N:2*N]
    t = estado[2*N:]

    for i in range(N):
        j = (i + 1) % N
        inativo = not w[i] and not c[i]

        # Pedir
        if inativo:
            novo = list(estado)
            novo[i] = True
            yield ("pedir", i), tuple(novo)

        # Entrar
        if w[i] and t[i]:
            novo = list(estado)
            novo[i] = False
            novo[N+i] = True
            yield ("entrar", i), tuple(novo)

        # Sair
        if c[i]:
            novo = list(estado)
            novo[N+i] = False
            novo[2*N+i] = False
            novo[2*N+j] = True
            yield ("sair", i), tuple(novo)

        # Passar
        if inativo and t[i]:
            novo = list(estado)
            novo[2*N+i] = False
            novo[2*N+j] = True
            yield ("passar", i), tuple(novo)

        # Regenerar
        if regenera and w[i] and not t[i]:
            novo = list(estado)
            novo[2*N+i] = True
            yield ("regenerar", i), tuple(novo)


@app.cell
def _():
    # Código desenvolvido com apoio de LLM.

    from collections import deque


    def bfs(N, regenera=False):
        """Explora todos os estados acessíveis e procura um traço de erro."""

        if type(N) is not int or N < 2:
            raise ValueError("N deve ser um inteiro maior ou igual a 2.")

        # Estado inicial
        inicial = (
            (False,) * (2*N)
            + (True,)
            + (False,) * (N-1)
        )

        fila = deque([inicial])
        anteriores = {inicial: None}

        primeiro_erro = None
        n_erros = 0

        # Exploração dos estados acessíveis
        while fila:
            atual = fila.popleft()

            # Verificar se existem dois ou mais processos em crítica
            if sum(atual[N:2*N]) >= 2:
                n_erros += 1

                if primeiro_erro is None:
                    primeiro_erro = atual

            # Explorar os sucessores ainda não visitados
            for acao, seguinte in sucessores(atual, N, regenera):
                if seguinte not in anteriores:
                    anteriores[seguinte] = (atual, acao)
                    fila.append(seguinte)

        # Reconstrução do traço de erro
        traco = None

        if primeiro_erro is not None:
            estados = [primeiro_erro]
            acoes = []
            atual = primeiro_erro

            while anteriores[atual] is not None:
                anterior, acao = anteriores[atual]

                acoes.append(acao)
                estados.append(anterior)

                atual = anterior

            traco = {
                "estados": estados[::-1],
                "acoes": acoes[::-1]
            }

        return {
            "n_estados": len(anteriores),
            "n_erros": n_erros,
            "seguro": primeiro_erro is None,
            "traco": traco,
            "estados_acessiveis": set(anteriores)
        }

    return (bfs,)


@app.cell
def _(bfs):
    # Código desenvolvido com apoio de LLM.

    referencias_bfs = {
        (N, regenera): bfs(N, regenera)
        for N in (2, 3)
        for regenera in (False, True)
    }
    return (referencias_bfs,)


@app.cell
def _(mo, referencias_bfs):
    # Código desenvolvido com apoio de LLM.

    _casos = [
        (2, False, 12, 0, None),
        (2, True, 20, 1, 5),
        (3, False, 36, 0, None),
        (3, True, 116, 13, 5)
    ]

    _linhas, _tracos = [], []

    for _N, _regenera, _n_estados, _n_erros, _comprimento in _casos:
        _r = referencias_bfs[_N, _regenera]
        _traco = _r["traco"]

        assert _r["n_estados"] == _n_estados
        assert _r["n_erros"] == _n_erros
        assert _r["seguro"] == (_n_erros == 0)

        if _traco is None:
            assert _comprimento is None
            _k = "—"

        else:
            _estados, _acoes = _traco["estados"], _traco["acoes"]
            _k = len(_acoes)

            assert _k == _comprimento
            assert len(_estados) == _k + 1
            assert _estados[0] == (
                (False,) * (2*_N) + (True,) + (False,) * (_N-1)
            )

            for _i, _acao in enumerate(_acoes):
                assert (_acao, _estados[_i+1]) in sucessores(
                    _estados[_i], _N, _regenera
                )

            assert sum(_estados[-1][_N:2*_N]) >= 2

            _tracos.append(f"**Traço de erro para N = {_N}**")
            _tracos.append(f"- Estado inicial: `{_estados[0]}`")

            for _i, (_regra, _processo) in enumerate(_acoes):
                _tracos.append(
                    f"- Passo {_i+1}: {_regra}({_processo}) → `{_estados[_i+1]}`"
                )

        _linhas.append([
            _N, "Regeneração" if _regenera else "Original",
            _r["n_estados"], _r["n_erros"],
            "Sim" if _r["seguro"] else "Não", _k
        ])

    mo.md("\n\n".join([
        tabela_markdown(
            ["N", "Variante", "Estados acessíveis", "Estados de erro",
             "Seguro", "Comprimento"],
            _linhas
        ),
        "**Testes da BFS: OK**",
        "\n".join(_tracos)
    ]))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 2. Verificação por k-indução

    Pretende-se verificar a propriedade de segurança $P=\neg E$
    através da k-indução apresentada na segunda parte do Capítulo 3.

    O caso base verifica a inexistência de estados de erro
    acessíveis em menos de k transições. Para cada
    $j=0,\ldots,k-1$, verificamos a insatisfazibilidade de:

    $$
    I(X_0)\land
    \bigwedge_{i=0}^{j-1}T(X_i,X_{i+1})
    \land E(X_j)
    $$

    O passo indutivo verifica a insatisfazibilidade de:

    $$
    \bigwedge_{i=0}^{k-1}
    (\neg E(X_i)\land T(X_i,X_{i+1}))
    \land E(X_k)
    $$

    Ao contrário do caso base, o passo indutivo não restringe
    o primeiro estado através do predicado inicial.

    Consideramos apenas traços simples, acrescentando a condição:

    $$
    \bigwedge_{0\leq i<j\leq k}(X_i\neq X_j)
    $$

    Uma falha no passo indutivo não implica que o sistema seja
    inseguro, uma vez que o contraexemplo pode começar num estado
    inacessível.

    Utilizamos a BFS como referência independente para verificar
    a acessibilidade desses estados.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.1. Funções auxiliares

    As funções auxiliares seguintes permitem instanciar
    os predicados ao longo de um traço, construir consultas
    de erro, impor a simplicidade dos traços e extrair os
    estados concretos dos modelos do Z3.
    """)
    return


@app.cell
def _(And, Or, clone, instanciar):
    # Código desenvolvido com apoio de LLM.

    from z3 import is_true


    def predicados_traco(S, k):
        """Instancia os predicados do SFOTS num traço de k transições."""

        X = [clone(S, f"X{i}") for i in range(k + 1)]

        I = instanciar(S["I"], S["X"], X[0])

        T = [
            instanciar(
                S["T"],
                S["X"] + S["Xp"],
                X[i] + X[i+1]
            )
            for i in range(k)
        ]

        E = [
            instanciar(S["E"], S["X"], Xi)
            for Xi in X
        ]

        return X, I, T, E


    def erro_no_passo(I, T, E, j):
        """Fórmula que procura um erro após exatamente j transições."""

        return And(I, *T[:j], E[j])


    def traco_simples(X):
        """Impõe que todos os estados do traço sejam distintos."""

        return And(*[
            Or(*[
                a != b
                for a, b in zip(X[i], X[j])
            ])
            for i in range(len(X))
            for j in range(i + 1, len(X))
        ])


    def extrair_traco(modelo, X):
        """Extrai os estados concretos de um modelo do Z3."""

        return [
            tuple(
                is_true(modelo.eval(v, model_completion=True))
                for v in Xi
            )
            for Xi in X
        ]

    return erro_no_passo, extrair_traco, predicados_traco, traco_simples


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.2. Implementação da k-indução
    """)
    return


@app.cell
def _(
    Not,
    Solver,
    erro_no_passo,
    extrair_traco,
    predicados_traco,
    sat,
    traco_simples,
    unsat,
):
    # Código desenvolvido com apoio de LLM.

    def k_inducao(S, k):
        if type(k) is not int or k < 1:
            raise ValueError("k deve ser um inteiro positivo.")

        X, I, T, E = predicados_traco(S, k)

        # Caso base
        base = unsat
        traco_base = None

        for j in range(k):
            solver = Solver()
            solver.add(erro_no_passo(I, T, E, j))

            resultado = solver.check()

            if resultado == sat:
                base = sat
                traco_base = extrair_traco(
                    solver.model(), X[:j+1]
                )
                break

            if resultado != unsat:
                base = resultado

        # Passo indutivo
        solver = Solver()

        solver.add(
            *T,
            *[Not(Ei) for Ei in E[:-1]],
            E[-1],
            traco_simples(X)
        )

        passo = solver.check()
        contraexemplo = None

        if passo == sat:
            contraexemplo = extrair_traco(solver.model(), X)

        return {
            "base": base,
            "passo": passo,
            "traco_base": traco_base,
            "contraexemplo": contraexemplo
        }

    return (k_inducao,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.3. Testes e apresentação dos contraexemplos
    """)
    return


@app.cell
def _(anel, k_inducao, mo, referencias_bfs, sat, unsat):
    # Código desenvolvido com apoio de LLM.

    _linhas = []
    _contraexemplos = []

    for _N in (2, 3):
        _S = anel(_N)
        _bfs = referencias_bfs[_N, False]

        assert _bfs["seguro"]

        for _k in range(1, 6):
            _resultado = k_inducao(_S, _k)

            _base = _resultado["base"]
            _passo = _resultado["passo"]
            _traco = _resultado["contraexemplo"]

            assert _base == unsat
            assert _passo == (unsat if _N == 2 and _k == 5 else sat)

            _conclusao = "Seguro" if _passo == unsat else "Inconclusivo"
            _linhas.append([_N, _k, _base, _passo, _conclusao])

            if _passo == sat:
                # Validar o contraexemplo ao passo indutivo.
                assert len(_traco) == _k + 1
                assert len(set(_traco)) == len(_traco)

                assert all(
                    sum(s[_N:2*_N]) < 2 for s in _traco[:-1]
                )
                assert sum(_traco[-1][_N:2*_N]) >= 2

                assert _traco[0] not in _bfs["estados_acessiveis"]

                _estados = []

                for _i, _estado in enumerate(_traco):
                    _acao = "—"

                    if _i > 0:
                        _possiveis = [
                            acao for acao, seguinte
                            in sucessores(_traco[_i-1], _N)
                            if seguinte == _estado
                        ]

                        assert _possiveis

                        _regra, _processo = _possiveis[0]
                        _acao = f"{_regra}({_processo})"

                    _estados.append([
                        f"X{_i}", _acao,
                        tuple(map(int, _estado[:_N])),
                        tuple(map(int, _estado[_N:2*_N])),
                        tuple(map(int, _estado[2*_N:]))
                    ])

                _contraexemplos.append(
                    f"### Contraexemplo: N = {_N}, k = {_k}\n\n"
                    + tabela_markdown(
                        ["Estado", "Ação anterior", "w", "c", "t"],
                        _estados
                    )
                    + "\n\nO primeiro estado não é acessível, "
                    "de acordo com a BFS."
                )

    mo.md("\n\n".join([
        tabela_markdown(
            ["N", "k", "Caso base", "Passo indutivo", "Conclusão"],
            _linhas
        ),
        "**Testes da k-indução: OK**",
        *_contraexemplos
    ]))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 3. Verificação por PDR e interpolantes — R3

    ## 3.1. Verificação independente de invariantes

    Um predicado $J$ constitui um invariante indutivo de
    segurança se satisfizer três condições:

    | Condição | Propriedade | Consulta ao Z3 |
    |---|---|---|
    | Inicialização | $I(X)\Rightarrow J(X)$ | $I(X)\land\neg J(X)$ |
    | Preservação | $J(X)\land T(X,X')\Rightarrow J(X')$ | $J(X)\land T(X,X')\land\neg J(X')$ |
    | Exclusão do erro | $J(X)\Rightarrow\neg E(X)$ | $J(X)\land E(X)$ |

    A função `e_invariante` verifica a insatisfazibilidade
    das três consultas, independentemente do algoritmo
    utilizado para descobrir o candidato.

    Validamos a função através de candidatos que violam
    cada uma das condições e de um invariante válido
    num SFOTS auxiliar.
    """)
    return


@app.cell
def _(And, Not, Solver, instanciar, unsat):
    def e_invariante(S, inv):
        """Verifica se inv é um invariante indutivo de segurança."""

        inv_p = instanciar(inv, S["X"], S["Xp"])

        condicoes = {
            "inicializacao": And(S["I"], Not(inv)),
            "preservacao": And(inv, S["T"], Not(inv_p)),
            "exclusao_erro": And(inv, S["E"])
        }

        resultados = {}

        for nome, formula in condicoes.items():
            solver = Solver()
            solver.add(formula)
            resultados[nome] = solver.check()

        return {
            "valido": all(r == unsat for r in resultados.values()),
            "condicoes": resultados
        }

    return (e_invariante,)


@app.cell
def _(Bool, Not, anel, e_invariante, mo, sat, unsat):
    # Código desenvolvido com apoio de LLM.

    from z3 import BoolVal

    _S = anel(2)
    _b, _bp = Bool("b_teste"), Bool("bp_teste")

    _S_aux = {
        "X": [_b], "Xp": [_bp],
        "I": Not(_b), "T": _bp == _b, "E": _b
    }

    _testes = [
        ("False", _S, BoolVal(False), (sat, unsat, unsat)),
        ("True", _S, BoolVal(True), (unsat, unsat, sat)),
        ("¬E", _S, Not(_S["E"]), (unsat, sat, unsat)),
        ("¬b (SFOTS auxiliar)", _S_aux, Not(_b), (unsat, unsat, unsat))
    ]

    _linhas = []

    for _nome, _sistema, _inv, _esperado in _testes:
        _resultado = e_invariante(_sistema, _inv)
        _cond = _resultado["condicoes"]

        _obtido = (
            _cond["inicializacao"],
            _cond["preservacao"],
            _cond["exclusao_erro"]
        )

        assert _obtido == _esperado, (
            f"{_nome}: esperado {_esperado}, obtido {_obtido}"
        )

        assert _resultado["valido"] == all(r == unsat for r in _esperado)

        _linhas.append([
            _nome, *_obtido,
            "Sim" if _resultado["valido"] else "Não"
        ])

    mo.md(
        tabela_markdown(
            ["Candidato", "Inicialização", "Preservação",
             "Exclusão do erro", "Válido"],
            _linhas
        )
        + "\n\n**Testes da verificação de invariantes: OK**"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3.2. Verificação através do PDR

    Utilizamos a implementação original do PDR disponibilizada
    pelo professor no ficheiro
    [`cap4/pdr_lia.py`](https://github.com/jmvalenca/LC/blob/main/cap4/pdr_lia.py),
    sem modificar o algoritmo.

    Como esta implementação trabalha com variáveis inteiras
    e autómatos de fluxo de controlo (CFAs), traduzimos o SFOTS
    proposicional para essa representação.

    Os invariantes encontrados são posteriormente convertidos
    para as variáveis originais e validados através de
    `e_invariante`.
    """)
    return


@app.cell
def _():
    import z3
    from time import perf_counter
    from z3.z3util import get_vars

    return get_vars, perf_counter, z3


@app.cell
def _(z3):
    # Código original disponibilizado pelo professor.
    # Fonte: https://github.com/jmvalenca/LC/blob/main/cap4/pdr_lia.py
    # Implementação reutilizada sem alterações.

    def mbp(model, elim, fml):
        """Model-based projection: elimina as variáveis `elim` de `fml`, guiado por `model`.
        O resultado R satisfaz  model ⊨ R  e  R → ∃ elim · fml."""
        n = len(elim)
        arr = (z3.z3types.Ast * n)(*[v.as_ast() for v in elim])
        r = z3.Z3_qe_model_project(fml.ctx_ref(), model.model, n, arr, fml.as_ast())
        return z3.ExprRef(r, fml.ctx)

    def literais(f):
        """Fórmula (conjunção) -> lista de literais; igualdades inteiras partidas em ≤ e ≥."""
        f = z3.simplify(f)
        if z3.is_true(f):
            return []
        if z3.is_and(f):
            return [l for c in f.children() for l in literais(c)]
        if z3.is_eq(f) and z3.is_int(f.arg(0)):
            return [f.arg(0) <= f.arg(1), f.arg(0) >= f.arg(1)]
        return [f]

    def conj(cubo):
        return z3.And(cubo) if len(cubo) > 1 else (cubo[0] if cubo else z3.BoolVal(True))

    class CFA:
        """Variáveis inteiras, local inicial, local de erro e uma relação τ(X,X') por ramo."""

        def __init__(self, nomes, ramos, programa, init="system", error="error"):
            self.nomes = nomes
            self.X = [z3.Int(n) for n in nomes]
            self.Xp = [z3.Int(n + "'") for n in nomes]
            self.init, self.error = init, error
            self.ramos = ramos
            self.programa = programa
            self.locais = sorted({l for e in ramos for l in e},
                                    key=lambda l: (l != init, l == error))

        def linha(self, f):             # f(X) -> f(X')
            return z3.substitute(f, *zip(self.X, self.Xp))

        def entradas(self, l):              # ramos que chegam a l
            return [(a, t) for (a, b), t in self.ramos.items() if b == l]

    class Limite(Exception):
        pass

    class PDR:
        def __init__(self, S, generalizar=True, usar_mbp=True, max_N=10, max_passos=300):
            self.S, self.generalizar, self.usar_mbp = S, generalizar, usar_mbp
            self.max_N, self.max_passos = max_N, max_passos
            self.lemas = {l: [] for l in S.locais}    # local -> [[cubo, nível]] ; lema = ¬cubo
            self.N, self.passos, self.log = 0, 0, []

        def nota(self, acao, local, formula):
            self.log.append({"N": self.N, "ação": acao, "local": local, "fórmula": formula})

        def F(self, i, l):
            """Frame F_i(ℓ): conjunção dos lemas de nível ≥ i."""
            if l == self.S.init:
                return z3.BoolVal(True)
            if i == 0:
                return z3.BoolVal(False)
            return z3.And([z3.Not(conj(c)) for c, k in self.lemas[l] if k >= i])

        def tem_predecessor(self, cubo, l, i):
            """Algum ramo (a,l) com F_{i-1}(a) ∧ τ ∧ cubo' satisfazível?"""
            for a, tau in self.S.entradas(l):
                s = z3.Solver()
                s.add(self.F(i - 1, a), tau, self.S.linha(conj(cubo)))
                if s.check() == z3.sat:
                    return a, tau, s.model()
            return None

        def predecessor(self, tau, cubo, m):
            S = self.S
            if self.usar_mbp:      # cubo de (des)igualdades lineares: cobre infinitos estados
                return literais(mbp(m, S.Xp, z3.And(tau, S.linha(conj(cubo)))))
            return [v == m.eval(v, model_completion=True) for v in S.X]   # um só estado

        def generaliza(self, cubo, l, i):
            """Retira literais enquanto o cubo continuar sem predecessores em F_{i-1}."""
            if not self.generalizar:
                return cubo
            cubo = list(cubo)
            for lit in list(cubo):
                menor = [k for k in cubo if not k.eq(lit)]
                if self.tem_predecessor(menor, l, i) is None:
                    cubo = menor
            return cubo

        def novo_lema(self, cubo, l, nivel):
            for lem in self.lemas[l]:
                if len(lem[0]) == len(cubo) and all(a.eq(b) for a, b in zip(lem[0], cubo)):
                    lem[1] = max(lem[1], nivel)
                    return
            self.lemas[l].append([cubo, nivel])

        def bloqueia(self, cubo, l, i):
            """Trata a obrigação (cubo, l, i). Devolve None ou o caminho de um contra-exemplo."""
            S = self.S
            pilha = [(cubo, l, i, None)]
            while pilha:
                self.passos += 1
                if self.passos > self.max_passos:
                    raise Limite
                ob = pilha[-1]
                cubo, l, i, _ = ob
                if l == S.init:                       # P_system = True: é um estado inicial
                    caminho = []
                    while ob:
                        caminho.append(ob[1])
                        ob = ob[3]
                    self.nota("contra-exemplo", "", " → ".join(caminho))
                    return caminho
                r = self.tem_predecessor(cubo, l, i)
                if r is None:
                    g = self.generaliza(cubo, l, i)
                    j = i                             # empurra o lema o mais longe possível
                    while j < self.N and self.tem_predecessor(g, l, j + 1) is None:
                        j += 1
                    self.novo_lema(g, l, j)
                    self.nota(f"lema em F_{j}", l, str(z3.simplify(z3.Not(conj(g)))))
                    pilha.pop()
                else:
                    a, tau, m = r
                    p = self.predecessor(tau, cubo, m)
                    self.nota(f"obrigação de nível {i - 1}", a, str(conj(p)))
                    pilha.append((p, a, i - 1, ob))
            return None

        def propaga(self):
            """Empurra lemas; devolve i se F_i = F_{i+1} em todos os locais."""
            for i in range(1, self.N + 1):
                for l in self.S.locais:
                    for lem in self.lemas[l]:
                        if lem[1] == i and self.tem_predecessor(lem[0], l, i + 1) is None:
                            lem[1] = i + 1
                if all(k != i for l in self.S.locais for _, k in self.lemas[l]):
                    return i
            return None

        def resolve(self):
            S = self.S
            try:
                while self.N < self.max_N:
                    self.N += 1
                    self.nota("novo frame", "", f"N = {self.N}")
                    cex = self.bloqueia([], S.error, self.N)
                    if cex:
                        return "unsat", cex
                    i = self.propaga()
                    if i is not None:
                        self.nota("ponto fixo", "", f"F_{i} = F_{i + 1}")
                        return "sat", {l: z3.simplify(self.F(i + 1, l)) for l in S.locais}
            except Limite:
                self.nota("limite de passos", "", f"{self.max_passos} obrigações tratadas")
            return "unknown", None

    def e_modelo(S, inv):
            """Verificação independente: `inv` satisfaz todas as CHC's?"""
            if not z3.is_true(inv[S.init]):
                return False
            for (a, b), tau in S.ramos.items():
                s = z3.Solver()
                s.add(inv[a], tau, z3.Not(S.linha(inv[b])))
                if s.check() != z3.unsat:
                    return False
            s = z3.Solver()
            s.add(inv[S.error])
            return s.check() == z3.unsat

    def concretiza(S, caminho):
            """Valores concretos ao longo do caminho do contra-exemplo (BMC sobre esse caminho)."""
            E = [[z3.Int(f"{n}_{i}") for n in S.nomes] for i in range(len(caminho))]
            s = z3.Solver()
            for i, e in enumerate(zip(caminho, caminho[1:])):
                s.add(z3.substitute(S.ramos[e], *zip(S.X, E[i]), *zip(S.Xp, E[i + 1])))
            if s.check() != z3.sat:
                return None
            m = s.model()
            return [{"local": caminho[i],
                     **{n: m.eval(v, model_completion=True).as_long() for n, v in zip(S.nomes, E[i])}}
                    for i in range(len(caminho))]

    return CFA, PDR, concretiza, e_modelo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.2.1. Tradução e validação do CFA

    Representamos cada variável booleana $b$ por uma variável
    inteira $z$, substituindo $b$ pela expressão $z=1$ e
    restringindo o domínio a $\{0,1\}$:

    $$D(Z)=\bigwedge_{z\in Z}(0\leq z\leq1)$$

    Neste domínio, são válidas as equivalências:

    $$\neg(z=1)\equiv z=0$$

    $$(z'=1)\leftrightarrow(z=1)\equiv z'=z$$

    Estas equivalências permitem simplificar a representação
    das atribuições e condições de preservação.

    O CFA possui três locais: `system`, `do` e `error`.
    As relações dos seus ramos são:

    $$
    \tau_{system,do}=D(Z')\land\widehat I(Z')
    $$

    $$
    \tau_{do,do}=D(Z)\land\widehat T(Z,Z')\land D(Z')
    $$

    $$
    \tau_{do,error}=D(Z)\land\widehat E(Z)
    \land(Z'=Z)\land D(Z')
    $$

    As fórmulas são posteriormente simplificadas com o Z3.

    A tradução preserva a semântica do SFOTS sem acrescentar
    restrições ao comportamento do protocolo.
    """)
    return


@app.cell
def _(And, CFA, Not, instanciar, z3):
    # Código desenvolvido com apoio de LLM.

    def dominio_binario(Z):
        """Restringe as variáveis inteiras ao domínio {0,1}."""
        return And(*[
            And(z >= 0, z <= 1)
            for z in Z
        ])


    def para_cfa(S):
        """Traduz um SFOTS proposicional para um CFA inteiro."""

        nomes = [f"z_{v}" for v in S["X"]]

        Z = [z3.Int(n) for n in nomes]
        Zp = [z3.Int(n + "'") for n in nomes]

        D = dominio_binario(Z)
        Dp = dominio_binario(Zp)

        # Tradução dos predicados.
        I_int = instanciar(
            S["I"],
            S["X"],
            [z == 1 for z in Zp]
        )

        T_int = instanciar(
            S["T"],
            S["X"] + S["Xp"],
            [z == 1 for z in Z + Zp]
        )

        E_int = instanciar(
            S["E"],
            S["X"],
            [z == 1 for z in Z]
        )

        # Preservação das variáveis no ramo de erro.
        identidade = And(*[
            zp == z
            for z, zp in zip(Z, Zp)
        ])

        ramos = {
            ("system", "do"): And(Dp, I_int),
            ("do", "do"): And(D, T_int, Dp),
            ("do", "error"): And(D, E_int, identidade, Dp)
        }

        # Simplificação das expressões no domínio binário.
        substituicoes = []

        for z in Z + Zp:
            a = z == 1

            substituicoes.extend([
                (Not(a), z == 0),
                (a == z3.BoolVal(False), z == 0),
                (z3.BoolVal(False) == a, z == 0)
            ])

        # Simplificação das condições de preservação.
        for z, zp in zip(Z, Zp):
            substituicoes.extend([
                ((zp == 1) == (z == 1), zp == z),
                ((z == 1) == (zp == 1), z == zp)
            ])

        # Aplicar as substituições e simplificar cada ramo.
        ramos = {
            ramo: z3.simplify(
                z3.substitute(tau, *substituicoes)
            )
            for ramo, tau in ramos.items()
        }

        programa = (
            f"Anel com {S['N']} processos "
            f"(regenera={S['regenera']})"
        )

        return CFA(nomes, ramos, programa)

    return dominio_binario, para_cfa


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Validação da tradução**

    Relacionamos as variáveis booleanas com as respetivas
    representações inteiras e verificamos a equivalência
    entre os predicados do SFOTS e os ramos do CFA.

    Confirmamos também que todos os ramos produzem estados
    que respeitam as restrições do domínio binário.
    """)
    return


@app.cell
def _(
    And,
    Not,
    anel,
    dominio_binario,
    instanciar,
    mo,
    para_cfa,
    unsat,
    verificar,
):
    # Código desenvolvido com apoio de LLM.

    _linhas = []

    for _N in (2, 3):
        for _regenera in (False, True):
            _S = anel(_N, regenera=_regenera)
            _cfa = para_cfa(_S)

            _Z, _Zp = _cfa.X, _cfa.Xp
            _D, _Dp = dominio_binario(_Z), dominio_binario(_Zp)

            # Correspondência entre booleanos e inteiros.
            _L = And(*[
                b == (z == 1) for b, z in zip(_S["X"], _Z)
            ])
            _Lp = And(*[
                b == (z == 1) for b, z in zip(_S["Xp"], _Zp)
            ])

            _Ip = instanciar(_S["I"], _S["X"], _S["Xp"])
            _identidade = And(*[
                b == bp for b, bp in zip(_S["X"], _S["Xp"])
            ])

            # Relações esperadas e respetivas correspondências.
            _testes = [
                (("system", "do"), _Lp, And(_Dp, _Ip)),
                (("do", "do"), And(_L, _Lp), And(_D, _S["T"], _Dp)),
                (("do", "error"), And(_L, _Lp),
                 And(_D, _S["E"], _identidade, _Dp))
            ]

            _caso = f"N={_N}, regenera={_regenera}"

            for _ramo, _ligacao, _esperada in _testes:
                verificar(
                    And(_ligacao, _cfa.ramos[_ramo] != _esperada),
                    unsat, f"{_caso}: equivalência de {_ramo}"
                )

            # Todos os ramos produzem estados binários.
            for _ramo, _tau in _cfa.ramos.items():
                verificar(
                    And(_tau, Not(_Dp)),
                    unsat, f"{_caso}: domínio do ramo {_ramo}"
                )

            _linhas.append([
                _N, "Regeneração" if _regenera else "Original",
                "OK", "OK", "OK", "OK"
            ])

    traducao_cfa_validada = True

    mo.md(
        tabela_markdown(
            ["N", "Variante", "Inicialização",
             "Transição", "Erro", "Domínio"],
            _linhas
        )
        + "\n\n**Testes da tradução: OK**"
    )
    return (traducao_cfa_validada,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.2.2. Conversão dos invariantes

    O PDR devolve invariantes associados aos locais do CFA.
    Utilizamos o predicado do local `do`, substituindo cada
    variável inteira pela expressão:

    $$z\mapsto\operatorname{If}(b,1,0)$$

    em que $b$ é a variável booleana correspondente.

    Simplificamos a fórmula resultante e verificamos que
    não contém variáveis livres adicionais. Os testes
    confirmam a equivalência da conversão.
    """)
    return


@app.cell
def _(get_vars, instanciar, z3):
    def invariante_para_bool(S, cfa, inv_int):
        """Converte um invariante inteiro para o SFOTS original."""

        if len(cfa.X) != len(S["X"]):
            raise ValueError("Vetores de estado incompatíveis.")

        if not z3.is_bool(inv_int):
            raise ValueError("O invariante deve ser um predicado.")

        # Confirmar que o invariante depende apenas de cfa.X.
        if not set(get_vars(inv_int)).issubset(set(cfa.X)):
            raise ValueError(
                "O invariante inteiro contém variáveis adicionais."
            )

        inv = instanciar(
            inv_int,
            cfa.X,
            [z3.If(b, 1, 0) for b in S["X"]]
        )

        inv = z3.simplify(inv)

        # Confirmar que não ficaram variáveis livres adicionais.
        if not set(get_vars(inv)).issubset(set(S["X"])):
            raise ValueError(
                "O invariante convertido contém variáveis adicionais."
            )

        return inv

    return (invariante_para_bool,)


@app.cell
def _(
    And,
    Not,
    anel,
    invariante_para_bool,
    mo,
    para_cfa,
    unsat,
    verificar,
    z3,
):
    # Código desenvolvido com apoio de LLM.

    _S = anel(2)
    _cfa = para_cfa(_S)

    # Conversão de um predicado aritmético.
    _inv_int = _cfa.X[0] + _cfa.X[1] <= 1
    _inv_bool = invariante_para_bool(_S, _cfa, _inv_int)

    verificar(
        _inv_bool != Not(And(*_S["w"])),
        unsat, "Equivalência da conversão do invariante"
    )

    # Rejeição de variáveis adicionais.
    try:
        invariante_para_bool(
            _S, _cfa, _cfa.X[0] <= z3.Int("variavel_extra")
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Foi aceite uma variável adicional.")

    mo.md("**Testes da conversão de invariantes: OK**")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.2.3. Aplicação e resultados

    Aplicamos o PDR ao CFA, com generalização e MBP ativos, até 10 níveis
    de frames e 300 obrigações de prova.

    O resultado `sat` indica a existência de um modelo das CHCs;
    `unsat` indica a existência de um caminho de erro;
    `unknown` corresponde a uma procura inconclusiva.

    Validamos o modelo CFA através de `e_modelo` e o invariante
    convertido através de `e_invariante`.

    A análise semântica e estrutural dos certificados encontra-se na secção 6.3.
    """)
    return


@app.cell
def _(
    PDR,
    concretiza,
    e_invariante,
    e_modelo,
    invariante_para_bool,
    para_cfa,
    perf_counter,
    z3,
):
    # Código desenvolvido com apoio de LLM.

    def verificar_pdr(S, max_N=10, max_passos=300):
        """Aplica o PDR original e valida o resultado obtido."""

        cfa = para_cfa(S)

        pdr = PDR(
            cfa,
            generalizar=True,
            usar_mbp=True,
            max_N=max_N,
            max_passos=max_passos
        )

        inicio = perf_counter()
        resultado, testemunha = pdr.resolve()
        tempo = perf_counter() - inicio

        inv = None
        validacao_cfa = None
        validacao_sfots = None
        caminho = None
        caminho_concreto = None

        estado = "inconclusivo"
        motivo = None

        try:
            if resultado == "sat":
                validacao_cfa = e_modelo(cfa, testemunha)

                inv = invariante_para_bool(
                    S, cfa, testemunha["do"]
                )

                validacao_sfots = e_invariante(S, inv)

                if validacao_cfa and validacao_sfots["valido"]:
                    estado = "seguro"
                else:
                    motivo = "candidato_nao_validado"

            elif resultado == "unsat":
                caminho = testemunha
                caminho_concreto = concretiza(cfa, caminho)

                if caminho_concreto is not None:
                    estado = "inseguro"
                else:
                    motivo = "falha_concretizacao"

            elif resultado == "unknown":
                if pdr.passos > max_passos:
                    motivo = "limite_obrigacoes"
                elif pdr.N >= max_N:
                    motivo = "limite_frames"
                else:
                    motivo = "procura_inconclusiva"

        except (ValueError, KeyError, TypeError, z3.Z3Exception) as erro:
            motivo = f"Falha na extração ou validação: {erro}"

        return {
            "resultado": resultado,
            "estado": estado,
            "tempo": tempo,
            "motivo": motivo,
            "frames": pdr.N,
            "obrigacoes": pdr.passos,
            "invariante": inv,
            "validacao_cfa": validacao_cfa,
            "validacao_sfots": validacao_sfots,
            "caminho": caminho,
            "caminho_concreto": caminho_concreto
        }

    return (verificar_pdr,)


@app.cell
def _(apresentar_resultados_locais):
    # Código desenvolvido com apoio de LLM.

    apresentar_resultados_locais("PDR", False)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3.3. Algoritmo de interpolantes e invariantes

    ### 3.3.1. Infraestrutura de interpolação

    Seguimos o algoritmo apresentado na primeira parte
    do Capítulo 4, considerando os predicados de
    acessibilidade e insegurança:

    $$R_n\equiv I\land T^n$$

    $$U_m\equiv E\land B^m$$

    em que $B=T^{-1}$ representa a relação de transição
    inversa.

    Utilizando duas sequências distintas de clones,
    construímos:

    $$Q_{n,m}=R_n\land(X_n=Y_m)\land U_m$$

    Se esta fórmula for satisfazível, existe um traço
    de erro com $n+m$ transições.

    Caso contrário, procuramos um interpolante $C$ para:

    $$A=R_n\land(X_n=Y_m)$$

    $$B=U_m$$

    O interpolante depende apenas das variáveis livres
    comuns a $A$ e $B$ e satisfaz:

    $$A\Rightarrow C$$

    $$C\land B\Rightarrow\bot$$

    A interpolação é realizada através de cláusulas de
    Horn (CHCs), utilizando o Spacer do Z3, conforme a
    terceira parte do Capítulo 4.

    Os testes confirmam a equivalência da relação inversa,
    as condições de Craig e a utilização exclusiva das
    variáveis comuns. Verificamos também a eliminação de
    quantificadores e a inexistência de um interpolante
    separador quando as fórmulas são compatíveis.
    """)
    return


@app.cell
def _(And, instanciar):
    def transicao_inversa(S):
        """Constrói a relação de transição inversa do SFOTS."""

        return instanciar(
            S["T"],
            S["X"] + S["Xp"],
            S["Xp"] + S["X"]
        )


    def iguais(X, Y):
        """Constrói a igualdade entre dois vetores de estado."""

        if len(X) != len(Y):
            raise ValueError(
                "Os vetores devem ter o mesmo comprimento."
            )

        return And(*[
            x == y
            for x, y in zip(X, Y)
        ])

    return iguais, transicao_inversa


@app.cell
def _(And, sat, z3):
    # Código adaptado com apoio de LLM.
    # Base: Capítulo 4, 3.ª parte, páginas 5 e 6.
    # Funções free_vars e interpolate apresentadas pelo professor.


    def tem_quantificadores(f):
        """Verifica se uma fórmula contém quantificadores."""

        return z3.is_quantifier(f) or any(
            tem_quantificadores(filho)
            for filho in f.children()
        )


    def free_vars(f):
        """Obtém as variáveis livres de uma fórmula proposicional."""

        vistas = set()
        variaveis = set()

        def visitar(expr):
            if expr in vistas:
                return

            vistas.add(expr)

            if z3.is_quantifier(expr):
                raise ValueError(
                    "A fórmula deve estar livre de quantificadores."
                )

            if expr.decl().kind() == z3.Z3_OP_UNINTERPRETED:

                if not z3.is_const(expr) or not z3.is_bool(expr):
                    raise ValueError(
                        "Esperavam-se apenas variáveis booleanas."
                    )

                variaveis.add(expr)

            for filho in expr.children():
                visitar(filho)

        visitar(f)

        return variaveis


    # Código desenvolvido com apoio de LLM.

    def normalizar_interpolante(C):
        """Elimina quantificadores, quando necessário."""

        if tem_quantificadores(C):
            try:
                C = z3.Tactic("qe")(C).as_expr()
            except z3.Z3Exception:
                return None

        C = z3.simplify(C)

        if tem_quantificadores(C):
            return None

        return C


    # Adaptação da função interpolate do professor,
    # Código desenvolvido com apoio de LLM.

    def interpolate(A, B):
        """Calcula um interpolante de Craig através de CHCs."""

        As = free_vars(A)
        Bs = free_vars(B)

        shared = sorted(As & Bs, key=str)

        Itp = z3.FreshFunction(
            *[s.sort() for s in shared],
            z3.BoolSort()
        )

        C = Itp(*shared)

        # Condições definidoras do interpolante.
        chc0 = z3.Implies(A, C)
        chc1 = z3.Implies(
            And(C, B),
            z3.BoolVal(False)
        )

        # Evitar quantificações sobre conjuntos vazios.
        if As:
            chc0 = z3.ForAll(
                sorted(As, key=str), chc0
            )

        if Bs:
            chc1 = z3.ForAll(
                sorted(Bs, key=str), chc1
            )

        solver = z3.SolverFor("HORN")
        solver.add(chc0, chc1)

        resultado = solver.check()

        if resultado != sat:
            return resultado, None

        # Extrair e normalizar o interpolante.
        C = solver.model().eval(
            C, model_completion=False
        )

        C = normalizar_interpolante(C)

        if C is None:
            return z3.unknown, None

        # Confirmar que apenas depende das variáveis comuns.
        try:
            if not free_vars(C).issubset(As & Bs):
                return z3.unknown, None
        except ValueError:
            return z3.unknown, None

        return sat, C

    return free_vars, interpolate, normalizar_interpolante, tem_quantificadores


@app.cell
def _(
    And,
    anel,
    clone,
    estado_teste,
    fixar_estado,
    iguais,
    instanciar,
    mo,
    sat,
    transicao_inversa,
    unsat,
    verificar,
):
    # Código desenvolvido com apoio de LLM.

    # Equivalência da relação inversa.
    for _N in (2, 3):
        for _regenera in (False, True):
            _S = anel(_N, regenera=_regenera)
            _B = transicao_inversa(_S)
            _Y0, _Y1 = clone(_S, "Y0"), clone(_S, "Y1")

            _T_Y = instanciar(
                _S["T"], _S["X"] + _S["Xp"], _Y0 + _Y1
            )

            verificar(
                And(
                    iguais(_S["X"], _Y1),
                    iguais(_S["Xp"], _Y0),
                    _B != _T_Y
                ),
                unsat, f"Relação inversa: N={_N}, regenera={_regenera}"
            )

    # Exemplo de uma transição assimétrica.
    _S = anel(2)
    _X, _Xp = _S["X"], _S["Xp"]

    _antes = estado_teste(2, testemunho=[0])
    _depois = estado_teste(2, espera=[0], testemunho=[0])

    _direto = And(fixar_estado(_X, _antes), fixar_estado(_Xp, _depois))
    _inverso = And(fixar_estado(_X, _depois), fixar_estado(_Xp, _antes))

    verificar(
        And(_direto, _S["T"]), sat, "Pedido no sentido original"
    )
    verificar(
        And(_inverso, transicao_inversa(_S)), sat, "Pedido inverso"
    )
    verificar(
        And(_inverso, _S["T"]), unsat, "Pedido invertido em T"
    )

    # Igualdade entre vetores.
    verificar(
        And(fixar_estado(_X, _antes), fixar_estado(_Xp, _antes),
            iguais(_X, _Xp)),
        sat, "Estados iguais"
    )

    verificar(
        And(_direto, iguais(_X, _Xp)), unsat, "Estados diferentes"
    )

    try:
        iguais(_X, _Xp[:-1])
    except ValueError:
        pass
    else:
        raise AssertionError("Vetores de dimensões incompatíveis aceites.")

    mo.md("**Testes da transição inversa e igualdade: OK**")
    return


@app.cell
def _(
    And,
    Bool,
    Not,
    Or,
    anel,
    clone,
    free_vars,
    iguais,
    instanciar,
    interpolate,
    mo,
    normalizar_interpolante,
    sat,
    tem_quantificadores,
    unsat,
    verificar,
    z3,
):
    # Código desenvolvido com apoio de LLM.

    _a, _b = Bool("itp_teste_a"), Bool("itp_teste_b")
    _x, _y = Bool("itp_teste_x"), Bool("itp_teste_y")
    _q = Bool("itp_teste_q")

    # Caso representativo do protocolo.
    _S = anel(2)
    _X0, _Y0 = clone(_S, "X0"), clone(_S, "Y0")

    _R0 = instanciar(_S["I"], _S["X"], _X0)
    _U0 = instanciar(_S["E"], _S["X"], _Y0)

    # Pares incompatíveis e, quando aplicável, interpolante esperado.
    _testes = [
        ("Uma variável comum", And(_a, _x), And(Not(_a), _y), _a),

        ("Duas variáveis comuns",
         And(Or(_a, _b), _x),
         And(Not(_a), Not(_b), _y), Or(_a, _b)),

        ("SFOTS", And(_R0, iguais(_X0, _Y0)), _U0, None),

        ("A insatisfazível", And(_a, Not(_a)), _b, z3.BoolVal(False)),

        ("B insatisfazível", _a, And(_b, Not(_b)), z3.BoolVal(True))
    ]

    for _nome, _A, _B, _esperado in _testes:
        verificar(And(_A, _B), unsat, f"{_nome}: incompatibilidade")

        _r, _C = interpolate(_A, _B)
        assert _r == sat and _C is not None, _nome

        verificar(And(_A, Not(_C)), unsat, f"{_nome}: A implica C")
        verificar(And(_C, _B), unsat, f"{_nome}: C exclui B")

        assert not tem_quantificadores(_C)
        assert free_vars(_C).issubset(free_vars(_A) & free_vars(_B))

        if _esperado is not None:
            verificar(_C != _esperado, unsat, f"{_nome}: equivalência")

    # Eliminação de quantificadores.
    _quantificado = z3.Exists([_q], And(_q == _a, Or(_q, _b)))
    assert tem_quantificadores(_quantificado)

    for _formula in (_quantificado, Or(_a, _b)):
        _normalizado = normalizar_interpolante(_formula)

        assert _normalizado is not None
        assert not tem_quantificadores(_normalizado)
        assert free_vars(_normalizado).issubset({_a, _b})

        verificar(
            _normalizado != _formula,
            unsat, "Equivalência da normalização"
        )

    # Não existe interpolante separador para fórmulas compatíveis.
    _r, _C = interpolate(_a, _a)
    assert _r == unsat and _C is None

    mo.md(
        "**Testes da interpolação e normalização: OK**\n\n"
        "Foram verificadas as condições de Craig, a restrição "
        "às variáveis comuns e a eliminação de quantificadores."
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.3.2. Procura do majorante

    Quando o interpolante C não é um invariante da relação de
    transição T, procuramos um majorante M que contenha C,
    seja preservado por T e permaneça disjunto de U_m.

    Inicializamos M com o interpolante original.

    Em cada iteração, construímos:

    $$A=M(X_n)\land T(X_n,Y_m)$$

    Se $A\land U_m$ for satisfazível, a procura deste majorante
    termina sem sucesso.

    Caso contrário, calculamos um novo interpolante C* para
    o par $(A,U_m)$.

    Se $C^*\Rightarrow M$, então M é preservado por T e
    encontrámos o majorante pretendido.

    Caso contrário, atualizamos:

    $$M\gets M\lor C^*$$

    Repetimos este processo até encontrar um majorante,
    detetar o insucesso da procura ou atingir o limite de
    iterações.

    Seguimos a rotina apresentada na última página da primeira
    parte do Capítulo 4, utilizando a atualização por disjunção
    com o interpolante completo.

    O insucesso da procura não demonstra a insegurança do SFOTS,
    uma vez que o majorante pode incluir estados inacessíveis.

    Validamos a rotina em três situações: obtenção de um
    majorante indutivo, insucesso local num sistema seguro
    e esgotamento do limite de iterações.
    """)
    return


@app.cell
def _(And, Not, Or, instanciar, interpolate, sat, unsat, z3):
    # Código desenvolvido com apoio de LLM.
    # Base: Capítulo 4, 1.ª parte, página 22.


    def procura_majorante(S, C, Xn, Ym, Um, max_iter=20):
        """Procura um majorante indutivo do interpolante C."""

        if type(max_iter) is not int or max_iter < 1:
            raise ValueError(
                "max_iter deve ser um inteiro positivo."
            )

        # Passo a: inicializar o majorante sobre Xn.
        M = instanciar(C, Ym, Xn)

        T = instanciar(
            S["T"],
            S["X"] + S["Xp"],
            Xn + Ym
        )

        resultado = {
            "estado": "unknown",
            "majorante": None,
            "iteracoes": 0,
            "interpolacoes": 0,
            "motivo": "limite"
        }

        for i in range(1, max_iter + 1):
            resultado["iteracoes"] = i

            # Passo b: verificar se os sucessores de M
            # intersectam Um.
            A = And(M, T)

            solver = z3.Solver()
            solver.add(A, Um)
            r = solver.check()

            if r == sat:
                resultado.update(
                    estado="falha",
                    motivo="intersecao"
                )
                break

            if r != unsat:
                resultado["motivo"] = "consulta_inconclusiva"
                break

            # Passo c: calcular um novo interpolante.
            resultado["interpolacoes"] += 1

            r, C_novo = interpolate(A, Um)

            if r != sat or C_novo is None:
                resultado["motivo"] = "interpolacao_inconclusiva"
                break

            # Converter o interpolante de Ym para Xn.
            C_novo = instanciar(C_novo, Ym, Xn)

            # Passo d: testar se C_novo implica M.
            solver = z3.Solver()
            solver.add(C_novo, Not(M))
            r = solver.check()

            if r == unsat:
                resultado.update(
                    estado="sucesso",
                    majorante=M,
                    motivo=None
                )
                break

            if r != sat:
                resultado["motivo"] = "inclusao_inconclusiva"
                break

            # Passo e: alargar o majorante.
            M = z3.simplify(Or(M, C_novo))

        return resultado

    return (procura_majorante,)


@app.cell
def _(
    And,
    Bool,
    Not,
    Or,
    clone,
    e_invariante,
    instanciar,
    mo,
    procura_majorante,
    sat,
    unsat,
    verificar,
):
    # Código desenvolvido com apoio de LLM.

    _a, _b = Bool("maj_a"), Bool("maj_b")
    _ap, _bp = Bool("maj_ap"), Bool("maj_bp")

    _S = {
        "X": [_a, _b],
        "Xp": [_ap, _bp],
        "I": And(Not(_a), Not(_b)),
        "T": And(_ap == _a, _bp),
        "E": _a
    }

    _Xn, _Ym = clone(_S, "maj_X"), clone(_S, "maj_Y")

    _Um = instanciar(_S["E"], _S["X"], _Ym)
    _C = instanciar(_S["I"], _S["X"], _Ym)

    # 1. Obtenção de um majorante indutivo.
    _Cp = instanciar(_S["I"], _S["X"], _S["Xp"])

    verificar(
        And(_S["I"], _S["T"], Not(_Cp)),
        sat, "Interpolante inicial não indutivo"
    )

    _r = procura_majorante(_S, _C, _Xn, _Ym, _Um)
    assert _r["estado"] == "sucesso"
    assert _r["majorante"] is not None

    _M = instanciar(_r["majorante"], _Xn, _S["X"])

    assert e_invariante(_S, _M)["valido"]

    verificar(_M != Not(_a), unsat, "Majorante esperado")

    # 2. Insucesso local num sistema seguro.
    _S_falha = {
        **_S,
        "T": And(_ap == Or(_a, _b), _bp == _b)
    }

    _falha = procura_majorante(
        _S_falha, Not(_Ym[0]), _Xn, _Ym, _Um
    )

    assert _falha["estado"] == "falha"
    assert _falha["motivo"] == "intersecao"
    assert _falha["majorante"] is None

    assert e_invariante(_S_falha, _S_falha["I"])["valido"]

    # 3. Esgotamento do limite local.
    _limite = procura_majorante(
        _S, _C, _Xn, _Ym, _Um, max_iter=1
    )

    assert _limite["estado"] == "unknown"
    assert _limite["motivo"] == "limite"
    assert _limite["iteracoes"] == 1
    assert _limite["majorante"] is None

    mo.md(
        tabela_markdown(
            ["Caso", "Resultado", "Validação"],
            [
                ["Majorante indutivo", _r["estado"], "OK"],
                ["Interseção com Um", _falha["estado"], "OK"],
                ["Limite local", _limite["estado"], "OK"]
            ]
        )
        + "\n\nO insucesso local da procura não implica "
        "a insegurança do sistema.\n\n"
        "**Testes da procura do majorante: OK**"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.3.3. Algoritmo principal

    Seguimos o algoritmo da página 21 da primeira parte do Capítulo 4.

    Inicializamos $n=m=0$, com $R_0=I(X_0)$ e $U_0=E(Y_0)$.
    Em cada iteração, verificamos $Q_{n,m}$, definido na secção 3.3.1.

    Se Q for satisfazível, devolvemos `unsafe`. Caso contrário,
    calculamos um interpolante e verificamos a sua preservação por T.
    Se necessário, procuramos um majorante através da rotina anterior.

    Quando a procura falha ou atinge o limite local, incrementamos
    alternadamente n e m, começando por n:

    $$(0,0),(1,0),(1,1),(2,1),(2,2),\ldots$$

    Atualizamos os predicados através de:

    $$R_{n+1}=R_n\land T(X_n,X_{n+1})$$

    $$U_{m+1}=U_m\land B(Y_m,Y_{m+1})$$

    Limitamos n+m a 20 e cada procura do majorante a 20 iterações.

    O certificado encontrado é convertido para as variáveis originais
    e validado através de `e_invariante`. Apenas um candidato válido
    permite devolver `safe`.

    Uma consulta inconclusiva ou o esgotamento do limite exterior
    sem obtenção de um certificado produz `unknown`.
    """)
    return


@app.cell
def _(
    And,
    Not,
    clone,
    e_invariante,
    iguais,
    instanciar,
    interpolate,
    perf_counter,
    procura_majorante,
    sat,
    transicao_inversa,
    unsat,
    z3,
):
    # Código desenvolvido com apoio de LLM.
    # Base: Capítulo 4, 1.ª parte, página 21.


    def itp_mc(S, max_soma=20, max_iter_majorante=20):
        """Verificação de segurança por interpolantes e invariantes."""

        if type(max_soma) is not int or max_soma < 0:
            raise ValueError("max_soma deve ser um inteiro não negativo.")

        if type(max_iter_majorante) is not int or max_iter_majorante < 1:
            raise ValueError("max_iter_majorante deve ser um inteiro positivo.")

        inicio = perf_counter()

        # Passo 1: inicialização.
        n = m = 0

        Xn = clone(S, "X0")
        Ym = clone(S, "Y0")

        Rn = instanciar(S["I"], S["X"], Xn)
        Um = instanciar(S["E"], S["X"], Ym)

        B = transicao_inversa(S)

        resultado = {
            "resultado": "unknown",
            "motivo": "limite_exterior",
            "n": 0,
            "m": 0,
            "pares": 0,
            "iteracoes_majorante": 0,
            "interpolacoes": 0,
            "limites_majorante": 0,
            "invariante": None,
            "candidato": None,
            "validacao": None,
            "origem": None
        }

        candidato = None

        while True:

            resultado["n"] = n
            resultado["m"] = m
            resultado["pares"] += 1

            # Passo 2: verificar Q(n,m).
            A = And(Rn, iguais(Xn, Ym))

            solver = z3.Solver()
            solver.add(A, Um)
            r = solver.check()

            if r == sat:
                resultado.update(
                    resultado="unsafe",
                    motivo=None
                )
                break

            if r != unsat:
                resultado["motivo"] = "consulta_Q_inconclusiva"
                break

            # Passo 3: calcular o interpolante.
            resultado["interpolacoes"] += 1

            r, C = interpolate(A, Um)

            if r != sat or C is None:
                resultado["motivo"] = "interpolacao_inconclusiva"
                break

            # Converter C para as variáveis originais.
            C_X = instanciar(C, Ym, S["X"])
            C_Xp = instanciar(C_X, S["X"], S["Xp"])

            # Passo 4: testar a invariância de C.
            solver = z3.Solver()
            solver.add(C_X, S["T"], Not(C_Xp))
            r = solver.check()

            if r == unsat:
                candidato = C_X
                resultado["origem"] = "interpolante"
                break

            if r != sat:
                resultado["motivo"] = "invariancia_inconclusiva"
                break

            # Passo 5: procurar um majorante.
            maj = procura_majorante(
                S, C, Xn, Ym, Um,
                max_iter=max_iter_majorante
            )

            resultado["iteracoes_majorante"] += maj["iteracoes"]
            resultado["interpolacoes"] += maj["interpolacoes"]

            if maj["estado"] == "sucesso":

                candidato = instanciar(
                    maj["majorante"], Xn, S["X"]
                )

                resultado["origem"] = "majorante"
                break

            if maj["estado"] == "unknown":

                if maj["motivo"] == "limite":
                    resultado["limites_majorante"] += 1
                else:
                    resultado["motivo"] = maj["motivo"]
                    break

            # Passo 6: incrementar um dos índices.
            if n + m >= max_soma:
                break

            if n == m:

                Xnovo = clone(S, f"X{n + 1}")

                Rn = And(
                    Rn,
                    instanciar(
                        S["T"],
                        S["X"] + S["Xp"],
                        Xn + Xnovo
                    )
                )

                Xn = Xnovo
                n += 1

            else:

                Ynovo = clone(S, f"Y{m + 1}")

                Um = And(
                    Um,
                    instanciar(
                        B,
                        S["X"] + S["Xp"],
                        Ym + Ynovo
                    )
                )

                Ym = Ynovo
                m += 1

        resultado["tempo"] = perf_counter() - inicio

        # Validação independente do candidato encontrado.
        if candidato is not None:

            candidato = z3.simplify(candidato)
            resultado["candidato"] = candidato

            validacao = e_invariante(S, candidato)
            resultado["validacao"] = validacao

            if validacao["valido"]:

                resultado.update(
                    resultado="safe",
                    invariante=candidato,
                    motivo=None
                )

            else:
                resultado["motivo"] = "candidato_nao_validado"

        return resultado

    return (itp_mc,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.3.4. Resultados

    Apresentamos os resultados do ITP para N = 2 e N = 3,
    incluindo os certificados originais e a validação independente.

    A precisão dos invariantes e a remoção de redundâncias
    são estudadas conjuntamente na secção 6.3.
    """)
    return


@app.cell
def _(apresentar_resultados_locais):
    # Código desenvolvido com apoio de LLM.

    apresentar_resultados_locais("ITP", False)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 4. Variante com regeneração e BMC — R4

    ## 4.1. Verificação da variante com regeneração

    A variante com regeneração permite que um processo
    à espera e sem testemunho obtenha um novo testemunho.

    Utilizamos `anel(N, regenera=True)`, mantendo os
    predicados inicial e de erro do protocolo original.

    Aplicamos o PDR e o ITP com os parâmetros utilizados
    anteriormente, verificando se ambos detetam a
    insegurança desta variante.

    Os caminhos concretizados pelo PDR são validados
    sobre o SFOTS original, distinguindo as transições
    administrativas do CFA das transições reais do
    protocolo.

    Os resultados são comparados com a referência
    independente da BFS.
    """)
    return


@app.cell
def _(And, fixar_estado, sat, verificar):
    # Código desenvolvido com apoio de LLM.

    def validar_contraexemplo_pdr(S, caminho, concreto):
        """Valida o contraexemplo do PDR sobre o SFOTS original."""

        assert caminho is not None, "Caminho inexistente."
        assert concreto is not None, "Falha na concretização."

        # Confirmar a estrutura do caminho no CFA.
        assert len(caminho) >= 3
        assert caminho[0] == "system"
        assert caminho[-1] == "error"
        assert all(local == "do" for local in caminho[1:-1])

        assert [s["local"] for s in concreto] == list(caminho)

        nomes = [f"z_{v}" for v in S["X"]]

        # Converter os estados dos locais do e error para booleanos.
        estados = []

        for s in concreto[1:]:
            valores = [s[nome] for nome in nomes]

            assert all(v in (0, 1) for v in valores), (
                "Estado fora do domínio binário."
            )

            estados.append(tuple(v == 1 for v in valores))

        # O ramo do -> error deve preservar o estado.
        assert estados[-1] == estados[-2], (
            "O ramo de erro alterou o estado."
        )

        # Excluir o estado administrativo do local error.
        estados = estados[:-1]

        # Validar o estado inicial.
        verificar(
            And(S["I"], fixar_estado(S["X"], estados[0])),
            sat,
            "Contraexemplo PDR: estado inicial"
        )

        # Validar todas as transições reais do protocolo.
        for i, (antes, depois) in enumerate(
            zip(estados, estados[1:])
        ):
            verificar(
                And(
                    fixar_estado(S["X"], antes),
                    S["T"],
                    fixar_estado(S["Xp"], depois)
                ),
                sat,
                f"Contraexemplo PDR: transição {i + 1}"
            )

        # Validar o último estado do protocolo.
        verificar(
            And(S["E"], fixar_estado(S["X"], estados[-1])),
            sat,
            "Contraexemplo PDR: estado de erro"
        )

        return len(estados) - 1

    return (validar_contraexemplo_pdr,)


@app.cell
def _(apresentar_resultados_locais, mo):
    # Código desenvolvido com apoio de LLM.

    mo.vstack([
        mo.md("### Resultados do PDR"),
        apresentar_resultados_locais("PDR", True),

        mo.md("### Resultados dos interpolantes e invariantes"),
        apresentar_resultados_locais("ITP", True)
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4.2. Bounded Model Checking (BMC)

    Procuramos o traço de erro mais curto com comprimento até K.
    Para cada $k=0,\ldots,K$, verificamos:

    $$
    \Phi_k=I(X_0)\land
    \bigwedge_{i=0}^{k-1}T(X_i,X_{i+1})\land E(X_k)
    $$

    O solver incremental mantém permanentemente o prefixo:

    $$
    F_k=I(X_0)\land\bigwedge_{i=0}^{k-1}T(X_i,X_{i+1})
    $$

    Introduzimos temporariamente $E(X_k)$ com `push()` e removemo-lo
    com `pop()` após a consulta. O prefixo seguinte é obtido por:

    $$F_{k+1}=F_k\land T(X_k,X_{k+1})$$

    Cada consulta é, portanto, equivalente a $\Phi_k$.
    Como os comprimentos são analisados por ordem crescente,
    o primeiro resultado satisfazível determina um traço mínimo.

    Extraímos os estados antes de `pop()` e identificamos as ações
    através das fórmulas individuais das regras do SFOTS.

    Devolvemos `None` apenas quando todas as consultas são UNSAT.
    Uma resposta `unknown` produz uma exceção, pois impediria
    garantir a ausência ou a minimalidade do traço.

    A ausência de erros até K não demonstra a segurança global do sistema.
    """)
    return


@app.cell
def _(extrair_traco, fixar_estado, predicados_traco, sat, unsat, z3):
    # Código desenvolvido com apoio de LLM.
    # Base: Capítulo 3, 2.ª parte — Bounded Model Checking.


    def identificar_acao(S, antes, depois):
        """Identifica uma ação compatível com a transição."""

        A = fixar_estado(S["X"], antes)
        D = fixar_estado(S["Xp"], depois)

        for acao in sorted(S["regras"]):
            solver = z3.Solver()
            solver.add(A, S["regras"][acao], D)

            r = solver.check()

            if r == sat:
                return acao

            if r != unsat:
                raise RuntimeError(
                    f"Identificação da ação inconclusiva: {acao}"
                )

        raise ValueError("Nenhuma regra permite a transição indicada.")


    def bmc(S, K):
        """Devolve o traço de erro mais curto até K transições."""

        if type(K) is not int or K < 0:
            raise ValueError("K deve ser um inteiro não negativo.")

        X, I, T, E = predicados_traco(S, K)

        solver = z3.Solver()
        solver.add(I)

        for k in range(K + 1):
            # Acrescentar a próxima transição ao prefixo permanente.
            if k > 0:
                solver.add(T[k - 1])

            # Testar temporariamente o erro no comprimento k.
            solver.push()

            try:
                solver.add(E[k])
                r = solver.check()

                if r == sat:
                    estados = extrair_traco(
                        solver.model(), X[:k + 1]
                    )
            finally:
                solver.pop()

            if r == sat:
                acoes = [
                    identificar_acao(S, antes, depois)
                    for antes, depois in zip(estados, estados[1:])
                ]

                return {
                    "estados": estados,
                    "acoes": acoes
                }

            if r != unsat:
                raise RuntimeError(f"BMC inconclusivo para k={k}.")

        return None

    return (bmc,)


@app.cell
def _(And, fixar_estado, sat, verificar):
    # Código desenvolvido com apoio de LLM.


    def validar_traco(S, traco):
        """Valida independentemente um traço de erro."""

        estados = traco["estados"]
        acoes = traco["acoes"]

        assert len(estados) == len(acoes) + 1

        for estado in estados:
            assert len(estado) == len(S["X"])
            assert all(type(v) is bool for v in estado)

        # Estado inicial.
        verificar(
            And(S["I"], fixar_estado(S["X"], estados[0])),
            sat, "BMC: estado inicial"
        )

        # Transições e ações.
        for i, acao in enumerate(acoes):
            A = fixar_estado(S["X"], estados[i])
            D = fixar_estado(S["Xp"], estados[i + 1])

            verificar(
                And(A, S["T"], D),
                sat, f"BMC: transição {i + 1}"
            )

            assert acao in S["regras"], f"Ação inexistente: {acao}"

            verificar(
                And(A, S["regras"][acao], D),
                sat, f"BMC: ação {i + 1}"
            )

        # Estado de erro.
        verificar(
            And(S["E"], fixar_estado(S["X"], estados[-1])),
            sat, "BMC: estado final de erro"
        )

        return True


    def apresentar_traco(S, traco):
        """Constrói uma tabela Markdown do traço de erro."""

        N = S["N"]
        linhas = []

        for k, estado in enumerate(traco["estados"]):
            w = estado[:N]
            c = estado[N:2*N]
            t = estado[2*N:]

            if k == 0:
                acao = "Inicial"
            else:
                regra, processo = traco["acoes"][k - 1]
                acao = f"{regra}({processo})"

            processos = []

            for i in range(N):
                if w[i] and c[i]:
                    situacao = "Espera e crítica"
                elif c[i]:
                    situacao = "Crítica"
                elif w[i]:
                    situacao = "Espera"
                else:
                    situacao = "Inativo"

                processos.append(f"{situacao}; t={int(t[i])}")

            linhas.append([k, acao, *processos])

        return tabela_markdown(
            ["Passo", "Ação", *[f"P{i}" for i in range(N)]],
            linhas
        )

    return apresentar_traco, validar_traco


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4.3. Validação e apresentação dos traços

    Os traços obtidos pelo BMC são validados através de novas
    consultas SMT, confirmando o estado inicial, as transições,
    as ações identificadas e o estado final de erro.

    O comprimento mínimo é também comparado com a referência
    independente fornecida pela BFS.
    """)
    return


@app.cell
def _(
    Bool,
    Not,
    anel,
    apresentar_traco,
    bmc,
    mo,
    referencias_bfs,
    validar_traco,
):
    # Código desenvolvido com apoio de LLM.

    _linhas = []
    _tracos = []

    # Testes do protocolo.
    for _N in (2, 3):
        for _regenera in (False, True):
            _S = anel(_N, regenera=_regenera)
            _ref = referencias_bfs[_N, _regenera]

            _minimo = (
                None if _ref["seguro"]
                else len(_ref["traco"]["acoes"])
            )

            assert _minimo == (5 if _regenera else None)

            _limites = (4, 5, 10) if _regenera else (10,)
            _variante = "Regeneração" if _regenera else "Original"

            for _K in _limites:
                _traco = bmc(_S, _K)

                # Comparação com a referência independente.
                _esperado = _minimo is not None and _minimo <= _K

                assert (_traco is not None) == _esperado, (
                    f"Divergência: N={_N}, "
                    f"regenera={_regenera}, K={_K}"
                )

                if _traco is not None:
                    assert validar_traco(_S, _traco)

                    _comprimento = len(_traco["acoes"])
                    assert _comprimento == _minimo
                    assert _comprimento <= _K

                    _resultado = "Traço de erro"
                    _validacao = "OK"

                    # Apresentar apenas um traço por N.
                    if _K == 10:
                        _tracos.append(
                            f"### Traço de erro para N = {_N}\n\n"
                            + apresentar_traco(_S, _traco)
                        )

                else:
                    _comprimento = "—"
                    _resultado = "None"
                    _validacao = "—"

                _linhas.append([
                    _N, _variante, _K, _resultado,
                    _comprimento, _validacao, "OK"
                ])

    # Caso limite: K = 0.
    _b, _bp = Bool("bmc_teste_b"), Bool("bmc_teste_bp")

    _S_zero = {
        "X": [_b],
        "Xp": [_bp],
        "I": _b,
        "T": _bp == _b,
        "E": _b,
        "regras": {("identidade", 0): _bp == _b}
    }

    _traco_zero = bmc(_S_zero, 0)

    assert _traco_zero is not None
    assert len(_traco_zero["estados"]) == 1
    assert len(_traco_zero["acoes"]) == 0
    assert validar_traco(_S_zero, _traco_zero)

    # Estado inicial que não satisfaz E.
    assert bmc({**_S_zero, "E": Not(_b)}, 0) is None

    mo.md("\n\n".join([
        "### Resultados dos testes do BMC",

        tabela_markdown(
            ["N", "Variante", "K", "Resultado",
             "Comprimento", "Validação", "BFS"],
            _linhas
        ),

        "**Testes do caso limite K=0: OK**",

        *_tracos,

        "**Todas as validações passaram corretamente.**"
    ]))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4.4. Discussão dos resultados

    A regeneração pode criar testemunhos adicionais, permitindo
    que vários processos entrem simultaneamente na secção crítica.

    Na execução experimental de referência, o PDR e o ITP detetaram
    a insegurança para N = 2 e N = 3. Os resultados da execução atual
    encontram-se nas tabelas anteriores.

    Os testes do BMC confirmam a existência de traços de erro mínimos
    com cinco transições, de acordo com a BFS, e ilustram a diferença
    entre ausência de erros até um limite e segurança global.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 5. Comparação experimental dos algoritmos

    ## 5.1. Verificação direta através do Spacer

    Aplicamos diretamente o Spacer ao SFOTS proposicional,
    seguindo a construção apresentada na terceira parte
    do Capítulo 4.

    Introduzimos um predicado desconhecido Inv sobre as
    variáveis booleanas de estado e construímos três CHCs:

    $$\forall X\cdot I(X)\Rightarrow Inv(X)$$

    $$\forall X,X'\cdot Inv(X)\land T(X,X')
    \Rightarrow Inv(X')$$

    $$\forall X\cdot Inv(X)\land E(X)\Rightarrow\bot$$

    A satisfazibilidade destas cláusulas corresponde à
    existência de um invariante indutivo de segurança.

    Utilizamos o solver HORN do Z3, com um timeout configurável.

    Quando existe um modelo das CHCs, extraímos simbolicamente
    o invariante, eliminamos eventuais quantificadores e
    verificamos independentemente as três condições através
    da função e_invariante.

    Preservamos o invariante extraído e a sua versão normalizada,
    sem aplicar a remoção posterior de redundâncias.

    Recolhemos também as estatísticas disponibilizadas pelo
    solver para identificar os indicadores que poderão ser
    utilizados na comparação experimental.
    """)
    return


@app.cell
def _(
    And,
    e_invariante,
    free_vars,
    normalizar_interpolante,
    perf_counter,
    unsat,
    z3,
):
    # Código adaptado com apoio de LLM
    # Base: Capítulo 4, 3.ª parte, página 3.


    def verificar_spacer(S, timeout_ms=120_000):
        """Verifica a segurança do SFOTS diretamente através de CHCs."""

        if type(timeout_ms) is not int or timeout_ms <= 0:
            raise ValueError("timeout_ms deve ser um inteiro positivo.")

        X = S["X"]
        Xp = S["Xp"]

        # Predicado desconhecido sobre as variáveis de estado.
        Inv = z3.FreshFunction(
            *[v.sort() for v in X],
            z3.BoolSort()
        )

        pre = Inv(*X)
        pos = Inv(*Xp)

        # Inicialização.
        chc0 = z3.ForAll(
            X,
            z3.Implies(S["I"], pre)
        )

        # Preservação.
        chc1 = z3.ForAll(
            X + Xp,
            z3.Implies(And(pre, S["T"]), pos)
        )

        # Exclusão do erro.
        chc2 = z3.ForAll(
            X,
            z3.Implies(
                And(pre, S["E"]),
                z3.BoolVal(False)
            )
        )

        solver = z3.SolverFor("HORN")
        solver.set(engine="spacer", timeout=timeout_ms)
        solver.add(chc0, chc1, chc2)

        inicio = perf_counter()
        r = solver.check()
        tempo = perf_counter() - inicio

        # Preservar todas as estatísticas disponibilizadas.
        stats = solver.statistics()

        estatisticas = {
            chave: stats.get_key_value(chave)
            for chave in stats.keys()
        }

        resultado = {
            "resultado": str(r),
            "estado": "unknown",
            "tempo": tempo,
            "motivo": None,
            "invariante_bruto": None,
            "candidato": None,
            "invariante": None,
            "validacao": None,
            "estatisticas": estatisticas
        }

        if r == unsat:
            resultado["estado"] = "unsafe"
            return resultado

        if r == z3.unknown:
            resultado["motivo"] = solver.reason_unknown()
            return resultado

        # Extrair simbolicamente o invariante.
        try:
            bruto = solver.model().eval(
                pre, model_completion=False
            )

            resultado["invariante_bruto"] = bruto

            inv = normalizar_interpolante(bruto)

        except z3.Z3Exception as erro:
            resultado["motivo"] = f"Falha na extração: {erro}"
            return resultado

        if inv is None:
            resultado["motivo"] = "normalizacao_inconclusiva"
            return resultado

        resultado["candidato"] = inv

        # Confirmar que apenas depende das variáveis de estado.
        try:
            variaveis_validas = free_vars(inv).issubset(set(X))
        except ValueError:
            variaveis_validas = False

        if not z3.is_bool(inv) or not variaveis_validas:
            resultado["motivo"] = "invariante_com_simbolos_invalidos"
            return resultado

        # Validação independente.
        validacao = e_invariante(S, inv)
        resultado["validacao"] = validacao

        if validacao["valido"]:
            resultado["estado"] = "safe"
            resultado["invariante"] = inv
        else:
            resultado["motivo"] = "candidato_nao_validado"

        return resultado

    return (verificar_spacer,)


@app.cell
def _(apresentar_resultados_locais, mo):
    # Código desenvolvido com apoio de LLM.

    mo.vstack([
        mo.md("### Protocolo original"),
        apresentar_resultados_locais("Spacer", False),

        mo.md("### Variante com regeneração"),
        apresentar_resultados_locais("Spacer", True)
    ])
    return


@app.cell
def _(mo, registos_por_configuracao, z3):
    # Código desenvolvido com apoio de LLM.

    _casos = [(2, False), (2, True), (3, False), (3, True)]

    _stats = {}
    for _caso in _casos:
        _r = registos_por_configuracao.get((*_caso, "Spacer"))
        if _r is not None:
            _stats[_caso] = _r["detalhes"]["estatisticas"]

    _chaves = sorted({
        chave for stats in _stats.values() for chave in stats
    })

    _linhas = [
        [chave, *[
            _stats[caso].get(chave, "N/D")
            if caso in _stats else "Não executado"
            for caso in _casos
        ]]
        for chave in _chaves
    ]

    mo.accordion({
        "Estatísticas complementares do Spacer": mo.md(
            f"Versão do Z3: `{z3.get_version_string()}`\n\n"
            + tabela_markdown(
                ["Estatística", "N=2 Original", "N=2 Reg.",
                 "N=3 Original", "N=3 Reg."],
                _linhas
            )
        )
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5.2. Metodologia experimental

    Comparamos o PDR, o ITP e o Spacer para N crescente, nas duas variantes
    do protocolo, através de uma execução sequencial por configuração.

    Os resultados são armazenados em `comparacao_experimental` e reutilizados
    nas restantes alíneas e extensões. As referências BFS para N = 2 e N = 3
    são igualmente calculadas uma única vez.

    ### Medição e indicadores

    O tempo total inclui a preparação específica, a resolução e a obtenção
    e validação interna dos certificados. Exclui a construção comum do
    SFOTS, a BFS, as validações experimentais adicionais e a apresentação.

    Preservamos também o tempo interno de cada algoritmo.

    Os indicadores principais são:

    - PDR: nível dos frames.
    - ITP: número de pares (n,m) analisados.
    - Spacer: SPACER max query lvl.

    Estes indicadores não representam unidades de trabalho equivalentes.

    A dimensão do invariante corresponde ao número de nós da árvore
    sintática, contando todas as ocorrências das subexpressões.
    Utilizamos os certificados originais, sem redução de redundâncias.

    ### Validação e critérios de paragem

    Validamos independentemente os invariantes e os caminhos de erro
    do PDR. Para N = 2 e N = 3, comparamos os resultados com a BFS.

    Reutilizamos as validações armazenadas, sem repetir consultas
    sobre o mesmo certificado.

    Um resultado inconclusivo ou um tempo superior ao limiar permite
    concluir as experiências do N atual, mas impede avançar para N seguinte.

    Uma divergência ou falha de validação provoca interrupção imediata.

    Distinguimos o último N com concordância completa nas duas variantes
    do último N que satisfaz também o critério temporal.

    O timeout do Spacer limita a consulta de Horn. No PDR e no ITP,
    o limiar temporal é avaliado após a execução, não constituindo
    um mecanismo de interrupção.
    """)
    return


@app.cell
def _(mo, z3):
    # Código desenvolvido com apoio de LLM.

    import platform
    import os

    config_experimental = {
        "N_min": 2,
        "N_max": 6,
        "limiar_tempo": 120,
        "pdr": {"max_N": 10, "max_passos": 300},
        "itp": {"max_soma": 20, "max_iter_majorante": 20},
        "spacer": {"timeout_ms": 120_000}
    }

    _ambiente = {
        "Python": platform.python_version(),
        "Z3": z3.get_version_string(),
        "Marimo": mo.__version__,
        "Sistema operativo": platform.platform(),
        "Arquitetura": platform.machine(),
        "Processador": (
            platform.processor()
            or os.environ.get("PROCESSOR_IDENTIFIER")
            or "Não identificado automaticamente"
        ),
        "Processadores lógicos": os.cpu_count()
    }

    mo.md("\n\n".join([
        "### Ambiente experimental",
        "\n".join(f"- **{k}:** {v}" for k, v in _ambiente.items()),
        "### Configuração experimental",
        "\n".join([
            f"- N: {config_experimental['N_min']} a "
            f"{config_experimental['N_max']}",
            "- PDR: generalização e MBP ativos.",
            f"- PDR: {config_experimental['pdr']}",
            f"- ITP: {config_experimental['itp']}",
            f"- Spacer: {config_experimental['spacer']}",
            f"- Limiar temporal: {config_experimental['limiar_tempo']} s.",
            "- Uma execução sequencial por configuração."
        ])
    ]))
    return (config_experimental,)


@app.cell
def _():
    # Código desenvolvido com apoio de LLM.

    def dimensao_invariante(inv):
        """Conta os nós da árvore sintática, incluindo repetições."""
        if inv is None:
            return None

        return 1 + sum(
            dimensao_invariante(filho) for filho in inv.children()
        )


    def indicadores_experimentais(algoritmo, r):
        """Recolhe os indicadores específicos de cada algoritmo."""
        if algoritmo == "PDR":
            nome, principal = "Frames", r["frames"]
            complementares = {"obrigacoes": r["obrigacoes"]}

        elif algoritmo == "ITP":
            nome, principal = "Pares", r["pares"]
            complementares = {
                "par_final": (r["n"], r["m"]),
                "iteracoes_majorante": r["iteracoes_majorante"],
                "interpolacoes": r["interpolacoes"],
                "limites_majorante": r["limites_majorante"]
            }

        elif algoritmo == "Spacer":
            stats = r["estatisticas"]
            nome = "Max query lvl"
            principal = stats.get("SPACER max query lvl")
            complementares = {
                "num_queries": stats.get("SPACER num queries")
            }

        else:
            raise ValueError(f"Algoritmo desconhecido: {algoritmo}")

        return {
            "nome_principal": nome,
            "principal": principal,
            "complementares": complementares
        }

    return dimensao_invariante, indicadores_experimentais


@app.cell
def _(
    dimensao_invariante,
    free_vars,
    indicadores_experimentais,
    itp_mc,
    perf_counter,
    unsat,
    validar_contraexemplo_pdr,
    verificar_pdr,
    verificar_spacer,
    z3,
):
    # Código desenvolvido com apoio de LLM.

    def validar_resultado_experimental(S, algoritmo, r):
        """Normaliza o resultado e reutiliza as validações existentes."""
        estado = {
            "sat": "safe",
            "unsat": "unsafe"
        }.get(r["resultado"], r["resultado"])

        resultado = {
            "resultado": estado,
            "motivo": r.get("motivo"),
            "falha_validacao": False,
            "validacao": None,
            "invariante": None
        }

        try:
            if estado == "safe":
                inv = r.get("invariante")
                chave = "validacao_sfots" if algoritmo == "PDR" else "validacao"
                validacao = r.get(chave)
                resultado["validacao"] = validacao

                assert inv is not None, "Invariante inexistente."
                assert z3.is_bool(inv), "Certificado não booleano."
                assert free_vars(inv).issubset(set(S["X"])), (
                    "Invariante com símbolos adicionais."
                )

                assert validacao is not None, "Validação inexistente."
                assert validacao["valido"], "Invariante não validado."

                assert all(
                    validacao["condicoes"][nome] == unsat
                    for nome in ("inicializacao", "preservacao", "exclusao_erro")
                )

                if algoritmo == "PDR":
                    assert r["validacao_cfa"], "Modelo CFA não validado."
                    assert r["estado"] == "seguro"
                elif algoritmo == "Spacer":
                    assert r["estado"] == "safe"

                resultado["invariante"] = inv

            elif estado == "unsafe":
                if algoritmo == "PDR":
                    comprimento = validar_contraexemplo_pdr(
                        S, r["caminho"], r["caminho_concreto"]
                    )
                    resultado["validacao"] = {
                        "valido": True,
                        "comprimento_protocolo": comprimento
                    }
                elif algoritmo == "Spacer":
                    assert r["estado"] == "unsafe"

            elif estado == "unknown":
                resultado["validacao"] = r.get("validacao")
                assert r.get("motivo") != "candidato_nao_validado", (
                    "O candidato indutivo não foi validado."
                )
                resultado["motivo"] = (
                    resultado["motivo"] or "Limite ou procura inconclusiva"
                )

        except (AssertionError, ValueError, KeyError, TypeError,
                z3.Z3Exception) as erro:
            resultado.update(
                resultado="unknown",
                falha_validacao=True,
                invariante=None,
                motivo=resultado["motivo"] or str(erro) or "Falha de validação"
            )

        return resultado


    def executar_algoritmo_experimental(S, algoritmo, config):
        """Executa e regista uma configuração experimental."""
        funcao = {
            "PDR": verificar_pdr,
            "ITP": itp_mc,
            "Spacer": verificar_spacer
        }[algoritmo]

        parametros = config[algoritmo.lower()]

        inicio = perf_counter()
        r = funcao(S, **parametros)
        tempo_total = perf_counter() - inicio

        # Validações experimentais exteriores à medição.
        validacao = validar_resultado_experimental(S, algoritmo, r)

        return {
            "N": S["N"],
            "regenera": S["regenera"],
            "algoritmo": algoritmo,
            "tempo_total": tempo_total,
            "dimensao": dimensao_invariante(validacao["invariante"]),
            "indicadores": indicadores_experimentais(algoritmo, r),
            "detalhes": r,
            **validacao
        }

    return executar_algoritmo_experimental, validar_resultado_experimental


@app.cell
def _(anel, executar_algoritmo_experimental, referencias_bfs):
    # Código desenvolvido com apoio de LLM.

    def avaliar_concordancia(registos, referencia=None):
        """Classifica os resultados de uma mesma configuração."""
        if not registos:
            return "nao_executado"

        if any(r["falha_validacao"] for r in registos):
            return "falha_validacao"

        conclusivos = {
            r["resultado"] for r in registos
            if r["resultado"] in ("safe", "unsafe")
        }

        if (
            len(conclusivos) > 1
            or (referencia is not None and conclusivos - {referencia})
            or any(r.get("divergencia_bfs") for r in registos)
        ):
            return "divergencia"

        if len(registos) != 3 or any(
            r["resultado"] == "unknown" for r in registos
        ):
            return "inconclusivo"

        return "concordancia"


    def motivos_limite(registo, limiar):
        motivos = []
        if registo["resultado"] == "unknown":
            motivos.append("resultado inconclusivo")
        if registo["tempo_total"] > limiar:
            motivos.append("limiar temporal ultrapassado")
        return motivos


    def verificar_referencia_experimental(r, ref):
        """Compara o resultado e os comprimentos com a BFS."""
        r["referencia_bfs"] = None
        r["divergencia_bfs"] = None

        if ref is None:
            return

        referencia = "safe" if ref["seguro"] else "unsafe"
        r["referencia_bfs"] = referencia

        if r["resultado"] == "unknown":
            return

        if r["resultado"] != referencia:
            r["divergencia_bfs"] = "Resultado incompatível com a BFS."
            return

        if referencia != "unsafe":
            return

        minimo = len(ref["traco"]["acoes"])

        if r["algoritmo"] == "PDR":
            comprimento = r["validacao"]["comprimento_protocolo"]
            if comprimento < minimo:
                r["divergencia_bfs"] = (
                    f"Caminho PDR de comprimento {comprimento}, "
                    f"inferior ao mínimo da BFS ({minimo})."
                )

        elif r["algoritmo"] == "ITP":
            detalhes = r["detalhes"]
            comprimento = detalhes["n"] + detalhes["m"]
            if comprimento != minimo:
                r["divergencia_bfs"] = (
                    f"Comprimento ITP: {comprimento}; mínimo BFS: {minimo}."
                )


    def executar_experiencias(config):
        """Executa uma vez cada configuração experimental."""
        algoritmos = ("PDR", "ITP", "Spacer")
        resultados, concordancias = [], {}
        ultimo_N_concordante = None
        ultimo_N_aceitavel = None
        motivos_paragem = []
        interrupcao_critica = False

        for N in range(config["N_min"], config["N_max"] + 1):
            for regenera in (False, True):
                S = anel(N, regenera=regenera)
                ref = referencias_bfs.get((N, regenera))
                grupo = []

                for algoritmo in algoritmos:
                    r = executar_algoritmo_experimental(S, algoritmo, config)
                    verificar_referencia_experimental(r, ref)

                    resultados.append(r)
                    grupo.append(r)

                    estado = avaliar_concordancia(grupo, r["referencia_bfs"])
                    descricao = f"N={N}, regenera={regenera}, {algoritmo}"

                    if estado in ("divergencia", "falha_validacao"):
                        motivo = r["divergencia_bfs"] or r["motivo"] or ""
                        motivos_paragem.append(f"{descricao}: {estado}. {motivo}")
                        interrupcao_critica = True
                        break

                    motivos_paragem.extend(
                        f"{descricao}: {motivo}"
                        for motivo in motivos_limite(r, config["limiar_tempo"])
                    )

                concordancias[N, regenera] = estado

                if interrupcao_critica:
                    break

            if all(
                concordancias.get((N, variante)) == "concordancia"
                for variante in (False, True)
            ):
                ultimo_N_concordante = N

            if motivos_paragem:
                break

            ultimo_N_aceitavel = N

        executadas = {
            (r["N"], r["regenera"], r["algoritmo"]) for r in resultados
        }

        assert len(executadas) == len(resultados)

        nao_executadas = [
            (N, regenera, algoritmo)
            for N in range(config["N_min"], config["N_max"] + 1)
            for regenera in (False, True)
            for algoritmo in algoritmos
            if (N, regenera, algoritmo) not in executadas
        ]

        return {
            "resultados": resultados,
            "concordancias": concordancias,
            "ultimo_N_concordante": ultimo_N_concordante,
            "ultimo_N_aceitavel": ultimo_N_aceitavel,
            "motivos_paragem": motivos_paragem or ["Limite máximo de N atingido."],
            "interrupcao_critica": interrupcao_critica,
            "nao_executadas": nao_executadas
        }

    return avaliar_concordancia, executar_experiencias, motivos_limite


@app.cell
def _(
    anel,
    avaliar_concordancia,
    mo,
    motivos_limite,
    validar_resultado_experimental,
):
    # Código desenvolvido com apoio de LLM.

    _safe = {
        "resultado": "safe",
        "falha_validacao": False,
        "tempo_total": 1.0
    }

    _unsafe = {**_safe, "resultado": "unsafe"}
    _unknown = {**_safe, "resultado": "unknown"}
    _falha = {**_unknown, "falha_validacao": True}

    # Concordância e classificação dos resultados.
    for _grupo, _ref, _esperado in [
        ([_safe] * 3, "safe", "concordancia"),
        ([_unsafe] * 3, "unsafe", "concordancia"),
        ([_safe, _safe, _unknown], None, "inconclusivo"),
        ([_safe, _unsafe], None, "divergencia"),
        ([_safe, _falha], None, "falha_validacao"),
        ([_safe], "unsafe", "divergencia"),
        ([_safe], "safe", "inconclusivo"),
        ([], None, "nao_executado")
    ]:
        assert avaliar_concordancia(_grupo, _ref) == _esperado

    assert avaliar_concordancia([
        {**_unsafe, "divergencia_bfs": "Comprimento incompatível."}
    ], "unsafe") == "divergencia"

    # Critérios normais de paragem.
    assert motivos_limite(_unknown, 120) == ["resultado inconclusivo"]

    for _tempo in (119, 120, 121):
        _r = {**_safe, "tempo_total": _tempo}
        _esperado = ["limiar temporal ultrapassado"] if _tempo > 120 else []
        assert motivos_limite(_r, 120) == _esperado

    # Distinção entre falha de certificado e resultado inconclusivo.
    _S = anel(2)

    for _algoritmo, _bruto, _falha_esperada in [
        ("ITP", {
            "resultado": "unknown",
            "motivo": "candidato_nao_validado"
        }, True),

        ("Spacer", {
            "resultado": "sat",
            "invariante": None,
            "motivo": "normalizacao_inconclusiva"
        }, True),

        ("Spacer", {
            "resultado": "unknown",
            "motivo": "timeout"
        }, False)
    ]:
        _r = validar_resultado_experimental(_S, _algoritmo, _bruto)

        assert _r["resultado"] == "unknown"
        assert _r["falha_validacao"] == _falha_esperada
        assert _r["motivo"] == _bruto["motivo"]
        assert _r["invariante"] is None

    mo.md("**Testes dos critérios experimentais: OK**")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5.3. Resultados experimentais

    A comparação principal inclui apenas as dimensões para as quais
    existe concordância completa entre os três algoritmos, nas duas variantes.

    As experiências restantes são apresentadas separadamente,
    permitindo documentar as limitações e os motivos de paragem.
    """)
    return


@app.cell
def _(config_experimental, executar_experiencias, mo, traducao_cfa_validada):
    # Código desenvolvido com apoio de LLM.

    assert traducao_cfa_validada

    comparacao_experimental = executar_experiencias(
        config_experimental
    )

    mo.md(
        f"**Execuções registadas:** "
        f"{len(comparacao_experimental['resultados'])}"
    )
    return (comparacao_experimental,)


@app.cell
def _(comparacao_experimental):
    # Código desenvolvido com apoio de LLM.

    registos_por_configuracao = {
        (r["N"], r["regenera"], r["algoritmo"]): r
        for r in comparacao_experimental["resultados"]
    }
    return (registos_por_configuracao,)


@app.cell
def _(
    avaliar_concordancia,
    comparacao_experimental,
    config_experimental,
    mo,
    motivos_limite,
    referencias_bfs,
    registos_por_configuracao,
    unsat,
):
    # Código desenvolvido com apoio de LLM.

    _exp = comparacao_experimental
    _registos = _exp["resultados"]
    _limiar = config_experimental["limiar_tempo"]

    _esperadas = [
        (N, variante, algoritmo)
        for N in range(config_experimental["N_min"], config_experimental["N_max"] + 1)
        for variante in (False, True)
        for algoritmo in ("PDR", "ITP", "Spacer")
    ]

    _executadas = [
        (r["N"], r["regenera"], r["algoritmo"]) for r in _registos
    ]

    # Ordem, ausência de duplicações e configurações por executar.
    assert _executadas == _esperadas[:len(_executadas)]
    assert len(registos_por_configuracao) == len(_registos)
    assert _exp["nao_executadas"] == _esperadas[len(_executadas):]

    _grupos = {}
    _critico = False

    for _i, _r in enumerate(_registos):
        _estado = _r["resultado"]

        if _estado == "safe":
            assert _r["invariante"] is not None
            assert _r["invariante"] is _r["detalhes"]["invariante"]
            assert _r["dimensao"] > 0
            assert _r["validacao"]["valido"]
            assert not _r["falha_validacao"]
            assert all(
                _r["validacao"]["condicoes"][nome] == unsat
                for nome in ("inicializacao", "preservacao", "exclusao_erro")
            )

            if _r["algoritmo"] == "PDR":
                assert _r["detalhes"]["validacao_cfa"]

        else:
            assert _r["invariante"] is None
            assert _r["dimensao"] is None

        if _estado == "unsafe" and _r["algoritmo"] == "PDR":
            assert _r["validacao"]["valido"]
            assert _r["validacao"]["comprimento_protocolo"] >= 0

        if _r["falha_validacao"]:
            assert _estado == "unknown"

        _chave = (_r["N"], _r["regenera"])
        _ref = referencias_bfs.get(_chave)
        _esperado = None if _ref is None else ("safe" if _ref["seguro"] else "unsafe")

        assert _r["referencia_bfs"] == _esperado

        if _esperado is not None and _estado in ("safe", "unsafe"):
            if _estado != _esperado:
                assert _r["divergencia_bfs"]

        # Confirmar a interrupção imediatamente após uma falha crítica.
        _grupo = _grupos.setdefault(_chave, [])
        _grupo.append(_r)

        if avaliar_concordancia(_grupo, _esperado) in (
            "divergencia", "falha_validacao"
        ):
            assert _i == len(_registos) - 1
            _critico = True

    assert _exp["interrupcao_critica"] == _critico

    assert _exp["concordancias"] == {
        chave: avaliar_concordancia(grupo, grupo[0]["referencia_bfs"])
        for chave, grupo in _grupos.items()
    }

    # Confirmar o último N concordante e o último N aceitável.
    _dimensoes = sorted({r["N"] for r in _registos})
    _concordantes, _aceitaveis = [], []

    for _N in _dimensoes:
        _casos = [r for r in _registos if r["N"] == _N]

        _concordante = all(
            _exp["concordancias"].get((_N, variante)) == "concordancia"
            for variante in (False, True)
        )

        if _concordante:
            _concordantes.append(_N)

            if not any(motivos_limite(r, _limiar) for r in _casos):
                _aceitaveis.append(_N)

        if _N != _dimensoes[-1]:
            assert _N in _aceitaveis

    assert _exp["ultimo_N_concordante"] == max(_concordantes, default=None)
    assert _exp["ultimo_N_aceitavel"] == max(_aceitaveis, default=None)

    if _dimensoes and not _critico:
        assert len(_casos) == 6

        if _dimensoes[-1] < config_experimental["N_max"]:
            assert any(motivos_limite(r, _limiar) for r in _casos)

    mo.md(
        "**Consistência dos registos experimentais: OK.** "
        "Certificados, referências BFS, concordâncias e critérios "
        "de paragem confirmados, sem duplicação de configurações."
    )
    return


@app.function
# Código desenvolvido com apoio de LLM.

def tabela_comparativa(registos, regenera):
    """Apresenta os resultados de uma variante do protocolo."""
    nomes = {
        "obrigacoes": "Obrigações",
        "par_final": "(n,m)",
        "iteracoes_majorante": "Majorante",
        "interpolacoes": "Interp.",
        "limites_majorante": "Limites locais",
        "num_queries": "Consultas"
    }

    linhas = []

    for r in registos:
        if r["regenera"] != regenera:
            continue

        ind = r["indicadores"]
        principal = ind["principal"]
        progresso = (
            f"{ind['nome_principal']}: "
            f"{principal if principal is not None else 'N/D'}"
        )

        complementares = "; ".join(
            f"{nomes[chave]}: {valor if valor is not None else 'N/D'}"
            for chave, valor in ind["complementares"].items()
        )

        if r["falha_validacao"]:
            validacao = "Falha"
        elif r["resultado"] == "safe":
            validacao = "Invariante: OK"
        elif r["resultado"] == "unsafe" and r["algoritmo"] == "PDR":
            validacao = "Traço: OK"
        else:
            validacao = "—"

        if r["divergencia_bfs"]:
            validacao += "; BFS: divergência"
        elif r["referencia_bfs"] is not None:
            acordo = (
                "OK" if r["resultado"] == r["referencia_bfs"]
                else "Não confirmado"
            )
            validacao += f"; BFS: {acordo}"

        linhas.append([
            r["N"], r["algoritmo"], r["resultado"],
            f"{r['tempo_total']:.4f}",
            progresso, complementares,
            r["dimensao"] if r["dimensao"] is not None else "—",
            validacao
        ])

    if not linhas:
        return "Não existem experiências nesta categoria."

    return tabela_markdown(
        ["N", "Algoritmo", "Resultado", "Tempo total (s)",
         "Progresso", "Indicadores complementares", "Dimensão", "Validação"],
        linhas
    )


@app.cell
def _(comparacao_experimental, mo, registos_por_configuracao):
    # Código desenvolvido com apoio de LLM.

    def apresentar_resultados_locais(algoritmo, regenera):
        """Apresenta os resultados centralizados para N=2 e N=3."""
        registos, detalhes, ausentes = [], {}, []

        for N in (2, 3):
            r = registos_por_configuracao.get((N, regenera, algoritmo))

            if r is None:
                ausentes.append(f"- N={N}: não executado.")
                continue

            registos.append(r)
            bruto = r["detalhes"]
            validacao = r["validacao"]

            texto = [
                f"- Resultado original: `{bruto['resultado']}`",
                f"- Tempo interno: {bruto['tempo']:.4f} s",
                f"- Referência BFS: `{r['referencia_bfs']}`"
            ]

            if r["motivo"]:
                texto.append(f"- Motivo: {r['motivo']}")
            if r["divergencia_bfs"]:
                texto.append(f"- Divergência: {r['divergencia_bfs']}")

            grupo = comparacao_experimental["concordancias"].get((N, regenera))
            if grupo in ("divergencia", "falha_validacao"):
                texto.append(f"- Diagnóstico do grupo: {grupo}")

            if algoritmo == "PDR" and bruto["validacao_cfa"] is not None:
                texto.append(f"- Validação do CFA: {bruto['validacao_cfa']}")

            if r["resultado"] == "safe":
                if algoritmo == "ITP":
                    texto.append(f"- Origem: {bruto['origem']}")

                texto.extend([
                    "\n**Invariante original validado**",
                    f"```\n{r['invariante']}\n```"
                ])

            elif r["resultado"] == "unsafe":
                if algoritmo == "PDR":
                    texto.extend([
                        "- Concretização e validação: OK",
                        f"- Comprimento real: {validacao['comprimento_protocolo']}",
                        "- Caminho no CFA: " + " → ".join(bruto["caminho"])
                    ])
                elif algoritmo == "ITP":
                    texto.append(f"- Comprimento do traço: {bruto['n'] + bruto['m']}")

            else:
                candidato = bruto.get("candidato")
                if candidato is None:
                    candidato = bruto.get("invariante")

                if candidato is not None:
                    texto.extend([
                        "\n**Candidato não validado**",
                        f"```\n{candidato}\n```"
                    ])

            if validacao is not None and "condicoes" in validacao:
                texto.append(
                    "\n" + tabela_markdown(
                        ["Condição", "Resultado"],
                        validacao["condicoes"].items()
                    )
                )

            detalhes[f"{algoritmo} — N = {N}"] = mo.md("\n".join(texto))

        saida = [mo.md(tabela_comparativa(registos, regenera))]

        if ausentes:
            saida.append(mo.md("\n".join(ausentes)))
        if detalhes:
            saida.append(mo.accordion(detalhes))

        return mo.vstack(saida)

    return (apresentar_resultados_locais,)


@app.cell
def _(comparacao_experimental, mo):
    # Código desenvolvido com apoio de LLM.

    _registos = comparacao_experimental["resultados"]
    _limite = comparacao_experimental["ultimo_N_concordante"]

    _principais = [
        r for r in _registos
        if _limite is not None and r["N"] <= _limite
    ]

    _adicionais = [
        r for r in _registos
        if _limite is None or r["N"] > _limite
    ]

    assert len(_principais) + len(_adicionais) == len(_registos)
    assert all(
        comparacao_experimental["concordancias"][r["N"], r["regenera"]]
        == "concordancia"
        for r in _principais
    )

    _saida = [
        "### Comparação principal",
        (
            f"Concordância completa até N = {_limite}, em ambas as variantes."
            if _limite is not None
            else "Não foi obtida concordância completa."
        )
    ]

    for _titulo, _grupo in (
        ("Comparação principal", _principais),
        ("Experiências adicionais — Limite experimental", _adicionais)
    ):
        if not _grupo:
            continue

        if _grupo is _adicionais:
            _saida.append(f"### {_titulo}")
            _saida.append(
                "Resultados posteriores ao último N com concordância completa."
            )

        for _regenera in (False, True):
            _variante = "Variante com regeneração" if _regenera else "Protocolo original"
            _saida.extend([
                f"#### {_variante}",
                tabela_comparativa(_grupo, _regenera)
            ])

    _saida.extend([
        f"**Execuções:** {len(_principais)} principais; "
        f"{len(_adicionais)} adicionais.",
        "N/D: indicador indisponível. —: informação não aplicável."
    ])

    mo.md("\n\n".join(_saida))
    return


@app.cell
def _(comparacao_experimental, mo):
    # Código desenvolvido com apoio de LLM.

    _exp = comparacao_experimental
    _registos = _exp["resultados"]

    _concordantes = _exp["ultimo_N_concordante"]
    _aceitaveis = _exp["ultimo_N_aceitavel"]

    _saida = [
        "### Limite experimental",
        "\n".join([
            f"- Último N concordante: {_concordantes if _concordantes is not None else 'Nenhum'}",
            f"- Último N aceitável: {_aceitaveis if _aceitaveis is not None else 'Nenhum'}",
            f"- Configurações executadas: {len(_registos)}",
            f"- Configurações não executadas: {len(_exp['nao_executadas'])}",
            f"- Interrupção crítica: {'Sim' if _exp['interrupcao_critica'] else 'Não'}"
        ]),
        "**Motivos de paragem**\n\n" + "\n".join(
            f"- {motivo}" for motivo in _exp["motivos_paragem"]
        )
    ]

    # Mostrar apenas os grupos sem concordância completa.
    _linhas = [
        [N, "Regeneração" if variante else "Original", estado]
        for (N, variante), estado in _exp["concordancias"].items()
        if estado != "concordancia"
    ]

    if _linhas:
        _saida.extend([
            "### Grupos sem concordância completa",
            tabela_markdown(["N", "Variante", "Diagnóstico"], _linhas)
        ])

    # Diagnóstico individual das execuções problemáticas.
    _linhas = []

    for _r in _registos:
        if _r["resultado"] != "unknown" and not _r["divergencia_bfs"]:
            continue

        _tipo = "Inconclusivo"

        if _r["falha_validacao"]:
            _tipo = "Falha de validação"
        elif _r["divergencia_bfs"]:
            _tipo = "Divergência"

        _linhas.append([
            _r["N"], "Regeneração" if _r["regenera"] else "Original",
            _r["algoritmo"], _r["detalhes"]["resultado"], _tipo,
            _r["divergencia_bfs"] or _r["motivo"] or "—"
        ])

    _saida.append("### Diagnóstico individual")

    if _linhas:
        _saida.append(tabela_markdown(
            ["N", "Variante", "Algoritmo", "Resultado original",
             "Classificação", "Motivo"],
            _linhas
        ))
    else:
        _saida.append("Não foram registados resultados inconclusivos ou falhas.")

    # Agrupar as configurações não executadas por N e variante.
    _ausentes = {}

    for _N, _regenera, _algoritmo in _exp["nao_executadas"]:
        _ausentes.setdefault((_N, _regenera), []).append(_algoritmo)

    if _ausentes:
        _saida.extend([
            "### Configurações não executadas",
            tabela_markdown(
                ["N", "Variante", "Algoritmos"],
                [
                    [N, "Regeneração" if variante else "Original", ", ".join(algoritmos)]
                    for (N, variante), algoritmos in _ausentes.items()
                ]
            )
        ])

    mo.md("\n\n".join(_saida))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.3.1. Análise quantitativa complementar

    Analisamos o crescimento dos tempos e da dimensão dos invariantes,
    bem como os rácios temporais entre algoritmos para a mesma configuração.

    Consideramos as execuções conclusivas, incluindo as experiências adicionais
    quando não existem divergências ou falhas de validação no respetivo grupo.
    Os tempos das tentativas inconclusivas não são utilizados nos rácios.
    """)
    return


@app.cell
def _(comparacao_experimental, mo, registos_por_configuracao):
    # Código desenvolvido com apoio de LLM.

    _exp = comparacao_experimental
    _algoritmos = ("PDR", "ITP", "Spacer")

    _conclusivos = [
        r for r in _exp["resultados"]
        if r["resultado"] in ("safe", "unsafe")
        and not r["falha_validacao"]
        and not r["divergencia_bfs"]
        and _exp["concordancias"].get((r["N"], r["regenera"]))
            not in ("divergencia", "falha_validacao")
    ]

    _tempos, _racios, _dimensoes = [], [], []

    for _regenera in (False, True):
        _variante = "Regeneração" if _regenera else "Original"

        for _algoritmo in _algoritmos:
            _serie = sorted([
                r for r in _conclusivos
                if r["regenera"] == _regenera and r["algoritmo"] == _algoritmo
            ], key=lambda r: r["N"])

            if not _serie:
                continue

            _primeiro, _ultimo = _serie[0], _serie[-1]
            _t0, _t1 = _primeiro["tempo_total"], _ultimo["tempo_total"]

            _fator = (
                f"{_t1 / _t0:.2f}×"
                if len(_serie) > 1 and _t0 > 0 else "—"
            )

            _tempos.append([
                _variante, _algoritmo,
                f"N={_primeiro['N']}: {_t0:.4f} s",
                f"N={_ultimo['N']}: {_t1:.4f} s",
                _fator
            ])

            # Comparação com o Spacer para a mesma configuração.
            if _algoritmo != "Spacer":
                _valores = []

                for _r in _serie:
                    _spacer = registos_por_configuracao.get(
                        (_r["N"], _regenera, "Spacer")
                    )

                    if (
                        _spacer is not None
                        and _spacer["resultado"] == _r["resultado"]
                        and not _spacer["falha_validacao"]
                        and not _spacer["divergencia_bfs"]
                        and _spacer["tempo_total"] > 0
                    ):
                        _valores.append(
                            _r["tempo_total"] / _spacer["tempo_total"]
                        )

                if _valores:
                    _racios.append([
                        _variante, f"{_algoritmo}/Spacer", len(_valores),
                        f"{min(_valores):.2f}×", f"{max(_valores):.2f}×"
                    ])

            # Evolução da dimensão dos certificados válidos.
            _seguros = [r for r in _serie if r["resultado"] == "safe"]

            if _seguros:
                _a, _b = _seguros[0], _seguros[-1]
                _dimensoes.append([
                    _variante, _algoritmo,
                    f"N={_a['N']}: {_a['dimensao']}",
                    f"N={_b['N']}: {_b['dimensao']}",
                    f"{_b['dimensao'] / _a['dimensao']:.2f}×"
                    if len(_seguros) > 1 else "—"
                ])

    _saida = [
        "#### Evolução dos tempos totais",
        tabela_markdown(
            ["Variante", "Algoritmo", "Primeiro N", "Último N", "Crescimento"],
            _tempos
        ),
        "#### Rácios temporais relativamente ao Spacer",
        tabela_markdown(
            ["Variante", "Rácio", "Configurações", "Mínimo", "Máximo"],
            _racios
        ),
        "#### Evolução da dimensão dos invariantes",
        tabela_markdown(
            ["Variante", "Algoritmo", "Primeiro N", "Último N", "Crescimento"],
            _dimensoes
        )
    ]

    _N = _exp["ultimo_N_concordante"]

    if _N is not None:
        _d = {
            a: registos_por_configuracao[_N, False, a]["dimensao"]
            for a in _algoritmos
        }

        if all(v is not None and v > 0 for v in _d.values()):
            _saida.append(
                f"Para N={_N}, o invariante do ITP tem "
                f"{_d['ITP'] / _d['PDR']:.2f}× a dimensão do PDR e "
                f"{_d['ITP'] / _d['Spacer']:.2f}× a dimensão do Spacer."
            )

    _saida.append(
        "Um rácio superior a 1 indica um valor superior no numerador. "
        "As limitações e os motivos de paragem encontram-se no diagnóstico "
        "experimental anterior."
    )

    mo.md("\n\n".join(_saida))
    return


@app.cell
def _(comparacao_experimental, mo):
    # Código desenvolvido com apoio de LLM.
    # Visualização dos resultados experimentais existentes.

    try:
        import matplotlib.pyplot as _plt

    except ImportError:

        _saida = mo.md(
            "Matplotlib não está instalado. "
            "Os resultados permanecem disponíveis nas tabelas."
        )

    else:

        _registos = comparacao_experimental["resultados"]
        _limite = comparacao_experimental["ultimo_N_concordante"]

        _figuras = []

        for _regenera in (False, True):

            _fig, _ax = _plt.subplots(figsize=(7, 3.8))

            for _algoritmo in ("PDR", "ITP", "Spacer"):

                _serie = sorted(
                    [
                        _r for _r in _registos
                        if _r["regenera"] == _regenera
                        and _r["algoritmo"] == _algoritmo
                    ],
                    key=lambda r: r["N"]
                )

                # Não ligar resultados inconclusivos à linha
                # das execuções conclusivas.
                _linha, = _ax.plot(
                    [_r["N"] for _r in _serie],
                    [
                        _r["tempo_total"]
                        if _r["resultado"] in ("safe", "unsafe")
                        else float("nan")
                        for _r in _serie
                    ],
                    marker="o",
                    label=_algoritmo
                )

                _inconclusivos = [
                    _r for _r in _serie
                    if _r["resultado"] == "unknown"
                ]

                if _inconclusivos:

                    _ax.scatter(
                        [_r["N"] for _r in _inconclusivos],
                        [_r["tempo_total"] for _r in _inconclusivos],
                        marker="x",
                        s=90,
                        color=_linha.get_color(),
                        label=f"{_algoritmo} (unknown)"
                    )

            _valores_N = sorted({
                _r["N"] for _r in _registos
                if _r["regenera"] == _regenera
            })

            # Distinguir visualmente as experiências adicionais.
            if (
                _limite is not None
                and any(_N > _limite for _N in _valores_N)
            ):

                _ax.axvspan(
                    _limite + 0.5,
                    max(_valores_N) + 0.25,
                    color="gray",
                    alpha=0.1,
                    label="Experiências adicionais"
                )

            _ax.set_title(
                "Variante com regeneração"
                if _regenera else "Protocolo original"
            )

            _ax.set_xlabel("Número de processos (N)")
            _ax.set_ylabel("Tempo total (s) — escala logarítmica")

            _ax.set_yscale("log")
            _ax.set_xticks(_valores_N)

            _ax.grid(True, which="both", alpha=0.25)
            _ax.legend(fontsize=8)

            _fig.tight_layout()

            _figuras.append(mo.as_html(_fig))

            _plt.close(_fig)

        _saida = mo.vstack([
            mo.md("#### Evolução dos tempos de execução"),
            *_figuras,
            mo.md(
                "As cruzes identificam execuções inconclusivas. "
                "O respetivo tempo representa o custo da tentativa, "
                "não o tempo necessário para obter uma conclusão.\n\n"
                "A região sombreada identifica as experiências "
                "realizadas para além do último N concordante."
            )
        ])

    _saida
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5.4. Discussão dos resultados

    ### Execução experimental de referência

    Durante o desenvolvimento foram realizadas 24 experiências para
    N = 2, 3, 4 e 5, das quais 23 produziram resultados conclusivos.

    Foi obtida concordância completa até N = 4, também o último N
    temporalmente aceitável. O único resultado inconclusivo ocorreu
    no PDR para N = 5, no protocolo original, devido ao limite de
    300 obrigações de prova.

    Os 11 invariantes obtidos foram validados independentemente.
    Os caminhos de erro concretizados pelo PDR também foram validados,
    sem divergências entre resultados conclusivos ou face à BFS.

    Estas observações referem-se à execução de referência.
    As tabelas, os gráficos e o diagnóstico anteriores apresentam
    os resultados efetivamente obtidos na execução atual.

    ### Desempenho e dimensão dos invariantes

    Na execução de referência, o Spacer apresentou a maior vantagem
    temporal. A comparação envolve, contudo, implementações distintas:
    o PDR didático sobre CFAs inteiros, o ITP com interpolação e procura
    do majorante, e o Spacer diretamente sobre CHCs proposicionais.

    O ITP apresentou maior crescimento da dimensão sintática dos
    invariantes. A atualização disjuntiva do majorante pode contribuir
    para esse crescimento, sem que as experiências permitam isolar
    a sua influência.

    No protocolo original, o ITP terminou no par (1,1), apesar do
    aumento das interpolações e das iterações do majorante.
    Na variante com regeneração, terminou no par (3,2),
    correspondente a um traço de erro de comprimento cinco.

    A análise semântica e estrutural dos certificados é realizada na
    secção 6.3, distinguindo dimensão sintática e precisão.

    ### Limitações

    Foi realizada apenas uma execução por configuração, não permitindo
    avaliar a variabilidade estatística dos tempos.

    Os indicadores de progresso e os limites dos algoritmos não
    representam orçamentos computacionais equivalentes. As operações
    internas de preparação e validação também diferem entre métodos.

    Consequentemente, os resultados caracterizam as implementações
    utilizadas neste trabalho e não estabelecem uma classificação
    universal dos algoritmos de verificação.

    O ITP utiliza internamente o Spacer para calcular os
    interpolantes. A comparação não representa, portanto,
    três motores de resolução totalmente independentes.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 6. Extensões opcionais

    ## 6.1. Propriedades candidatas

    Consideramos quatro propriedades naturais do protocolo original:

    - A: existe, no máximo, um testemunho.
    - B: um processo na secção crítica possui o testemunho.
    - C: existe pelo menos um testemunho.
    - D: nenhum processo está simultaneamente à espera e na
      secção crítica.

    Formalmente:

    $$A=\bigwedge_{i<j}\neg(t_i\land t_j)$$

    $$B=\bigwedge_i(c_i\Rightarrow t_i)$$

    $$C=\bigvee_i t_i$$

    $$D=\bigwedge_i\neg(w_i\land c_i)$$

    Todas estas propriedades são satisfeitas pelo estado inicial.

    As propriedades B, C e D são preservadas isoladamente pelas
    quatro regras originais.

    A propriedade A é preservada pelas regras pedir, entrar e
    passar, mas a sua preservação pela regra sair depende de B
    para N >= 3.

    A guarda de sair exige que o processo esteja na secção crítica,
    mas não exige explicitamente que possua o testemunho.

    Assim, considerando A isoladamente, um processo sem testemunho
    pode sair da secção crítica e atribuir um novo testemunho ao
    sucessor, mantendo outro testemunho existente num terceiro
    processo.

    Para N = 2, esta situação não pode ocorrer, pois o único outro
    processo é precisamente o sucessor. A é, portanto, indutiva
    isoladamente nesse caso.

    Distinguimos a indutividade de uma propriedade da sua
    suficiência para demonstrar a segurança. Uma propriedade pode
    ser satisfeita inicialmente e preservada pelas transições
    sem excluir todos os estados de erro.

    Estas propriedades serão analisadas sem modificar os predicados
    ou as regras de transição do SFOTS original.
    """)
    return


@app.cell
def _(
    And,
    Not,
    Or,
    anel,
    e_invariante,
    extrair_traco,
    fixar_estado,
    instanciar,
    mo,
    sat,
    unsat,
    verificar,
    z3,
):
    # Código desenvolvido com apoio de LLM.

    def propriedades_candidatas(S):
        """Constrói as quatro propriedades naturais do protocolo."""
        N = S["N"]
        w, c, t = S["w"], S["c"], S["t"]

        A = And(*[
            Not(And(t[i], t[j]))
            for i in range(N)
            for j in range(i + 1, N)
        ])

        B = And(*[z3.Implies(c[i], t[i]) for i in range(N)])
        C = Or(*t)
        D = And(*[Not(And(w[i], c[i])) for i in range(N)])

        return {"A": A, "B": B, "C": C, "D": D}


    # Validação das propriedades isoladas.
    _linhas = []

    for _N in (2, 3):
        _S = anel(_N)

        for _nome, _F in propriedades_candidatas(_S).items():
            _Fp = instanciar(_F, _S["X"], _S["Xp"])
            _cond = e_invariante(_S, _F)["condicoes"]

            assert _cond["inicializacao"] == unsat
            assert _cond["preservacao"] == (
                sat if _nome == "A" and _N >= 3 else unsat
            )
            assert _cond["exclusao_erro"] == sat

            _por_regra = []

            for _regra in ("pedir", "entrar", "sair", "passar"):
                _esperado = (
                    sat if _nome == "A" and _N >= 3 and _regra == "sair"
                    else unsat
                )

                for _i in range(_N):
                    verificar(
                        And(_F, _S["regras"][_regra, _i], Not(_Fp)),
                        _esperado,
                        f"N={_N}, {_nome}, {_regra}({_i})"
                    )

                _por_regra.append(_esperado)

            _linhas.append([
                _N, _nome, _cond["inicializacao"], *_por_regra,
                _cond["preservacao"], _cond["exclusao_erro"]
            ])

    # Contraexemplo à preservação de A.
    _S = anel(3)
    _props = propriedades_candidatas(_S)
    _A = _props["A"]
    _Ap = instanciar(_A, _S["X"], _S["Xp"])

    _solver = z3.Solver()
    _solver.add(_A, _S["regras"]["sair", 0], Not(_Ap))
    assert _solver.check() == sat

    _antes, _depois = extrair_traco(
        _solver.model(), [_S["X"], _S["Xp"]]
    )

    verificar(
        And(fixar_estado(_S["X"], _antes), _props["B"]),
        unsat, "Contraexemplo de A: violação de B"
    )

    _estados = []

    for _i in range(3):
        _v_antes = tuple(int(_antes[_i + 3*j]) for j in range(3))
        _v_depois = tuple(int(_depois[_i + 3*j]) for j in range(3))
        _estados.append([f"P{_i}", _v_antes, _v_depois])

    mo.md("\n\n".join([
        tabela_markdown(
            ["N", "Prop.", "Inicialização", "pedir", "entrar", "sair",
             "passar", "Preservação global", "Exclusão do erro"],
            _linhas
        ),
        "**Contraexemplo à preservação de A para N = 3**",
        "Transição executada: `sair(0)`.",
        tabela_markdown(
            ["Processo", "Antes (w,c,t)", "Depois (w,c,t)"],
            _estados
        ),
        "O estado anterior satisfaz A, mas viola B. A transição cria um "
        "testemunho no sucessor, mantendo o testemunho do terceiro processo.",
        "**Testes das propriedades candidatas: OK**"
    ]))
    return (propriedades_candidatas,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6.2. Invariantes construídos à mão

    Construímos dois invariantes:

    $$J_{\min}=A\land B$$

    $$J_{\text{completo}}=A\land B\land C\land D$$

    Utilizamos o termo mínimo apenas relativamente à família
    das quatro propriedades candidatas.

    ### Inicialização e preservação

    Todas as propriedades são satisfeitas pelo estado inicial,
    pelo que ambos os invariantes satisfazem a inicialização.

    A preservação de A em conjunto com B resulta das quatro
    regras originais:

    | Regra | Justificação |
    |---|---|
    | pedir | Não altera os testemunhos nem as secções críticas. |
    | entrar | Exige a posse do testemunho e não altera os testemunhos. |
    | sair | Por B, o processo que sai possui um testemunho. Por A, é o único. A regra transfere-o para o sucessor e retira o processo da secção crítica. |
    | passar | Transfere o único testemunho de um processo inativo para o sucessor. |

    Assim, A e B são preservadas conjuntamente.

    Como C e D são indutivas isoladamente, a conjunção das
    quatro propriedades é também indutiva.

    ### Exclusão do erro

    Se dois processos distintos estivessem simultaneamente
    na secção crítica, B obrigaria ambos a possuir o testemunho,
    contradizendo A.

    Portanto:

    $$J_{\min}\Rightarrow\neg E$$

    Como o invariante completo implica o mínimo, ambos excluem
    os estados de erro.

    A e B são necessárias dentro da família das conjunções
    das propriedades candidatas: sem A podem existir dois
    processos críticos com testemunho; sem B podem existir dois
    processos críticos apesar de existir apenas um testemunho.

    C e D não são necessárias para este argumento de segurança.

    ### Caracterização exata dos estados acessíveis

    Seja R o conjunto dos estados acessíveis do protocolo original.

    Como o invariante completo é indutivo:

    $$R\Rightarrow J_{\text{completo}}$$

    Reciprocamente, qualquer estado que satisfaça o invariante
    completo possui exatamente um testemunho.

    O detentor pode estar inativo, à espera ou na secção crítica.
    Os restantes processos podem estar inativos ou à espera.

    Qualquer estado com estas características pode ser alcançado:

    1. Partimos do estado inicial e utilizamos passar até
       colocar o testemunho no processo pretendido.
    2. Executamos pedir nos restantes processos que devem
       ficar à espera.
    3. Se o detentor do testemunho deve ficar à espera,
       executamos pedir nesse processo. Se deve ficar na
       secção crítica, executamos pedir seguido de entrar.

    Logo:

    $$J_{\text{completo}}\Rightarrow R$$

    Concluímos que, para qualquer N >= 2:

    $$J_{\text{completo}}\equiv R$$

    ### Número de estados representados

    No invariante mínimo existem duas possibilidades:

    - Nenhum testemunho: todos os processos estão fora da
      secção crítica e as variáveis de espera são livres,
      dando 2^N estados.
    - Exatamente um testemunho: existem N escolhas para o
      detentor, quatro combinações de espera e secção crítica
      para esse processo e duas possibilidades para cada
      processo restante.

    Portanto:

    $$
    |J_{\min}|=2^N+4N\,2^{N-1}=(2N+1)2^N
    $$

    No invariante completo existe exatamente um testemunho,
    o seu detentor possui três situações possíveis e os
    restantes processos possuem duas situações possíveis.

    Assim:

    $$
    |J_{\text{completo}}|=|R|=3N\,2^{N-1}
    $$

    O invariante mínimo representa uma aproximação superior
    estrita dos estados acessíveis, enquanto o completo
    representa exatamente esse conjunto.

    Estas conclusões serão verificadas automaticamente para
    N = 2 e N = 3.
    """)
    return


@app.cell
def _(Not, extrair_traco, fixar_estado, free_vars, sat, unsat, z3):
    # Código desenvolvido com apoio de LLM.

    def estados_invariante(S, inv):
        """Enumera os estados que satisfazem o invariante."""

        assert free_vars(inv).issubset(set(S["X"]))

        solver = z3.Solver()
        solver.add(inv)

        estados = set()

        while True:
            r = solver.check()

            if r == unsat:
                return estados

            if r != sat:
                raise RuntimeError(
                    "Enumeração de estados inconclusiva."
                )

            estado = extrair_traco(
                solver.model(), [S["X"]]
            )[0]

            estados.add(estado)

            # Excluir o estado já encontrado.
            solver.add(
                Not(fixar_estado(S["X"], estado))
            )

    return (estados_invariante,)


@app.cell
def _(
    And,
    Not,
    anel,
    e_invariante,
    estados_invariante,
    instanciar,
    mo,
    propriedades_candidatas,
    referencias_bfs,
    sat,
    unsat,
    verificar,
):
    # Código desenvolvido com apoio de LLM.

    def invariantes_manuais(S):
        """Constrói os invariantes mínimo e completo."""
        props = propriedades_candidatas(S)

        return {
            "J_min": And(props["A"], props["B"]),
            "J_completo": And(
                props["A"], props["B"], props["C"], props["D"]
            )
        }


    certificados_manuais = {}
    _linhas, _linhas_estados, _linhas_reg = [], [], []

    for _N in (2, 3):
        _S = anel(_N)
        _invs = invariantes_manuais(_S)
        _R = referencias_bfs[_N, False]["estados_acessiveis"]

        _contagens = {
            "J_min": (2 * _N + 1) * 2**_N,
            "J_completo": 3 * _N * 2**(_N - 1)
        }

        for _nome, _inv in _invs.items():
            _validacao = e_invariante(_S, _inv)
            assert _validacao["valido"]

            _cond = _validacao["condicoes"]
            _linhas.append([
                _N, _nome, _cond["inicializacao"],
                _cond["preservacao"], _cond["exclusao_erro"]
            ])

            _J = estados_invariante(_S, _inv)
            assert len(_J) == _contagens[_nome]
            assert _R.issubset(_J)

            if _nome == "J_completo":
                assert _J == _R
            else:
                assert _R < _J

            certificados_manuais[_N, _nome] = {
                "invariante": _inv,
                "validacao": _validacao,
                "estados": _J
            }

            _linhas_estados.append([
                _N, _nome, _contagens[_nome], len(_J),
                len(_R), len(_J - _R),
                "Sim" if _J == _R else "Não"
            ])

        verificar(
            And(_invs["J_completo"], Not(_invs["J_min"])),
            unsat, f"N={_N}: completo implica mínimo"
        )

        verificar(
            And(_invs["J_min"], Not(_invs["J_completo"])),
            sat, f"N={_N}: mínimo não implica completo"
        )

    # Teste negativo: variante com regeneração.
    for _N in (2, 3):
        _S = anel(_N, regenera=True)
        _J = invariantes_manuais(_S)["J_min"]

        _validacao = e_invariante(_S, _J)
        _cond = _validacao["condicoes"]

        assert not _validacao["valido"]
        assert _cond["inicializacao"] == unsat
        assert _cond["preservacao"] == sat
        assert _cond["exclusao_erro"] == unsat

        _Jp = instanciar(_J, _S["X"], _S["Xp"])

        verificar(
            And(_J, _S["regras"]["regenerar", 1], Not(_Jp)),
            sat, f"N={_N}: regeneração viola J_min"
        )

        _linhas_reg.append([
            _N, _cond["inicializacao"],
            _cond["preservacao"], _cond["exclusao_erro"]
        ])

    mo.md("\n\n".join([
        "### Validação dos invariantes manuais",
        tabela_markdown(
            ["N", "Invariante", "Inicialização", "Preservação", "Exclusão do erro"],
            _linhas
        ),
        "### Comparação com os estados acessíveis",
        tabela_markdown(
            ["N", "Invariante", "Contagem teórica", "Contagem SMT",
             "BFS", "Estados adicionais", "Exato"],
            _linhas_estados
        ),
        "### Teste negativo — Regeneração",
        tabela_markdown(
            ["N", "Inicialização", "Preservação", "Exclusão do erro"],
            _linhas_reg
        ),
        "J_min continua a implicar a exclusão mútua, mas deixa de ser "
        "preservado na variante com regeneração.",
        "**Todos os testes dos invariantes manuais: OK**"
    ]))
    return certificados_manuais, invariantes_manuais


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6.3. Comparação semântica e estrutural dos invariantes

    Comparamos os invariantes manuais com os certificados
    originais do PDR, ITP e Spacer, reutilizando os resultados
    da comparação experimental.

    Dados dois invariantes F e G, testamos:

    $$F\land\neg G$$

    $$G\land\neg F$$

    Dois resultados UNSAT demonstram equivalência. Apenas
    um UNSAT, acompanhado de SAT na outra consulta,
    demonstra uma implicação estrita. Dois resultados SAT
    indicam incomparabilidade. Uma resposta unknown torna
    a classificação inconclusiva.

    Verificamos também quais das propriedades A, B, C e D
    são implicadas pelos invariantes automáticos.

    Como J_completo caracteriza exatamente os estados
    acessíveis, qualquer invariante indutivo de segurança
    válido deve satisfazer:

    $$J_{\text{completo}}\Rightarrow J_{\text{auto}}$$

    Confirmamos as implicações através da inclusão dos
    conjuntos de estados enumerados.

    Distinguimos três aspetos:

    - Força lógica: implicação entre invariantes.
    - Precisão semântica: estados adicionais relativamente à BFS.
    - Dimensão sintática: número de nós da árvore sintática.

    Analisamos ainda as redundâncias conjuntivas do PDR
    para N = 2 e as redundâncias disjuntivas do ITP para
    N = 2 e N = 3.

    Uma componente conjuntiva F_i é redundante quando:

    $$\bigwedge_{j\neq i}F_j\Rightarrow F_i$$

    Uma componente disjuntiva F_i é redundante quando:

    $$F_i\Rightarrow\bigvee_{j\neq i}F_j$$

    As remoções são sequenciais e exigem confirmação por
    SMT. Verificamos a equivalência e a validade dos
    invariantes reduzidos.

    Esta análise é posterior à verificação. Os certificados
    originais e as medições experimentais não são alterados.
    """)
    return


@app.cell
def _(
    And,
    Not,
    Or,
    anel,
    certificados_manuais,
    comparacao_experimental,
    dimensao_invariante,
    e_invariante,
    estados_invariante,
    mo,
    propriedades_candidatas,
    referencias_bfs,
    registos_por_configuracao,
    sat,
    unsat,
    z3,
):
    # Código desenvolvido com apoio de LLM.


    def testar_implicacao(F, G):
        """Testa a implicação F => G."""
        solver = z3.Solver()
        solver.add(F, Not(G))
        return solver.check()


    def classificar_relacao(r1, r2):
        """Classifica a relação entre o manual e o automático."""
        if r1 == z3.unknown or r2 == z3.unknown:
            return "Inconclusivo"
        if r1 == unsat and r2 == unsat:
            return "Equivalentes"
        if r1 == unsat:
            return "Manual mais forte"
        if r2 == unsat:
            return "Automático mais forte"
        return "Incomparáveis"


    def remover_redundancias(inv, conjuntiva):
        """Remove componentes conjuntivas ou disjuntivas redundantes."""
        combinar = And if conjuntiva else Or
        reconhecer = z3.is_and if conjuntiva else z3.is_or

        def componentes(f):
            if reconhecer(f):
                return [
                    parte
                    for filho in f.children()
                    for parte in componentes(filho)
                ]
            return [f]

        partes = componentes(inv)
        n_inicial = len(partes)
        inconclusivos = 0
        i = 0

        while i < len(partes):
            restantes = combinar(*(partes[:i] + partes[i+1:]))

            if conjuntiva:
                r = testar_implicacao(restantes, partes[i])
            else:
                r = testar_implicacao(partes[i], restantes)

            if r == unsat:
                partes.pop(i)
            else:
                if r == z3.unknown:
                    inconclusivos += 1
                i += 1

        # Preservar a fórmula original se não houve remoções.
        if len(partes) == n_inicial:
            reduzido = inv
        elif len(partes) == 1:
            reduzido = partes[0]
        else:
            reduzido = combinar(*partes)

        return reduzido, n_inicial, len(partes), inconclusivos


    # --- COMPARAÇÃO SEMÂNTICA E ESTRUTURAL ---

    _linhas_relacoes = []
    _linhas_props = []
    _linhas_estados = []
    _linhas_reducoes = []
    _diagnosticos = []

    # Âmbito da análise estrutural realizada anteriormente.
    _modos = {
        (2, "PDR"): True,
        (2, "ITP"): False,
        (3, "ITP"): False
    }

    for _N in (2, 3):
        _S = anel(_N)
        _props = propriedades_candidatas(_S)
        _R = referencias_bfs[_N, False]["estados_acessiveis"]

        _manuais = {
            _nome: certificados_manuais[_N, _nome]
            for _nome in ("J_min", "J_completo")
        }

        # Reutilizar os estados enumerados na secção 6.2.
        for _nome, _cert in _manuais.items():
            assert _cert["validacao"]["valido"]
            _M = _cert["estados"]

            _linhas_estados.append([
                _N, _nome, len(_M), len(_M - _R),
                "Sim" if _M == _R else "Não",
                dimensao_invariante(_cert["invariante"])
            ])

        assert _manuais["J_completo"]["estados"] == _R
        assert _R < _manuais["J_min"]["estados"]

        _grupo = comparacao_experimental["concordancias"].get((_N, False))

        if _grupo in ("divergencia", "falha_validacao"):
            _diagnosticos.append(
                f"- N={_N}: diagnóstico experimental do grupo: {_grupo}."
            )

        for _algoritmo in ("PDR", "ITP", "Spacer"):
            _r = registos_por_configuracao.get((_N, False, _algoritmo))
            _conjuntiva = _modos.get((_N, _algoritmo))
            _tipo = "Conjuntiva" if _conjuntiva else "Disjuntiva"

            # Certificados indisponíveis ou inadequados.
            if _r is None:
                _motivo = "Não executado"
            elif _r["falha_validacao"]:
                _motivo = "Falha de validação"
            elif _r["divergencia_bfs"]:
                _motivo = "Divergência"
            elif _r["resultado"] != "safe":
                _motivo = f"Sem invariante ({_r['resultado']})"
            elif _r["invariante"] is None:
                _motivo = "Certificado indisponível"
            else:
                _motivo = None

            if _motivo is not None:
                for _nome in _manuais:
                    _linhas_relacoes.append([
                        _N, _algoritmo, _nome, "—", "—", _motivo
                    ])

                _linhas_props.append([_N, _algoritmo, *["—"] * 4])
                _linhas_estados.append([_N, _algoritmo, *["—"] * 4])

                if _conjuntiva is not None:
                    _linhas_reducoes.append([
                        _N, _algoritmo, _tipo,
                        "—", "—", "—", "—", _motivo
                    ])

                _diagnosticos.append(
                    f"- N={_N}, {_algoritmo}: {_motivo}."
                )
                continue

            assert _r["validacao"]["valido"]
            _auto = _r["invariante"]

            # Enumerar apenas uma vez cada invariante automático.
            try:
                _J = estados_invariante(_S, _auto)
            except RuntimeError as _erro:
                _J = None
                _diagnosticos.append(f"- N={_N}, {_algoritmo}: {_erro}")

            if _J is not None:
                assert _R.issubset(_J)
                _linhas_estados.append([
                    _N, _algoritmo, len(_J), len(_J - _R),
                    "Sim" if _J == _R else "Não",
                    _r["dimensao"]
                ])
            else:
                _linhas_estados.append([
                    _N, _algoritmo, "N/D", "N/D",
                    "Inconclusivo", _r["dimensao"]
                ])

            # Implicações nos dois sentidos.
            for _nome, _cert in _manuais.items():
                _manual = _cert["invariante"]
                _M = _cert["estados"]

                _r1 = testar_implicacao(_manual, _auto)
                _r2 = testar_implicacao(_auto, _manual)

                if _J is not None:
                    if _r1 != z3.unknown:
                        assert (_r1 == unsat) == _M.issubset(_J)
                    if _r2 != z3.unknown:
                        assert (_r2 == unsat) == _J.issubset(_M)

                if _nome == "J_completo":
                    assert _r1 != sat

                    if _r1 == z3.unknown:
                        _confirmacao = (
                            "confirmada pela inclusão dos conjuntos"
                            if _J is not None
                            else "sem confirmação por enumeração"
                        )

                        _diagnosticos.append(
                            f"- N={_N}, {_algoritmo}: implicação de "
                            f"J_completo inconclusiva no SMT, {_confirmacao}."
                        )

                _linhas_relacoes.append([
                    _N, _algoritmo, _nome, _r1, _r2,
                    classificar_relacao(_r1, _r2)
                ])

            # Propriedades globais A, B, C e D.
            _valores = []

            for _nome in ("A", "B", "C", "D"):
                _resultado = testar_implicacao(_auto, _props[_nome])

                if _resultado == unsat:
                    _valores.append("Sim")
                elif _resultado == sat:
                    _valores.append("Não")
                else:
                    _valores.append("Inconclusivo")

            _linhas_props.append([_N, _algoritmo, *_valores])

            # Análise posterior das redundâncias.
            if _conjuntiva is not None:
                _reduzido, _antes, _depois, _inc = remover_redundancias(
                    _auto, _conjuntiva
                )

                if _antes == _depois:
                    _equivalencia = "Idêntico"
                    _validade = "Original validado"
                    _dim_reduzida = _r["dimensao"]
                else:
                    _solver = z3.Solver()
                    _solver.add(_auto != _reduzido)
                    _eq = _solver.check()

                    assert _eq != sat, "A redução não preserva a equivalência."

                    _validacao = e_invariante(_S, _reduzido)

                    assert all(
                        v != sat for v in _validacao["condicoes"].values()
                    ), "O invariante reduzido não é válido."

                    _equivalencia = (
                        "OK" if _eq == unsat else "Inconclusivo"
                    )
                    _validade = (
                        "OK" if _validacao["valido"] else "Inconclusivo"
                    )
                    _dim_reduzida = dimensao_invariante(_reduzido)

                _linhas_reducoes.append([
                    _N, _algoritmo, _tipo,
                    f"{_antes} → {_depois} ({_antes - _depois} removidas)",
                    f"{_r['dimensao']} → {_dim_reduzida}",
                    _inc, _equivalencia, _validade
                ])


    # --- APRESENTAÇÃO ---

    mo.md("\n\n".join([
        "### Relações lógicas entre invariantes",
        tabela_markdown(
            ["N", "Algoritmo", "Manual", "Manual → Auto",
             "Auto → Manual", "Relação"],
            _linhas_relacoes
        ),
        "UNSAT confirma a implicação; SAT demonstra que não é válida.",

        "### Propriedades implicadas pelos invariantes automáticos",
        tabela_markdown(
            ["N", "Algoritmo", "A", "B", "C", "D"],
            _linhas_props
        ),

        "### Precisão e dimensão dos invariantes",
        tabela_markdown(
            ["N", "Invariante", "Estados", "Adicionais à BFS",
             "Exato", "Dimensão sintática"],
            _linhas_estados
        ),

        "### Análise de redundâncias",
        tabela_markdown(
            ["N", "Algoritmo", "Tipo", "Componentes",
             "Dimensão sintática", "Testes inconclusivos",
             "Equivalência", "Validade"],
            _linhas_reducoes
        ),
        "Uma consulta de redundância inconclusiva não autoriza "
        "a remoção da componente.",

        "### Validação e diagnóstico",
        "As implicações conclusivas foram confrontadas com as "
        "inclusões dos conjuntos sempre que a enumeração terminou.",
        "\n".join(_diagnosticos) if _diagnosticos
        else "Não foram registados diagnósticos adicionais."
    ]))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6.4. k-indução reforçada

    Na alínea 2 verificámos que a propriedade original de
    exclusão mútua,

    $$P=\neg E$$

    não é diretamente indutiva.

    Existem estados inacessíveis que satisfazem P, mas a
    partir dos quais uma transição pode conduzir a um estado
    de erro.

    Pretendemos reforçar a propriedade com condições naturais
    do protocolo, excluindo esses contraexemplos da hipótese
    indutiva.

    Consideramos as propriedades:

    - P
    - P ∧ A
    - P ∧ B
    - P ∧ C
    - P ∧ D
    - P ∧ J_min
    - P ∧ J_completo

    Para cada propriedade F, reutilizamos a função k_inducao
    com k = 1, considerando como predicado de erro:

    $$E_F=\neg F$$

    Criamos uma cópia superficial do SFOTS e substituímos
    exclusivamente o predicado de erro.

    Os predicados I e T permanecem inalterados.

    Os reforços individuais continuam a admitir contraexemplos
    ao passo indutivo.

    Por exemplo, P ∧ A permite que um processo esteja na
    secção crítica sem testemunho e que outro processo à espera
    possua o único testemunho e entre na secção crítica.

    P ∧ B permite a existência de vários testemunhos, pelo que
    dois processos podem entrar na secção crítica.

    As propriedades C e D também não impedem este último
    contraexemplo.

    Em contrapartida, os invariantes manuais são indutivos e
    implicam a propriedade de segurança.

    Para qualquer um desses invariantes J:

    $$I\Rightarrow P\land J$$

    $$P\land J\land T\Rightarrow P'\land J'$$

    Consequentemente, o caso base e o passo indutivo da
    1-indução são ambos insatisfazíveis.

    O reforço permite, portanto, demonstrar a segurança do
    protocolo através da indução simples, sem alterar o
    comportamento do sistema.
    """)
    return


@app.cell
def _(
    And,
    Not,
    anel,
    invariantes_manuais,
    k_inducao,
    mo,
    propriedades_candidatas,
    sat,
    unsat,
):
    # Código desenvolvido com apoio de LLM.

    _linhas = []

    for _N in (2, 3):
        _S = anel(_N)
        _E_original = _S["E"]
        _P = Not(_E_original)

        _props = propriedades_candidatas(_S)
        _invs = invariantes_manuais(_S)

        _casos = {
            "P": _P,
            "P ∧ A": And(_P, _props["A"]),
            "P ∧ B": And(_P, _props["B"]),
            "P ∧ C": And(_P, _props["C"]),
            "P ∧ D": And(_P, _props["D"]),
            "P ∧ J_min": And(_P, _invs["J_min"]),
            "P ∧ J_completo": And(_P, _invs["J_completo"])
        }

        for _nome, _F in _casos.items():
            # Alterar exclusivamente o predicado de erro.
            _S_reforcado = {**_S, "E": Not(_F)}

            assert all(
                _S_reforcado[chave] is valor
                for chave, valor in _S.items() if chave != "E"
            )

            _r = k_inducao(_S_reforcado, 1)
            _esperado = (
                unsat if _nome in ("P ∧ J_min", "P ∧ J_completo") else sat
            )

            assert _r["base"] == unsat
            assert _r["passo"] == _esperado

            _linhas.append([
                _N, _nome, _r["base"], _r["passo"],
                "Sim" if _r["passo"] == unsat else "Não"
            ])

        assert _S["E"] is _E_original

    mo.md("\n\n".join([
        "### Resultados da 1-indução",
        tabela_markdown(
            ["N", "Propriedade", "Caso base", "Passo indutivo",
             "Segurança demonstrada"],
            _linhas
        ),
        "Os reforços individuais são insuficientes. Ambos os invariantes "
        "manuais permitem demonstrar a segurança sem alterar I ou T.",
        "**Todos os testes da k-indução reforçada: OK**"
    ]))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Discussão das extensões

    Na execução de referência, os invariantes do ITP foram equivalentes
    a J_completo para N = 2 e N = 3, enquanto J_min foi estritamente
    mais forte do que os invariantes do PDR e do Spacer.

    Um invariante não necessita de caracterizar exatamente os estados
    acessíveis para demonstrar a segurança. Fórmulas equivalentes podem
    ter dimensões sintáticas diferentes, e a igualdade de cardinalidades
    não demonstra equivalência lógica.

    O reforço com J_min ou J_completo permite demonstrar a segurança
    através da 1-indução, ao contrário dos reforços individuais.

    # 7. Conclusão geral

    O protocolo original é seguro para qualquer $N\geq2$, como demonstra
    o invariante indutivo construído à mão. O invariante completo
    caracteriza ainda exatamente os estados acessíveis.

    A variante com regeneração viola a exclusão mútua, conforme os
    traços de erro obtidos pelo BMC e validados através da BFS.

    A comparação experimental permite estudar o comportamento das
    três implementações de verificação, complementando os resultados
    com validações independentes dos certificados.

    As extensões mostram que a suficiência para demonstrar a segurança,
    a precisão semântica e a dimensão sintática são aspetos distintos.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Registo da interação

    Ligação à conversa utilizada no desenvolvimento:

    [Registo da interação com a LLM](https://chatgpt.com/share/6b14e3f5-6a10-83ed-acf0-d03a70c5c77f)
    """)
    return


if __name__ == "__main__":
    app.run()
