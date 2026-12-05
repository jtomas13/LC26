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
def _(Bool):
    def clone(S, tag):
        """Cria um vetor de estado identificado por uma etiqueta."""
        return [Bool(f"{v}__clone_{tag}") for v in S["X"]]

    return (clone,)


@app.cell
def _(substitute):
    def instanciar(formula, origem, destino):
        if len(origem) != len(destino):
            raise ValueError(
                "Os vetores devem ter o mesmo comprimento."
            )

        return substitute(formula, *zip(origem, destino))

    return (instanciar,)


@app.cell
def _(And):
    def transicao(X, Xp, guarda, atualizacoes):
        if len(X) != len(Xp):
            raise ValueError(
                "Os vetores de estado devem ter o mesmo comprimento."
            )

        return And(guarda, *[
            vp == atualizacoes.get(v, v)
            for v, vp in zip(X, Xp)
        ])

    return (transicao,)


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

    Verificamos a correspondência entre o SFOTS implementado
    e a especificação do enunciado através de consultas ao Z3.

    | Grupo de testes | Aspetos verificados |
    |---|---|
    | Estado inicial e erro | Configuração inicial, domínio de N e deteção da violação da exclusão mútua. |
    | Regras de transição | Guardas, efeitos, preservação das variáveis e transferência circular do testemunho. |
    | Relação global e regeneração | Composição das regras, ausência de ações simultâneas e de transições de identidade, disponibilidade da regeneração. |
    | Clones e instanciação | Dimensão, identificação das variáveis e substituição dos predicados. |

    Os resultados SAT e UNSAT são utilizados para confirmar,
    respetivamente, a possibilidade ou impossibilidade dos
    comportamentos testados.

    Estes testes validam a construção do modelo, mas não
    constituem, por si só, uma prova de segurança do protocolo.
    """)
    return


@app.cell
def _(And, Not, Solver, sat, unsat):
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


    def testar_passo(S, regra, i, antes, depois):
        """Testa uma transição permitida e as suas preservações."""
        R = S["regras"][regra, i]

        A = fixar_estado(S["X"], antes)
        B = fixar_estado(S["Xp"], depois)

        verificar(
            And(A, R, B),
            sat,
            f"{regra}({i}): transição permitida"
        )

        verificar(
            And(A, R, Not(B)),
            unsat,
            f"{regra}({i}): condições de preservação"
        )


    def testar_bloqueio(S, regra, i, antes):
        """Testa uma regra cuja guarda não é satisfeita."""
        A = fixar_estado(S["X"], antes)
        R = S["regras"][regra, i]

        verificar(
            And(A, R),
            unsat,
            f"{regra}({i}): transição proibida"
        )

    return estado_teste, fixar_estado, testar_bloqueio, testar_passo, verificar


@app.cell
def _(And, anel, estado_teste, fixar_estado, mo, sat, unsat, verificar):
    # Código desenvolvido com apoio de LLM.

    # Estado inicial
    for _N in (2, 3):
        _S = anel(_N)
        _inicial = estado_teste(_N, testemunho=[0])
        _esperado = fixar_estado(_S["X"], _inicial)

        verificar(
            _S["I"] != _esperado,
            unsat,
            "Correspondência com o estado inicial"
        )

        verificar(
            And(_S["I"], _S["E"]),
            unsat,
            "Estado inicial sem erro"
        )

    # Domínio de N
    for _N in (0, 1, -1, 2.5):
        try:
            anel(_N)
        except ValueError:
            pass
        else:
            raise AssertionError(f"N inválido aceite: {_N}")

    # Predicado de erro
    _S = anel(3)

    for _criticos in [
        [], [0], [1], [2],
        [0, 1], [0, 2], [1, 2],
        [0, 1, 2]
    ]:
        _estado = estado_teste(3, critica=_criticos)
        _resultado = sat if len(_criticos) >= 2 else unsat

        verificar(
            And(
                fixar_estado(_S["X"], _estado),
                _S["E"]
            ),
            _resultado,
            f"Predicado de erro: processos {_criticos}"
        )

    mo.md("**Estado inicial e predicado de erro: OK**")
    return


@app.cell
def _(anel, estado_teste, mo, testar_bloqueio, testar_passo):
    # Código desenvolvido com apoio de LLM.

    _S = anel(3)

    # --- PEDIR ---

    testar_passo(
        _S, "pedir", 1,
        estado_teste(3, testemunho=[0]),
        estado_teste(3, espera=[1], testemunho=[0])
    )

    # Não pode pedir se já estiver à espera ou em crítica.
    testar_bloqueio(
        _S, "pedir", 1,
        estado_teste(3, espera=[1], testemunho=[0])
    )

    testar_bloqueio(
        _S, "pedir", 1,
        estado_teste(3, critica=[1], testemunho=[1])
    )


    # --- ENTRAR ---

    testar_passo(
        _S, "entrar", 1,
        estado_teste(3, espera=[0, 1], testemunho=[1]),
        estado_teste(3, espera=[0], critica=[1], testemunho=[1])
    )

    # Não pode entrar sem testemunho.
    testar_bloqueio(
        _S, "entrar", 1,
        estado_teste(3, espera=[1], testemunho=[0])
    )

    # Não pode entrar sem estar à espera.
    testar_bloqueio(
        _S, "entrar", 1,
        estado_teste(3, testemunho=[1])
    )


    # --- SAIR ---

    testar_passo(
        _S, "sair", 0,
        estado_teste(3, espera=[1], critica=[0], testemunho=[0]),
        estado_teste(3, espera=[1], testemunho=[1])
    )

    # Transferência do último processo para o primeiro.
    testar_passo(
        _S, "sair", 2,
        estado_teste(3, critica=[2], testemunho=[2]),
        estado_teste(3, testemunho=[0])
    )

    # Não pode sair se não estiver na secção crítica.
    testar_bloqueio(
        _S, "sair", 0,
        estado_teste(3, testemunho=[0])
    )

    # Estado inacessível, mas permitido pela guarda da regra.
    testar_passo(
        _S, "sair", 1,
        estado_teste(3, critica=[1], testemunho=[0]),
        estado_teste(3, testemunho=[0, 2])
    )


    # --- PASSAR ---

    testar_passo(
        _S, "passar", 0,
        estado_teste(3, espera=[1], testemunho=[0]),
        estado_teste(3, espera=[1], testemunho=[1])
    )

    # Transferência do último processo para o primeiro.
    testar_passo(
        _S, "passar", 2,
        estado_teste(3, testemunho=[2]),
        estado_teste(3, testemunho=[0])
    )

    # Não pode passar se estiver à espera.
    testar_bloqueio(
        _S, "passar", 0,
        estado_teste(3, espera=[0], testemunho=[0])
    )

    # Não pode passar se estiver na secção crítica.
    testar_bloqueio(
        _S, "passar", 0,
        estado_teste(3, critica=[0], testemunho=[0])
    )

    # Não pode passar se não possuir o testemunho.
    testar_bloqueio(
        _S, "passar", 0,
        estado_teste(3, testemunho=[1])
    )

    mo.md("**Regras originais e condições de preservação: OK**")
    return


@app.cell
def _(
    And,
    Or,
    anel,
    estado_teste,
    fixar_estado,
    mo,
    testar_bloqueio,
    testar_passo,
    unsat,
    verificar,
):
    # Código desenvolvido com apoio de LLM.

    _original = anel(3)
    _regeneracao = anel(3, regenera=True)

    # --- RELAÇÃO DE TRANSIÇÃO GLOBAL ---

    for _S in (_original, _regeneracao):

        # Confirmar as regras disponíveis.
        _nomes = ["pedir", "entrar", "sair", "passar"]

        if _S["regenera"]:
            _nomes.append("regenerar")

        assert set(_S["regras"]) == {
            (r, i)
            for r in _nomes
            for i in range(_S["N"])
        }

        # T deve corresponder à disjunção das regras individuais.
        verificar(
            _S["T"] != Or(*_S["regras"].values()),
            unsat,
            "Composição da relação global"
        )

        # Dois processos não podem pedir simultaneamente.
        verificar(
            And(
                fixar_estado(
                    _S["X"],
                    estado_teste(3, testemunho=[0])
                ),
                _S["T"],
                fixar_estado(
                    _S["Xp"],
                    estado_teste(3, espera=[0, 1], testemunho=[0])
                )
            ),
            unsat,
            "Dois pedidos simultâneos"
        )

        # Não devem existir transições de identidade.
        verificar(
            And(
                _S["T"],
                And(*[
                    v == vp
                    for v, vp in zip(_S["X"], _S["Xp"])
                ])
            ),
            unsat,
            "Transição de identidade"
        )


    # --- REGENERAÇÃO ---

    _antes = estado_teste(3, espera=[1], testemunho=[0])
    _depois = estado_teste(3, espera=[1], testemunho=[0, 1])

    # Um processo à espera e sem testemunho pode regenerá-lo.
    testar_passo(
        _regeneracao, "regenerar", 1,
        _antes, _depois
    )

    # Não pode regenerar sem estar à espera.
    testar_bloqueio(
        _regeneracao, "regenerar", 1,
        estado_teste(3, testemunho=[0])
    )

    # Não pode regenerar se já possuir testemunho.
    testar_bloqueio(
        _regeneracao, "regenerar", 1,
        estado_teste(3, espera=[1], testemunho=[1])
    )

    # A regeneração não é permitida no protocolo original.
    verificar(
        And(
            fixar_estado(_original["X"], _antes),
            _original["T"],
            fixar_estado(_original["Xp"], _depois)
        ),
        unsat,
        "Regeneração no protocolo original"
    )

    mo.md("**Relação global e variante com regeneração: OK**")
    return


@app.cell
def _(
    And,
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

    _S = anel(2)

    _X0 = clone(_S, "X0")
    _X1 = clone(_S, "X1")

    # Os clones mantêm a dimensão do vetor original.
    assert len(_X0) == len(_X1) == len(_S["X"])

    # Os diferentes vetores têm variáveis distintas.
    _variaveis = _S["X"] + _S["Xp"] + _X0 + _X1

    assert len(set(_variaveis)) == len(_variaveis)

    # A mesma etiqueta identifica o mesmo vetor simbólico.
    assert all(
        a.eq(b)
        for a, b in zip(_X0, clone(_S, "X0"))
    )

    # Instanciação dos predicados.
    _I0 = instanciar(_S["I"], _S["X"], _X0)
    _E0 = instanciar(_S["E"], _S["X"], _X0)

    _T01 = instanciar(
        _S["T"],
        _S["X"] + _S["Xp"],
        _X0 + _X1
    )

    _antes = estado_teste(2, testemunho=[0])
    _depois = estado_teste(2, espera=[0], testemunho=[0])

    # Instanciação de I.
    verificar(
        _I0 != fixar_estado(_X0, _antes),
        unsat,
        "Instanciação de I"
    )

    # Instanciação de E.
    verificar(
        _E0 != And(_X0[2], _X0[3]),
        unsat,
        "Instanciação de E"
    )

    # Instanciação de T: o processo 0 pode pedir.
    verificar(
        And(
            _I0,
            _T01,
            fixar_estado(_X1, _depois)
        ),
        sat,
        "Instanciação de T"
    )

    # O estado inicial não pode permanecer inalterado.
    verificar(
        And(
            _I0,
            _T01,
            fixar_estado(_X1, _antes)
        ),
        unsat,
        "Transição proibida sobre clones"
    )

    mo.md("**Criação de clones e instanciação: OK**")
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
def _(bfs, mo):
    # Código desenvolvido com apoio de LLM.

    # N, regeneração, estados acessíveis, estados de erro, comprimento
    _casos = [
        (2, False, 12, 0, None),
        (2, True,  20, 1, 5),
        (3, False, 36, 0, None),
        (3, True, 116, 13, 5)
    ]

    _linhas = [
        "| N | Variante | Estados acessíveis | Estados de erro | Seguro | Comprimento |",
        "|---|---|---|---|---|---|"
    ]

    _tracos = []

    for _N, _regenera, _n_estados, _n_erros, _comprimento in _casos:
        _resultado = bfs(_N, _regenera)
        _traco = _resultado["traco"]

        # Validar os resultados da exploração
        assert _resultado["n_estados"] == _n_estados
        assert _resultado["n_erros"] == _n_erros
        assert _resultado["seguro"] == (_n_erros == 0)

        if _traco is None:
            assert _comprimento is None
            _k = "-"
        else:
            _estados = _traco["estados"]
            _acoes = _traco["acoes"]
            _k = len(_acoes)

            assert _k == _comprimento
            assert len(_estados) == _k + 1

            # O traço começa no estado inicial
            assert _estados[0] == (
                (False,) * (2*_N)
                + (True,)
                + (False,) * (_N-1)
            )

            # Cada passo corresponde a uma regra permitida
            for _i, _acao in enumerate(_acoes):
                assert (_acao, _estados[_i+1]) in sucessores(
                    _estados[_i], _N, _regenera
                )

            # O traço termina num estado de erro
            assert sum(_estados[-1][_N:2*_N]) >= 2

            # Preparar a apresentação do traço
            _tracos.append(f"**Traço de erro para N = {_N}**")
            _tracos.append(f"- Estado inicial: `{_estados[0]}`")

            for _i, (_regra, _processo) in enumerate(_acoes):
                _tracos.append(
                    f"- Passo {_i+1}: {_regra}({_processo})"
                    f" → `{_estados[_i+1]}`"
                )

            _tracos.append("")

        _variante = "Regeneração" if _regenera else "Original"
        _seguro = "Sim" if _resultado["seguro"] else "Não"

        _linhas.append(
            f"| {_N} | {_variante} | "
            f"{_resultado['n_estados']} | "
            f"{_resultado['n_erros']} | {_seguro} | {_k} |"
        )

    mo.md("\n".join(
        _linhas + ["", "**Testes da BFS: OK**", ""] + _tracos
    ))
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
def _(anel, bfs, k_inducao, mo, sat, unsat):
    # Código desenvolvido com apoio de LLM.

    _linhas = [
        "| N | k | Caso base | Passo indutivo | Conclusão |",
        "|---|---|---|---|---|"
    ]

    _contraexemplos = []

    for _N in (2, 3):
        _S = anel(_N)
        _bfs = bfs(_N)

        assert _bfs["seguro"]

        for _k in range(1, 6):
            _resultado = k_inducao(_S, _k)

            _base = _resultado["base"]
            _passo = _resultado["passo"]
            _traco = _resultado["contraexemplo"]

            # Resultados esperados para o protocolo original
            assert _base == unsat

            _esperado = unsat if _N == 2 and _k == 5 else sat
            assert _passo == _esperado

            if _passo == unsat:
                _conclusao = "Seguro"

            else:
                _conclusao = "Inconclusivo"

                # Validar o contraexemplo
                assert len(_traco) == _k + 1
                assert len(set(_traco)) == len(_traco)

                assert all(
                    sum(s[_N:2*_N]) < 2
                    for s in _traco[:-1]
                )

                assert sum(_traco[-1][_N:2*_N]) >= 2

                assert _traco[0] not in _bfs["estados_acessiveis"]

                # Apresentação do contraexemplo
                _contraexemplos.extend([
                    f"### Contraexemplo: N = {_N}, k = {_k}",
                    "",
                    "| Estado | Ação anterior | w | c | t |",
                    "|---|---|---|---|---|"
                ])

                for _i, _estado in enumerate(_traco):

                    if _i == 0:
                        _acao = "—"
                    else:
                        _possiveis = [
                            acao
                            for acao, seguinte in sucessores(
                                _traco[_i-1], _N
                            )
                            if seguinte == _estado
                        ]

                        assert _possiveis

                        _regra, _processo = _possiveis[0]
                        _acao = f"{_regra}({_processo})"

                    _w = tuple(map(int, _estado[:_N]))
                    _c = tuple(map(int, _estado[_N:2*_N]))
                    _t = tuple(map(int, _estado[2*_N:]))

                    _contraexemplos.append(
                        f"| X{_i} | {_acao} | {_w} | {_c} | {_t} |"
                    )

                _contraexemplos.extend([
                    "",
                    "O primeiro estado não é acessível, "
                    "de acordo com a BFS.",
                    ""
                ])

            _linhas.append(
                f"| {_N} | {_k} | {_base} | "
                f"{_passo} | {_conclusao} |"
            )

    mo.md("\n".join(
        _linhas
        + ["", "**Testes da k-indução: OK**", ""]
        + _contraexemplos
    ))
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

    # SFOTS auxiliar para testar um invariante válido.
    _b = Bool("b_teste")
    _bp = Bool("bp_teste")

    _S_aux = {
        "X": [_b],
        "Xp": [_bp],
        "I": Not(_b),
        "T": _bp == _b,
        "E": _b
    }

    # Sistema, candidato e resultados esperados.
    _testes = [
        (
            "False",
            _S, BoolVal(False),
            (sat, unsat, unsat)
        ),
        (
            "True",
            _S, BoolVal(True),
            (unsat, unsat, sat)
        ),
        (
            "¬E",
            _S, Not(_S["E"]),
            (unsat, sat, unsat)
        ),
        (
            "¬b (SFOTS auxiliar)",
            _S_aux, Not(_b),
            (unsat, unsat, unsat)
        )
    ]

    _linhas = [
        "| Candidato | Inicialização | Preservação | Exclusão do erro | Válido |",
        "|---|---|---|---|---|"
    ]

    for _nome, _sistema, _inv, _esperado in _testes:
        _resultado = e_invariante(_sistema, _inv)
        _condicoes = _resultado["condicoes"]

        _obtido = (
            _condicoes["inicializacao"],
            _condicoes["preservacao"],
            _condicoes["exclusao_erro"]
        )

        assert _obtido == _esperado, (
            f"{_nome}: esperado {_esperado}, obtido {_obtido}"
        )

        assert _resultado["valido"] == all(
            r == unsat for r in _esperado
        )

        _valido = "Sim" if _resultado["valido"] else "Não"

        _linhas.append(
            f"| {_nome} | {_obtido[0]} | {_obtido[1]} | "
            f"{_obtido[2]} | {_valido} |"
        )

    mo.md("\n".join(
        _linhas + ["", "**Testes da verificação de invariantes: OK**"]
    ))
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

    _linhas = [
        "| N | Variante | Inicialização | Transição | Erro | Domínio |",
        "|---|---|---|---|---|---|"
    ]

    for _N in (2, 3):
        for _regenera in (False, True):

            _S = anel(_N, regenera=_regenera)
            _cfa = para_cfa(_S)

            _Z = _cfa.X
            _Zp = _cfa.Xp

            _D = dominio_binario(_Z)
            _Dp = dominio_binario(_Zp)

            # Correspondência entre booleanos e inteiros.
            _L = And(*[
                b == (z == 1)
                for b, z in zip(_S["X"], _Z)
            ])

            _Lp = And(*[
                b == (z == 1)
                for b, z in zip(_S["Xp"], _Zp)
            ])

            _I_cfa = _cfa.ramos["system", "do"]
            _T_cfa = _cfa.ramos["do", "do"]
            _E_cfa = _cfa.ramos["do", "error"]

            _Ip = instanciar(
                _S["I"], _S["X"], _S["Xp"]
            )

            _caso = f"N={_N}, regenera={_regenera}"

            # Equivalência do estado inicial.
            verificar(
                And(
                    _Lp,
                    _I_cfa != And(_Dp, _Ip)
                ),
                unsat,
                f"{_caso}: tradução de I"
            )

            # Equivalência da relação de transição.
            verificar(
                And(
                    _L, _Lp,
                    _T_cfa != And(_D, _S["T"], _Dp)
                ),
                unsat,
                f"{_caso}: tradução de T"
            )

            # Equivalência do ramo de erro.
            _identidade = And(*[
                b == bp
                for b, bp in zip(_S["X"], _S["Xp"])
            ])

            verificar(
                And(
                    _L, _Lp,
                    _E_cfa != And(
                        _D, _S["E"], _identidade, _Dp
                    )
                ),
                unsat,
                f"{_caso}: tradução de E"
            )

            # Todos os ramos produzem estados binários.
            for _ramo, _tau in _cfa.ramos.items():
                verificar(
                    And(_tau, Not(_Dp)),
                    unsat,
                    f"{_caso}: domínio do ramo {_ramo}"
                )

            _variante = (
                "Regeneração" if _regenera else "Original"
            )

            _linhas.append(
                f"| {_N} | {_variante} | "
                "OK | OK | OK | OK |"
            )

    traducao_cfa_validada = True

    mo.md("\n".join(
        _linhas + ["", "**Testes da tradução: OK**"]
    ))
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

    # Predicado aritmético arbitrário para testar a conversão.
    _inv_int = _cfa.X[0] + _cfa.X[1] <= 1

    _inv_bool = invariante_para_bool(
        _S, _cfa, _inv_int
    )

    _esperado = Not(And(
        _S["w"][0],
        _S["w"][1]
    ))

    verificar(
        _inv_bool != _esperado,
        unsat,
        "Equivalência da conversão do invariante"
    )

    # Um predicado com uma variável adicional deve ser rejeitado.
    try:
        invariante_para_bool(
            _S,
            _cfa,
            _cfa.X[0] <= z3.Int("variavel_extra")
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Foi aceite uma variável adicional."
        )

    mo.md("**Testes da conversão de invariantes: OK**")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.2.3. Aplicação e resultados

    Aplicamos o PDR ao CFA obtido a partir do SFOTS,
    mantendo os parâmetros da implementação original:
    generalização e MBP ativos, até 10 níveis de frames
    e 300 obrigações de prova.

    O resultado `sat` indica a existência de um modelo
    das CHCs; `unsat` indica a existência de um caminho
    de erro; `unknown` é inconclusivo.

    Os invariantes são validados no CFA através de
    `e_modelo` e, após a conversão, no SFOTS original
    através de `e_invariante`.

    Registamos os tempos, frames e obrigações de prova,
    comparando os resultados com a referência da BFS.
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

        if resultado == "sat":
            # Verificar o modelo das CHCs.
            validacao_cfa = e_modelo(cfa, testemunha)

            # Converter e validar o invariante do local do.
            inv = invariante_para_bool(
                S, cfa, testemunha["do"]
            )

            validacao_sfots = e_invariante(S, inv)

            if validacao_cfa and validacao_sfots["valido"]:
                estado = "seguro"

        elif resultado == "unsat":
            caminho = testemunha
            caminho_concreto = concretiza(cfa, caminho)

            if caminho_concreto is not None:
                estado = "inseguro"

        return {
            "resultado": resultado,
            "estado": estado,
            "tempo": tempo,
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
def _(anel, bfs, mo, traducao_cfa_validada, verificar_pdr):
    # Código desenvolvido com apoio de LLM.

    assert traducao_cfa_validada

    resultados_pdr = {}

    _linhas = [
        "| N | PDR | Estado | BFS | Tempo (s) | Frames | Obrigações |",
        "|---|---|---|---|---|---|---|"
    ]

    _detalhes = []

    for _N in (2, 3):
        _S = anel(_N)

        _resultado = verificar_pdr(_S)
        _referencia = bfs(_N)

        resultados_pdr[_N] = _resultado

        _estado_bfs = (
            "seguro" if _referencia["seguro"] else "inseguro"
        )

        _linhas.append(
            f"| {_N} | {_resultado['resultado']} | "
            f"{_resultado['estado']} | {_estado_bfs} | "
            f"{_resultado['tempo']:.4f} | "
            f"{_resultado['frames']} | "
            f"{_resultado['obrigacoes']} |"
        )

        _detalhes.append(f"### Resultado para N = {_N}")

        if _resultado["resultado"] == "sat":
            _validacao = _resultado["validacao_sfots"]

            _detalhes.extend([
                "**Invariante convertido:**",
                "```",
                str(_resultado["invariante"]),
                "```",
                f"Validação do CFA: {_resultado['validacao_cfa']}",
                "",
                "| Condição | Resultado |",
                "|---|---|"
            ])

            for _nome, _valor in _validacao["condicoes"].items():
                _detalhes.append(
                    f"| {_nome} | {_valor} |"
                )

            assert _resultado["validacao_cfa"]
            assert _validacao["valido"]

        elif _resultado["resultado"] == "unsat":
            assert _resultado["caminho_concreto"] is not None

            _detalhes.append(
                "Caminho de erro: "
                + " → ".join(_resultado["caminho"])
            )

        else:
            _detalhes.append(
                "O PDR não concluiu a verificação "
                "dentro dos limites definidos."
            )

        # Comparar com a BFS quando existe uma conclusão.
        if _resultado["estado"] != "inconclusivo":
            assert _resultado["estado"] == _estado_bfs

            _detalhes.append(
                "\nResultado concordante com a BFS."
            )

        _detalhes.append("")

    mo.md("\n".join(
        _linhas + [""] + _detalhes
    ))
    return (resultados_pdr,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.2.4. Análise dos invariantes

    **Propriedades implicadas**

    Analisamos o significado do invariante convertido
    através de consultas de implicação lógica, identificando
    as propriedades naturais do protocolo que são
    satisfeitas pelos estados que representa.
    """)
    return


@app.cell
def _(
    And,
    Not,
    Or,
    Solver,
    anel,
    e_invariante,
    mo,
    resultados_pdr,
    sat,
    unsat,
    z3,
):
    # Código desenvolvido com apoio de LLM.

    _S = anel(2)
    _inv = resultados_pdr[2]["invariante"]

    assert _inv is not None
    assert e_invariante(_S, _inv)["valido"]

    _w = _S["w"]
    _c = _S["c"]
    _t = _S["t"]

    _propriedades = {
        "Existe pelo menos um testemunho":
            Or(*_t),

        "Existe no máximo um testemunho":
            Not(And(*_t)),

        "P0 em crítica possui testemunho":
            z3.Implies(_c[0], _t[0]),

        "P1 em crítica possui testemunho":
            z3.Implies(_c[1], _t[1]),

        "P0 não está à espera e em crítica":
            Not(And(_w[0], _c[0])),

        "P1 não está à espera e em crítica":
            Not(And(_w[1], _c[1])),

        "Exclusão mútua":
            Not(_S["E"])
    }

    _linhas = [
        "**Invariante original convertido:**",
        "```",
        str(_inv),
        "```",
        "",
        "| Propriedade | Consulta | Implicada pelo invariante |",
        "|---|---|---|"
    ]

    for _nome, _prop in _propriedades.items():
        _solver = Solver()
        _solver.add(_inv, Not(_prop))
        _resultado = _solver.check()

        if _resultado == unsat:
            _implicada = "Sim"
        elif _resultado == sat:
            _implicada = "Não"
        else:
            _implicada = "Inconclusivo"

        _linhas.append(
            f"| {_nome} | {_resultado} | {_implicada} |"
        )

    mo.md("\n".join(_linhas))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Remoção de redundâncias**

    Identificamos componentes conjuntivas redundantes
    através de consultas SMT. A remoção é aceite apenas
    quando preserva a equivalência lógica e a validade
    do invariante.

    Esta análise é posterior à execução do PDR e não
    modifica o certificado original utilizado na
    comparação experimental.
    """)
    return


@app.cell
def _(
    And,
    Not,
    Solver,
    anel,
    e_invariante,
    mo,
    resultados_pdr,
    unsat,
    verificar,
    z3,
):
    # Código desenvolvido com apoio de LLM.

    def remover_redundancias(inv):
        """Remove componentes conjuntivas logicamente redundantes."""

        def componentes(f):
            if z3.is_and(f):
                return [
                    lema
                    for filho in f.children()
                    for lema in componentes(filho)
                ]

            return [f]

        lemas = componentes(inv)
        n_inicial = len(lemas)
        removidos = []

        i = 0

        while i < len(lemas):
            restantes = lemas[:i] + lemas[i+1:]

            solver = Solver()
            solver.add(
                And(*restantes),
                Not(lemas[i])
            )

            if solver.check() == unsat:
                removidos.append(lemas.pop(i))
            else:
                i += 1

        return And(*lemas), removidos, n_inicial


    _S = anel(2)
    _inv = resultados_pdr[2]["invariante"]

    _inv_reduzido, _removidos, _n_inicial = remover_redundancias(_inv)

    # Confirmar a equivalência lógica.
    verificar(
        _inv != _inv_reduzido,
        unsat,
        "Equivalência do invariante reduzido"
    )

    # Confirmar novamente as três condições.
    assert e_invariante(_S, _inv_reduzido)["valido"]

    _linhas = [
        f"- Componentes iniciais: {_n_inicial}",
        f"- Componentes removidas: {len(_removidos)}",
        f"- Componentes restantes: {_n_inicial - len(_removidos)}",
        "",
        "**Componentes redundantes:**",
        "```",
        "\n".join(map(str, _removidos)) or "Nenhuma",
        "```",
        "",
        "**Invariante reduzido:**",
        "```",
        str(_inv_reduzido),
        "```",
        "",
        "**Equivalência e validade confirmadas.**"
    ]

    mo.md("\n".join(_linhas))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Discussão**

    A tradução para CFA permite aplicar a implementação
    original do PDR ao protocolo proposicional, mantendo
    a correspondência semântica entre as representações.

    A validação independente dos certificados permite
    confirmar as conclusões de segurança. A análise
    semântica e a remoção de redundâncias contribuem
    para interpretar os invariantes encontrados,
    sem interferir com o processo de descoberta.
    """)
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

    Eventuais quantificadores são eliminados antes da
    reutilização dos interpolantes. Os testes seguintes
    validam a relação inversa, a igualdade de vetores,
    as condições definidoras dos interpolantes e a
    normalização das fórmulas.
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

    # Equivalência da relação inversa nas duas variantes.
    for _N in (2, 3):
        for _regenera in (False, True):

            _S = anel(_N, regenera=_regenera)
            _B = transicao_inversa(_S)

            _Y0 = clone(_S, "Y0")
            _Y1 = clone(_S, "Y1")

            _T_Y = instanciar(
                _S["T"],
                _S["X"] + _S["Xp"],
                _Y0 + _Y1
            )

            verificar(
                And(
                    iguais(_S["X"], _Y1),
                    iguais(_S["Xp"], _Y0),
                    _B != _T_Y
                ),
                unsat,
                f"Relação inversa: N={_N}, regenera={_regenera}"
            )


    # Teste concreto de uma transição assimétrica.
    _S = anel(2)
    _B = transicao_inversa(_S)

    _antes = estado_teste(2, testemunho=[0])
    _depois = estado_teste(
        2, espera=[0], testemunho=[0]
    )

    _A = fixar_estado(_S["X"], _antes)
    _D = fixar_estado(_S["Xp"], _depois)

    _verificar_antes = fixar_estado(_S["Xp"], _antes)
    _verificar_depois = fixar_estado(_S["X"], _depois)

    # O pedido é permitido no sentido original.
    verificar(
        And(_A, _S["T"], _D),
        sat,
        "Pedido no sentido original"
    )

    # O pedido pode ser percorrido no sentido inverso.
    verificar(
        And(_verificar_depois, _B, _verificar_antes),
        sat,
        "Pedido no sentido inverso"
    )

    # O mesmo passo não pertence à relação original.
    verificar(
        And(
            _verificar_depois,
            _S["T"],
            _verificar_antes
        ),
        unsat,
        "Pedido invertido na relação original"
    )


    # Igualdade entre estados.
    verificar(
        And(
            _A,
            _verificar_antes,
            iguais(_S["X"], _S["Xp"])
        ),
        sat,
        "Estados iguais"
    )

    verificar(
        And(
            _A,
            _D,
            iguais(_S["X"], _S["Xp"])
        ),
        unsat,
        "Estados diferentes"
    )

    # Vetores de dimensão incompatível.
    try:
        iguais(_S["X"], _S["Xp"][:-1])
    except ValueError:
        pass
    else:
        raise AssertionError(
            "Foram aceites vetores de dimensões diferentes."
        )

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

    from unittest.mock import patch as _patch


    def testar_interpolante(A, B):
        """Valida as condições definidoras de um interpolante."""

        verificar(
            And(A, B),
            unsat,
            "Incompatibilidade das fórmulas"
        )

        resultado, C = interpolate(A, B)

        assert resultado == sat and C is not None, (
            f"Não foi obtido um interpolante: {resultado}"
        )

        verificar(
            And(A, Not(C)),
            unsat,
            "Interpolante: A implica C"
        )

        verificar(
            And(C, B),
            unsat,
            "Interpolante: C exclui B"
        )

        assert free_vars(C).issubset(
            free_vars(A) & free_vars(B)
        )

        assert not tem_quantificadores(C)

        return C


    _a = Bool("itp_teste_a")
    _b = Bool("itp_teste_b")
    _x = Bool("itp_teste_x")
    _y = Bool("itp_teste_y")
    _q = Bool("itp_teste_q")

    # --- INTERPOLAÇÃO ---

    # Uma variável partilhada.
    _C1 = testar_interpolante(
        And(_a, _x),
        And(Not(_a), _y)
    )

    verificar(
        _C1 != _a,
        unsat,
        "Interpolante equivalente a a"
    )

    # Duas variáveis partilhadas.
    _C2 = testar_interpolante(
        And(Or(_a, _b), _x),
        And(Not(_a), Not(_b), _y)
    )

    verificar(
        _C2 != Or(_a, _b),
        unsat,
        "Interpolante equivalente a a ou b"
    )


    # --- INTERPOLAÇÃO NO SFOTS ---

    _S = anel(2)
    _X0 = clone(_S, "X0")
    _Y0 = clone(_S, "Y0")

    _R0 = instanciar(
        _S["I"], _S["X"], _X0
    )

    _U0 = instanciar(
        _S["E"], _S["X"], _Y0
    )

    _C3 = testar_interpolante(
        And(_R0, iguais(_X0, _Y0)),
        _U0
    )


    # --- ELIMINAÇÃO DE QUANTIFICADORES ---

    _quantificado = z3.Exists(
        [_q],
        And(_q == _a, Or(_q, _b))
    )

    assert tem_quantificadores(_quantificado)

    _normalizado = normalizar_interpolante(_quantificado)

    assert _normalizado is not None
    assert not tem_quantificadores(_normalizado)

    assert free_vars(_normalizado).issubset({_a, _b})

    verificar(
        _normalizado != _quantificado,
        unsat,
        "Equivalência após eliminação de quantificadores"
    )

    verificar(
        _normalizado != Or(_a, _b),
        unsat,
        "Resultado esperado da normalização"
    )

    # Fórmula que já não contém quantificadores.
    _simples = normalizar_interpolante(Or(_a, _b))

    assert _simples is not None
    assert not tem_quantificadores(_simples)

    verificar(
        _simples != Or(_a, _b),
        unsat,
        "Normalização de fórmula proposicional"
    )


    # --- AUSÊNCIA DE VARIÁVEIS PARTILHADAS ---

    # A insatisfazível: interpolante equivalente a False.
    _C4 = testar_interpolante(
        And(_a, Not(_a)),
        _b
    )

    assert not free_vars(_C4)

    verificar(
        _C4,
        unsat,
        "Interpolante constante False"
    )

    # B insatisfazível: interpolante equivalente a True.
    _C5 = testar_interpolante(
        _a,
        And(_b, Not(_b))
    )

    assert not free_vars(_C5)

    verificar(
        Not(_C5),
        unsat,
        "Interpolante constante True"
    )

    # Fórmulas sem quaisquer variáveis livres.
    _C6 = testar_interpolante(
        z3.BoolVal(True),
        z3.BoolVal(False)
    )

    assert not free_vars(_C6)


    # --- RESULTADOS UNSAT E UNKNOWN ---

    # Não existe interpolante quando A e B são compatíveis.
    _resultado, _C = interpolate(_a, _a)

    assert _resultado == unsat
    assert _C is None

    # Simular uma resposta unknown do solver de CHCs.
    with _patch.object(z3, "SolverFor") as _solver_mock:

        _solver_mock.return_value.check.return_value = z3.unknown

        _resultado, _C = interpolate(_a, Not(_a))

        assert _resultado == z3.unknown
        assert _C is None

        _solver_mock.return_value.model.assert_not_called()


    mo.md(
        "**Testes da interpolação e normalização: OK**"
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
    z3,
):
    # Código desenvolvido com apoio de LLM.

    from unittest.mock import patch as _patch_majorante

    _a = Bool("maj_a")
    _b = Bool("maj_b")
    _ap = Bool("maj_ap")
    _bp = Bool("maj_bp")

    _S = {
        "X": [_a, _b],
        "Xp": [_ap, _bp],
        "I": And(Not(_a), Not(_b)),
        "T": And(_ap == _a, _bp),
        "E": _a
    }

    _Xn = clone(_S, "maj_X")
    _Ym = clone(_S, "maj_Y")

    _Um = instanciar(_S["E"], _S["X"], _Ym)
    _C = instanciar(_S["I"], _S["X"], _Ym)


    # --- OBTENÇÃO DE UM MAJORANTE ---

    _C_original = instanciar(_C, _Ym, _S["X"])

    verificar(
        And(
            _C_original,
            _S["T"],
            Not(instanciar(
                _C_original, _S["X"], _S["Xp"]
            ))
        ),
        sat,
        "Interpolante inicial não indutivo"
    )

    _r = procura_majorante(
        _S, _C, _Xn, _Ym, _Um
    )

    assert _r["estado"] == "sucesso"
    assert _r["majorante"] is not None

    _M = _r["majorante"]

    _M_original = instanciar(
        _M, _Xn, _S["X"]
    )

    # Confirmar que M é indutivo.
    assert e_invariante(_S, _M_original)["valido"]

    # Confirmar que M contém o interpolante inicial.
    verificar(
        And(
            instanciar(_C, _Ym, _Xn),
            Not(_M)
        ),
        unsat,
        "Inclusão do interpolante original"
    )

    # Confirmar a separação relativamente a Um.
    verificar(
        And(
            instanciar(_M, _Xn, _Ym),
            _Um
        ),
        unsat,
        "Separação do majorante e Um"
    )

    # Confirmar o majorante esperado.
    verificar(
        _M_original != Not(_a),
        unsat,
        "Majorante equivalente a não a"
    )

    assert _r["iteracoes"] == 2


    # --- INSUCESSO DA PROCURA ---

    _S_falha = {
        **_S,
        "T": And(
            _ap == Or(_a, _b),
            _bp == _b
        )
    }

    _C_falha = Not(_Ym[0])

    _r_falha = procura_majorante(
        _S_falha, _C_falha, _Xn, _Ym, _Um
    )

    assert _r_falha["estado"] == "falha"
    assert _r_falha["motivo"] == "intersecao"
    assert _r_falha["majorante"] is None

    # O sistema auxiliar continua seguro.
    assert e_invariante(
        _S_falha, _S_falha["I"]
    )["valido"]


    # --- LIMITE DE ITERAÇÕES ---

    _r_limite = procura_majorante(
        _S, _C, _Xn, _Ym, _Um,
        max_iter=1
    )

    assert _r_limite["estado"] == "unknown"
    assert _r_limite["motivo"] == "limite"
    assert _r_limite["iteracoes"] == 1
    assert _r_limite["majorante"] is None


    # --- CONSULTA INCONCLUSIVA ---

    with _patch_majorante.object(z3, "Solver") as _mock:

        _mock.return_value.check.return_value = z3.unknown

        _r_unknown = procura_majorante(
            _S, _C, _Xn, _Ym, _Um
        )

        assert _r_unknown["estado"] == "unknown"
        assert _r_unknown["motivo"] == "consulta_inconclusiva"
        assert _r_unknown["majorante"] is None


    # --- INTERPOLAÇÃO INCONCLUSIVA ---

    with _patch_majorante.object(z3, "SolverFor") as _mock:

        _mock.return_value.check.return_value = z3.unknown

        _r_unknown = procura_majorante(
            _S, _C, _Xn, _Ym, _Um
        )

        assert _r_unknown["estado"] == "unknown"
        assert _r_unknown["motivo"] == "interpolacao_inconclusiva"
        assert _r_unknown["majorante"] is None


    # --- TESTE DE INCLUSÃO INCONCLUSIVO ---

    with _patch_majorante.object(z3, "Solver") as _mock:

        _mock.return_value.check.side_effect = [
            unsat, z3.unknown
        ]

        _r_unknown = procura_majorante(
            _S, _C, _Xn, _Ym, _Um
        )

        assert _r_unknown["estado"] == "unknown"
        assert _r_unknown["motivo"] == "inclusao_inconclusiva"
        assert _r_unknown["majorante"] is None


    mo.md("**Testes da procura do majorante: OK**")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.3.3. Algoritmo principal

    Implementamos o algoritmo de model-checking apresentado
    na página 21 da primeira parte do Capítulo 4.

    Começamos com n = m = 0 e construímos progressivamente:

    $$R_0=I(X_0)$$

    $$U_0=E(Y_0)$$

    Em cada iteração, verificamos:

    $$Q_{n,m}=R_n\land(X_n=Y_m)\land U_m$$

    Se Q for satisfazível, existe um traço de erro e o algoritmo
    termina com unsafe.

    Caso contrário, calculamos um interpolante C para o par
    $(R_n\land(X_n=Y_m),U_m)$ e verificamos se C é preservado
    pela relação de transição.

    Se C não for indutivo, recorremos à procura do majorante.

    Quando essa procura falha ou atinge o seu limite local,
    incrementamos alternadamente n e m, começando por n:

    $$(0,0),(1,0),(1,1),(2,1),(2,2),\ldots$$

    As fórmulas são atualizadas através de:

    $$R_{n+1}=R_n\land T(X_n,X_{n+1})$$

    $$U_{m+1}=U_m\land B(Y_m,Y_{m+1})$$

    Utilizamos inicialmente um limite de 20 para n+m e de
    20 iterações por tentativa de procura do majorante.

    O interpolante ou majorante indutivo encontrado é convertido
    para as variáveis originais do SFOTS e validado através
    da função e_invariante.

    Apenas devolvemos safe quando as três condições de um
    invariante indutivo de segurança são satisfeitas.

    Uma resposta inconclusiva do solver ou o esgotamento do
    limite exterior produz o resultado unknown.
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
    ### 3.3.4. Resultados e análise dos invariantes

    Aplicamos o algoritmo de interpolantes e invariantes
    (ITP) ao protocolo original para $N=2$ e $N=3$.

    Registamos o resultado, os tempos, os pares analisados,
    as iterações do majorante e as interpolações realizadas.

    Os certificados obtidos são validados independentemente
    e os resultados são comparados com a BFS.
    """)
    return


@app.cell
def _(anel, bfs, e_invariante, itp_mc, mo):
    # Código desenvolvido com apoio de LLM.

    resultados_itp = {}

    _linhas = [
        "| N | Resultado | BFS | Tempo (s) | (n,m) | "
        "Pares | Iter. majorante | Interpolações |",

        "|---|---|---|---|---|---|---|---|"
    ]

    _detalhes = []

    for _N in (2, 3):

        _S = anel(_N)

        _r = itp_mc(
            _S,
            max_soma=20,
            max_iter_majorante=20
        )

        resultados_itp[_N] = _r

        _ref = bfs(_N)

        _estado_bfs = (
            "seguro" if _ref["seguro"] else "inseguro"
        )

        _linhas.append(
            f"| {_N} | {_r['resultado']} | "
            f"{_estado_bfs} | {_r['tempo']:.4f} | "
            f"({_r['n']},{_r['m']}) | {_r['pares']} | "
            f"{_r['iteracoes_majorante']} | "
            f"{_r['interpolacoes']} |"
        )

        _detalhes.extend([
            f"### Resultado para N = {_N}",
            "",
            f"- Resultado: `{_r['resultado']}`",
            f"- Par final: ({_r['n']}, {_r['m']})",
            f"- Limites locais atingidos: {_r['limites_majorante']}"
        ])

        if _r["resultado"] == "safe":

            assert _ref["seguro"]
            assert _r["invariante"] is not None
            assert _r["validacao"]["valido"]

            # Confirmar independentemente o invariante.
            assert e_invariante(
                _S, _r["invariante"]
            )["valido"]

            _detalhes.extend([
                f"- Origem: {_r['origem']}",
                "- Resultado concordante com a BFS.",
                "",
                "**Invariante obtido:**",
                "```",
                str(_r["invariante"]),
                "```"
            ])

        elif _r["resultado"] == "unsafe":

            assert not _ref["seguro"]

            _detalhes.append(
                f"- Comprimento do traço de erro: "
                f"{_r['n'] + _r['m']}"
            )

        else:

            assert _r["invariante"] is None

            _detalhes.append(
                f"- Motivo: `{_r['motivo']}`"
            )

            if _r["candidato"] is not None:

                _detalhes.extend([
                    f"- Origem: {_r['origem']}",
                    "",
                    "**Candidato não validado:**",
                    "```",
                    str(_r["candidato"]),
                    "```"
                ])

        if _r["validacao"] is not None:

            _detalhes.extend([
                "",
                "| Condição | Resultado |",
                "|---|---|"
            ])

            for _nome, _valor in _r["validacao"]["condicoes"].items():

                _detalhes.append(
                    f"| {_nome} | {_valor} |"
                )

        _detalhes.append("")

    mo.md("\n".join(
        _linhas + [""] + _detalhes
    ))
    return (resultados_itp,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Precisão e redundâncias**

    Comparamos os estados representados pelos invariantes
    com os estados acessíveis obtidos pela BFS, distinguindo
    caracterizações exatas de aproximações superiores.

    Analisamos também as componentes disjuntivas redundantes
    dos invariantes, verificando a equivalência lógica e a
    validade dos predicados reduzidos.

    Os invariantes originais permanecem preservados.
    """)
    return


@app.cell
def _(Not, Or, extrair_traco, fixar_estado, free_vars, sat, unsat, z3):
    # Código desenvolvido com apoio de LLM.

    def componentes_disjuntivas(f):
        """Extrai as componentes da disjunção exterior."""

        if z3.is_or(f):
            return [
                componente
                for filho in f.children()
                for componente in componentes_disjuntivas(filho)
            ]

        return [f]


    def remover_redundancias_disjuntivas(inv):
        """Remove componentes disjuntivas logicamente redundantes."""

        componentes = componentes_disjuntivas(inv)
        removidas = []

        i = 0

        while i < len(componentes):

            restantes = componentes[:i] + componentes[i+1:]

            solver = z3.Solver()
            solver.add(
                componentes[i],
                Not(Or(*restantes))
            )

            r = solver.check()

            if r == unsat:
                removidas.append(componentes.pop(i))

            elif r == sat:
                i += 1

            else:
                raise RuntimeError(
                    "Teste de redundância inconclusivo."
                )

        return z3.simplify(Or(*componentes)), removidas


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

    return (
        componentes_disjuntivas,
        estados_invariante,
        remover_redundancias_disjuntivas,
    )


@app.cell
def _(
    anel,
    bfs,
    componentes_disjuntivas,
    e_invariante,
    estados_invariante,
    mo,
    remover_redundancias_disjuntivas,
    resultados_itp,
    unsat,
    verificar,
):
    # Código desenvolvido com apoio de LLM.

    invariantes_itp_reduzidos = {}

    _linhas_estados = [
        "| N | Estados BFS | Estados do invariante | "
        "Adicionais | Em falta | Exato |",
        "|---|---|---|---|---|---|"
    ]

    _linhas_estrutura = [
        "| N | Disjuntos iniciais | Redundantes removidos | "
        "Disjuntos finais | Equivalência |",
        "|---|---|---|---|---|"
    ]

    for _N in (2, 3):

        _S = anel(_N)
        _r = resultados_itp[_N]

        assert _r["resultado"] == "safe"

        _inv = _r["invariante"]

        # Confirmar a validade do invariante original.
        assert e_invariante(_S, _inv)["valido"]

        # --- COMPARAÇÃO COM A BFS ---

        _R = bfs(_N)["estados_acessiveis"]
        _J = estados_invariante(_S, _inv)

        _adicionais = _J - _R
        _em_falta = _R - _J

        # Um invariante válido contém todos os estados acessíveis.
        assert not _em_falta

        _exato = _J == _R

        _linhas_estados.append(
            f"| {_N} | {len(_R)} | {len(_J)} | "
            f"{len(_adicionais)} | {len(_em_falta)} | "
            f"{'Sim' if _exato else 'Não'} |"
        )

        # --- ANÁLISE DE REDUNDÂNCIAS ---

        _n_inicial = len(componentes_disjuntivas(_inv))

        _reduzido, _removidas = (
            remover_redundancias_disjuntivas(_inv)
        )

        # Confirmar equivalência lógica.
        verificar(
            _inv != _reduzido,
            unsat,
            f"N={_N}: equivalência do invariante reduzido"
        )

        # Confirmar novamente as três condições.
        assert e_invariante(_S, _reduzido)["valido"]

        invariantes_itp_reduzidos[_N] = _reduzido

        _n_final = len(
            componentes_disjuntivas(_reduzido)
        )

        _linhas_estrutura.append(
            f"| {_N} | {_n_inicial} | {len(_removidas)} | "
            f"{_n_final} | OK |"
        )


    mo.md("\n".join(
        ["**Comparação com os estados acessíveis da BFS**", ""]
        + _linhas_estados
        + ["", "**Análise da estrutura dos invariantes**", ""]
        + _linhas_estrutura
        + ["", "**Equivalência e validade confirmadas.**"]
    ))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Discussão**

    A procura de interpolantes e majorantes permite
    encontrar certificados indutivos de segurança.

    A atualização disjuntiva do majorante pode produzir
    fórmulas com componentes redundantes, cuja remoção
    posterior permite obter representações equivalentes.

    A análise dos estados representados complementa a
    validação dos certificados, permitindo avaliar a
    sua precisão relativamente ao conjunto dos estados
    acessíveis.
    """)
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
def _(anel, bfs, itp_mc, mo, validar_contraexemplo_pdr, verificar_pdr):
    # Código desenvolvido com apoio de LLM.

    resultados_pdr_reg = {}
    resultados_itp_reg = {}

    _linhas_pdr = [
        "| N | Resultado | Tempo (s) | Frames | Obrigações | "
        "Concretização | Comp. real | BFS |",
        "|---|---|---|---|---|---|---|---|"
    ]

    _linhas_itp = [
        "| N | Resultado | Tempo (s) | (n,m) | Pares | "
        "Iter. majorante | Interpolações | Comp. | BFS |",
        "|---|---|---|---|---|---|---|---|---|"
    ]

    _diagnosticos = []

    for _N in (2, 3):

        _S = anel(_N, regenera=True)

        # --- EXECUÇÃO DOS ALGORITMOS ---

        _pdr = verificar_pdr(
            _S,
            max_N=10,
            max_passos=300
        )

        _itp = itp_mc(
            _S,
            max_soma=20,
            max_iter_majorante=20
        )

        resultados_pdr_reg[_N] = _pdr
        resultados_itp_reg[_N] = _itp

        # Referência independente, utilizada após as execuções.
        _ref = bfs(_N, regenera=True)

        assert not _ref["seguro"]
        assert _ref["traco"] is not None

        _minimo = len(_ref["traco"]["acoes"])

        # --- VALIDAÇÃO DO PDR ---

        _comp_pdr = None
        _concretizacao = "—"
        _acordo_pdr = "Não confirmado"

        if _pdr["resultado"] == "unsat":

            try:
                _comp_pdr = validar_contraexemplo_pdr(
                    _S,
                    _pdr["caminho"],
                    _pdr["caminho_concreto"]
                )

                assert _comp_pdr >= _minimo

                _concretizacao = "OK"
                _acordo_pdr = "OK"

            except AssertionError as _erro:
                _concretizacao = "Falhou"

                _diagnosticos.append(
                    f"- PDR, N={_N}: falha de validação: {_erro}"
                )

        elif _pdr["resultado"] == "unknown":

            _diagnosticos.append(
                f"- PDR, N={_N}: resultado inconclusivo."
            )

        else:

            _acordo_pdr = "Divergência"

            _diagnosticos.append(
                f"- PDR, N={_N}: resultado incompatível com a BFS."
            )

        _pdr["comprimento_protocolo"] = _comp_pdr
        _pdr["validacao_contraexemplo"] = _concretizacao

        # --- VALIDAÇÃO DO ITP ---

        _comp_itp = None
        _acordo_itp = "Não confirmado"

        if _itp["resultado"] == "unsafe":

            _comp_itp = _itp["n"] + _itp["m"]

            if _comp_itp == _minimo:
                _acordo_itp = "OK"
            else:
                _acordo_itp = "Divergência"

                _diagnosticos.append(
                    f"- ITP, N={_N}: comprimento {_comp_itp}, "
                    f"mas a BFS encontrou {_minimo}."
                )

        elif _itp["resultado"] == "unknown":

            _diagnosticos.append(
                f"- ITP, N={_N}: resultado inconclusivo "
                f"({_itp['motivo']})."
            )

        else:

            _acordo_itp = "Divergência"

            _diagnosticos.append(
                f"- ITP, N={_N}: resultado incompatível com a BFS."
            )

        # --- APRESENTAÇÃO DOS RESULTADOS ---

        _linhas_pdr.append(
            f"| {_N} | {_pdr['resultado']} | "
            f"{_pdr['tempo']:.4f} | {_pdr['frames']} | "
            f"{_pdr['obrigacoes']} | {_concretizacao} | "
            f"{_comp_pdr if _comp_pdr is not None else '—'} | "
            f"{_acordo_pdr} |"
        )

        _linhas_itp.append(
            f"| {_N} | {_itp['resultado']} | "
            f"{_itp['tempo']:.4f} | "
            f"({_itp['n']},{_itp['m']}) | {_itp['pares']} | "
            f"{_itp['iteracoes_majorante']} | "
            f"{_itp['interpolacoes']} | "
            f"{_comp_itp if _comp_itp is not None else '—'} | "
            f"{_acordo_itp} |"
        )

    mo.md("\n".join(
        ["### Resultados do PDR", ""]
        + _linhas_pdr
        + ["", "### Resultados dos interpolantes e invariantes", ""]
        + _linhas_itp
        + ["", "### Validação"]
        + (
            _diagnosticos
            if _diagnosticos
            else ["**Todas as validações passaram corretamente.**"]
        )
    ))
    return resultados_itp_reg, resultados_pdr_reg


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4.2. Bounded Model Checking (BMC)

    Pretendemos encontrar o traço de erro mais curto com
    comprimento inferior ou igual a $K$.

    Para cada comprimento $k$, construímos:

    $$
    \Phi_k=
    I(X_0)\land
    \bigwedge_{i=0}^{k-1}T(X_i,X_{i+1})
    \land E(X_k)
    $$

    As consultas são realizadas por ordem crescente de
    $k$, desde zero até $K$, inclusive.

    O primeiro resultado satisfazível determina um traço
    de comprimento mínimo, uma vez que todos os
    comprimentos inferiores foram considerados
    insatisfazíveis.

    Reutilizamos as funções auxiliares da k-indução.
    As ações são identificadas através das fórmulas
    individuais das regras do SFOTS.

    A função `bmc` devolve os estados e as ações do traço
    ou `None` quando todas as consultas são insatisfazíveis.

    Uma resposta `unknown` produz uma exceção, pois não
    permite garantir a ausência ou a minimalidade de
    um traço de erro.

    A ausência de um traço até $K$ não constitui,
    por si só, uma demonstração de segurança global.
    """)
    return


@app.cell
def _(
    erro_no_passo,
    extrair_traco,
    fixar_estado,
    predicados_traco,
    sat,
    unsat,
    z3,
):
    # Código desenvolvido com apoio de LLM.
    # Base: Capítulo 3, 2.ª parte — Bounded Model Checking.


    def identificar_acao(S, antes, depois):
        """Identifica uma ação compatível com a transição."""

        A = fixar_estado(S["X"], antes)
        D = fixar_estado(S["Xp"], depois)

        # Ordem determinística das regras e dos processos.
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

        raise ValueError(
            "Nenhuma regra permite a transição indicada."
        )


    def bmc(S, K):
        """Devolve o traço de erro mais curto até K transições."""

        if type(K) is not int or K < 0:
            raise ValueError(
                "K deve ser um inteiro não negativo."
            )

        X, I, T, E = predicados_traco(S, K)

        for k in range(K + 1):

            solver = z3.Solver()
            solver.add(erro_no_passo(I, T, E, k))

            r = solver.check()

            if r == sat:

                estados = extrair_traco(
                    solver.model(), X[:k + 1]
                )

                acoes = [
                    identificar_acao(S, antes, depois)
                    for antes, depois in zip(
                        estados, estados[1:]
                    )
                ]

                return {
                    "estados": estados,
                    "acoes": acoes
                }

            if r != unsat:
                raise RuntimeError(
                    f"BMC inconclusivo para k={k}."
                )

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
            And(
                S["I"],
                fixar_estado(S["X"], estados[0])
            ),
            sat,
            "BMC: estado inicial"
        )

        # Transições e ações.
        for i, acao in enumerate(acoes):

            A = fixar_estado(S["X"], estados[i])
            D = fixar_estado(S["Xp"], estados[i + 1])

            verificar(
                And(A, S["T"], D),
                sat,
                f"BMC: transição {i + 1}"
            )

            assert acao in S["regras"], (
                f"Ação inexistente: {acao}"
            )

            verificar(
                And(A, S["regras"][acao], D),
                sat,
                f"BMC: ação {i + 1}"
            )

        # Estado de erro.
        verificar(
            And(
                S["E"],
                fixar_estado(S["X"], estados[-1])
            ),
            sat,
            "BMC: estado final de erro"
        )

        return True


    def apresentar_traco(S, traco):
        """Constrói uma tabela Markdown do traço de erro."""

        N = S["N"]

        linhas = [
            "| Passo | Ação | "
            + " | ".join(f"P{i}" for i in range(N))
            + " |",

            "|" + "---|" * (N + 2)
        ]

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

                processos.append(
                    f"{situacao}; t={int(t[i])}"
                )

            linhas.append(
                f"| {k} | {acao} | "
                + " | ".join(processos)
                + " |"
            )

        return "\n".join(linhas)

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
    bfs,
    bmc,
    mo,
    unsat,
    validar_traco,
    z3,
):
    # Código desenvolvido com apoio de LLM.

    from unittest.mock import patch as _patch_bmc

    resultados_bmc = {}

    _linhas = [
        "| N | Variante | K | Resultado | Comprimento | "
        "Validação | BFS |",
        "|---|---|---|---|---|---|---|"
    ]

    _tracos = []

    # --- TESTES DO PROTOCOLO ---

    for _N in (2, 3):

        for _regenera in (False, True):

            _S = anel(_N, regenera=_regenera)

            _ref = bfs(_N, regenera=_regenera)

            _minimo = (
                None if _ref["seguro"]
                else len(_ref["traco"]["acoes"])
            )

            _limites = (4, 5, 10) if _regenera else (10,)

            for _K in _limites:

                _traco = bmc(_S, _K)

                resultados_bmc[_N, _regenera, _K] = _traco

                # A BFS é utilizada apenas como referência.
                _esperado = (
                    _minimo is not None
                    and _minimo <= _K
                )

                assert (_traco is not None) == _esperado, (
                    f"Divergência: N={_N}, "
                    f"regenera={_regenera}, K={_K}"
                )

                if _traco is not None:

                    # Validação independente.
                    assert validar_traco(_S, _traco)

                    _comprimento = len(_traco["acoes"])

                    # Confirmar a minimalidade.
                    assert _comprimento <= _K
                    assert _comprimento == _minimo

                    _resultado = "Traço de erro"
                    _validacao = "OK"

                    # Apresentar apenas um traço por N.
                    if _regenera and _K == 10:

                        _tracos.extend([
                            f"### Traço de erro para N = {_N}",
                            "",
                            apresentar_traco(_S, _traco),
                            ""
                        ])

                else:

                    _comprimento = "—"
                    _resultado = "None"
                    _validacao = "—"

                _variante = (
                    "Regeneração"
                    if _regenera else "Original"
                )

                _linhas.append(
                    f"| {_N} | {_variante} | {_K} | "
                    f"{_resultado} | {_comprimento} | "
                    f"{_validacao} | OK |"
                )


    # --- TESTE AUXILIAR: K = 0 ---

    _b = Bool("bmc_teste_b")
    _bp = Bool("bmc_teste_bp")

    _S_zero = {
        "X": [_b],
        "Xp": [_bp],
        "I": _b,
        "T": _bp == _b,
        "E": _b,
        "regras": {
            ("identidade", 0): _bp == _b
        }
    }

    _traco_zero = bmc(_S_zero, 0)

    assert _traco_zero is not None
    assert len(_traco_zero["estados"]) == 1
    assert len(_traco_zero["acoes"]) == 0
    assert validar_traco(_S_zero, _traco_zero)

    # Estado inicial que não satisfaz E.
    _S_zero_seguro = {
        **_S_zero,
        "E": Not(_b)
    }

    assert bmc(_S_zero_seguro, 0) is None


    # --- TESTE AUXILIAR: UNKNOWN ---

    with _patch_bmc.object(z3, "Solver") as _mock:

        _mock.return_value.check.side_effect = [
            unsat,
            z3.unknown
        ]

        try:
            bmc(anel(2, regenera=True), 10)

        except RuntimeError as _erro:

            assert "k=1" in str(_erro)

        else:
            raise AssertionError(
                "O BMC não tratou a resposta unknown."
            )

        # A procura deve parar imediatamente após unknown.
        assert _mock.return_value.check.call_count == 2

        _mock.return_value.model.assert_not_called()


    mo.md("\n".join(
        ["### Resultados dos testes do BMC", ""]
        + _linhas
        + ["", "**Testes auxiliares K=0 e unknown: OK**", ""]
        + _tracos
        + ["**Todas as validações passaram corretamente.**"]
    ))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4.4. Discussão dos resultados

    A regra de regeneração permite criar testemunhos
    adicionais sem garantir a inexistência de outros
    testemunhos no sistema, comprometendo a exclusão mútua.

    O PDR e o ITP detetaram a insegurança da variante
    para $N=2$ e $N=3$. Os caminhos concretizados pelo
    PDR foram validados sobre o SFOTS proposicional.

    O BMC permitiu obter traços de erro de comprimento
    mínimo, cuja validade e minimalidade foram confirmadas
    através das consultas SMT e da comparação com a BFS.

    Os testes com diferentes limites evidenciam que
    a inexistência de um traço de erro até determinado
    comprimento não demonstra a segurança global do sistema.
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
def _(anel, bfs, e_invariante, free_vars, mo, verificar_spacer):
    # Código desenvolvido com apoio de LLM.

    resultados_spacer = {}

    _linhas = [
        "| N | Variante | Solver | Estado | Tempo (s) | "
        "Invariante | BFS |",
        "|---|---|---|---|---|---|---|"
    ]

    _diagnosticos = []

    for _N in (2, 3):

        for _regenera in (False, True):

            _S = anel(_N, regenera=_regenera)

            _r = verificar_spacer(
                _S,
                timeout_ms=120_000
            )

            resultados_spacer[_N, _regenera] = _r

            # Referência independente.
            _ref = bfs(_N, regenera=_regenera)

            _esperado = (
                "safe" if _ref["seguro"] else "unsafe"
            )

            _validacao = "—"
            _acordo = "Não confirmado"

            if _r["estado"] == "safe":

                assert _r["resultado"] == "sat"
                assert _r["invariante"] is not None

                assert free_vars(
                    _r["invariante"]
                ).issubset(set(_S["X"]))

                assert e_invariante(
                    _S, _r["invariante"]
                )["valido"]

                _validacao = "OK"

            else:
                assert _r["invariante"] is None

            if _r["estado"] == "unsafe":
                assert _r["resultado"] == "unsat"

            if _r["estado"] == "unknown":

                _diagnosticos.append(
                    f"- N={_N}, regenera={_regenera}: "
                    f"{_r['motivo']}"
                )

                if _r["validacao"] is not None:
                    _diagnosticos.append(
                        f"  - Condições: "
                        f"{_r['validacao']['condicoes']}"
                    )

            elif _r["estado"] == _esperado:
                _acordo = "OK"

            else:
                _acordo = "Divergência"

                _diagnosticos.append(
                    f"- N={_N}, regenera={_regenera}: "
                    "resultado incompatível com a BFS."
                )

            _variante = (
                "Regeneração" if _regenera else "Original"
            )

            _linhas.append(
                f"| {_N} | {_variante} | "
                f"{_r['resultado']} | {_r['estado']} | "
                f"{_r['tempo']:.4f} | {_validacao} | "
                f"{_acordo} |"
            )


    mo.md("\n".join(
        ["### Resultados do Spacer", ""]
        + _linhas
        + ["", "### Validação"]
        + (
            _diagnosticos
            if _diagnosticos
            else ["**Todas as validações passaram corretamente.**"]
        )
    ))
    return (resultados_spacer,)


@app.cell
def _(mo, resultados_spacer, z3):
    # Código desenvolvido com apoio de LLM.

    _casos = [
        (2, False),
        (2, True),
        (3, False),
        (3, True)
    ]

    _chaves = sorted({
        _chave
        for _r in resultados_spacer.values()
        for _chave in _r["estatisticas"]
    })

    _cabecalho = [
        "| Estatística | N=2 Original | N=2 Reg. | "
        "N=3 Original | N=3 Reg. |",
        "|---|---|---|---|---|"
    ]

    _linhas_principais = _cabecalho.copy()
    _linhas_completas = _cabecalho.copy()

    _principais = [
        "SPACER max query lvl",
        "SPACER num queries"
    ]

    for _chave in _principais:

        _valores = [
            resultados_spacer[_caso]["estatisticas"].get(
                _chave, "N/D"
            )
            for _caso in _casos
        ]

        _linhas_principais.append(
            f"| {_chave} | "
            + " | ".join(map(str, _valores))
            + " |"
        )

    for _chave in _chaves:

        _valores = [
            resultados_spacer[_caso]["estatisticas"].get(
                _chave, "N/D"
            )
            for _caso in _casos
        ]

        _linhas_completas.append(
            f"| {_chave} | "
            + " | ".join(map(str, _valores))
            + " |"
        )


    mo.vstack([
        mo.md(
            f"### Estatísticas do Spacer\n\n"
            f"Versão do Z3: `{z3.get_version_string()}`\n\n"
            "**Indicadores propostos para a comparação:**"
        ),

        mo.md("\n".join(_linhas_principais)),

        mo.accordion({
            "Todas as estatísticas disponibilizadas pelo solver":
                mo.md("\n".join(_linhas_completas))
        }),

        mo.md(
            "N/D indica que a estatística não foi disponibilizada "
            "nessa execução."
        )
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5.2. Metodologia experimental

    Comparamos o PDR, o algoritmo de interpolantes e invariantes
    (ITP) e o Spacer para valores crescentes de N, considerando
    o protocolo original e a variante com regeneração.

    Utilizamos uma execução por configuração, mantendo os
    parâmetros definidos nas secções anteriores.

    O tempo experimental é medido externamente à função de
    verificação, incluindo a preparação específica de cada
    algoritmo, a resolução e a obtenção do certificado.

    Excluímos a construção comum do SFOTS, a BFS, as validações
    experimentais adicionais e a apresentação dos resultados.

    Preservamos também os tempos internos dos algoritmos.

    Os indicadores principais de progresso são:

    - PDR: nível dos frames.
    - ITP: número de pares (n,m) analisados.
    - Spacer: SPACER max query lvl.

    Estes indicadores têm significados distintos e não
    representam unidades de trabalho diretamente equivalentes.

    A dimensão dos invariantes é medida pelo número de nós
    da árvore sintática, contando todas as ocorrências
    das subexpressões.

    Preservamos os invariantes originais devolvidos pelos
    algoritmos, sem aplicar a redução posterior de redundâncias.

    Validamos independentemente os invariantes e os caminhos
    de erro concretizados pelo PDR. Para N = 2 e N = 3,
    utilizamos também a BFS como referência independente.

    O crescimento das instâncias termina quando um algoritmo
    não consegue concluir, ultrapassa o limiar temporal ou
    apresenta uma falha de validação.

    Sempre que não exista uma divergência ou falha de validação,
    concluímos as experiências do N atual antes de interromper
    o crescimento.

    O timeout do Spacer limita a consulta de Horn. Para o PDR
    e o ITP, o limiar temporal é avaliado após a execução e
    não constitui um mecanismo de interrupção.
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
        "repeticoes": 1,
        "pdr": {
            "max_N": 10,
            "max_passos": 300
        },
        "itp": {
            "max_soma": 20,
            "max_iter_majorante": 20
        },
        "spacer": {
            "timeout_ms": 120_000
        }
    }

    ambiente_experimental = {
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

    mo.md("\n".join(
        ["### Ambiente experimental", ""]
        + [
            f"- **{_nome}:** {_valor}"
            for _nome, _valor in ambiente_experimental.items()
        ]
        + [
            "",
            "### Configuração experimental",
            "",
            f"- N: {config_experimental['N_min']} "
            f"a {config_experimental['N_max']}",
            "- PDR: generalização e MBP ativos.",
            f"- PDR: {config_experimental['pdr']}",
            f"- ITP: {config_experimental['itp']}",
            f"- Spacer: {config_experimental['spacer']}",
            f"- Limiar temporal: "
            f"{config_experimental['limiar_tempo']} s.",
            "- Uma execução por configuração, sequencialmente."
        ]
    ))
    return (config_experimental,)


@app.cell
def _():
    # Código desenvolvido com apoio de LLM.


    def dimensao_invariante(inv):
        """Conta todas as ocorrências de nós da árvore sintática."""

        if inv is None:
            return None

        return 1 + sum(
            dimensao_invariante(filho)
            for filho in inv.children()
        )


    def indicadores_experimentais(algoritmo, r):
        """Recolhe os indicadores específicos de cada algoritmo."""

        if algoritmo == "PDR":
            return {
                "nome_principal": "Frames",
                "principal": r["frames"],
                "complementares": {
                    "obrigacoes": r["obrigacoes"]
                }
            }

        if algoritmo == "ITP":
            return {
                "nome_principal": "Pares",
                "principal": r["pares"],
                "complementares": {
                    "par_final": (r["n"], r["m"]),
                    "iteracoes_majorante": r["iteracoes_majorante"],
                    "interpolacoes": r["interpolacoes"],
                    "limites_majorante": r["limites_majorante"]
                }
            }

        if algoritmo == "Spacer":

            stats = r["estatisticas"]

            return {
                "nome_principal": "Max query lvl",
                "principal": stats.get("SPACER max query lvl"),
                "complementares": {
                    "num_queries": stats.get("SPACER num queries")
                }
            }

        raise ValueError(f"Algoritmo desconhecido: {algoritmo}")

    return dimensao_invariante, indicadores_experimentais


@app.cell
def _(
    dimensao_invariante,
    e_invariante,
    free_vars,
    indicadores_experimentais,
    itp_mc,
    perf_counter,
    validar_contraexemplo_pdr,
    verificar_pdr,
    verificar_spacer,
    z3,
):
    # Código desenvolvido com apoio de LLM.


    def validar_resultado_experimental(S, algoritmo, r):
        """Normaliza o resultado e valida os certificados."""

        if algoritmo in ("PDR", "Spacer"):
            estado = {
                "sat": "safe",
                "unsat": "unsafe",
                "unknown": "unknown"
            }[r["resultado"]]

        elif algoritmo == "ITP":
            estado = r["resultado"]

        else:
            raise ValueError(f"Algoritmo desconhecido: {algoritmo}")

        resultado = {
            "resultado": estado,
            "motivo": r.get("motivo"),
            "falha_validacao": False,
            "validacao": None,
            "invariante": None
        }

        try:

            if estado == "safe":

                inv = r["invariante"]

                assert inv is not None, "Invariante inexistente."

                assert free_vars(inv).issubset(set(S["X"])), (
                    "Invariante com variáveis adicionais."
                )

                # Nova validação, independente da execução.
                validacao = e_invariante(S, inv)

                resultado["validacao"] = validacao

                assert validacao["valido"], (
                    f"Invariante não validado: "
                    f"{validacao['condicoes']}"
                )

                # Respeitar também a validação interna do algoritmo.
                if algoritmo == "PDR":
                    assert r["estado"] == "seguro", (
                        "Validação interna do PDR não confirmada."
                    )

                elif algoritmo == "Spacer":
                    assert r["estado"] == "safe", (
                        "Validação interna do Spacer não confirmada."
                    )

                resultado["invariante"] = inv

            elif estado == "unsafe" and algoritmo == "PDR":

                comprimento = validar_contraexemplo_pdr(
                    S,
                    r["caminho"],
                    r["caminho_concreto"]
                )

                resultado["validacao"] = {
                    "valido": True,
                    "comprimento_protocolo": comprimento
                }

            elif estado == "unknown":

                if r.get("motivo") == "candidato_nao_validado":

                    resultado["validacao"] = r.get("validacao")

                    raise AssertionError(
                        "O candidato indutivo não passou "
                        "na validação interna."
                    )

                if resultado["motivo"] is None:
                    resultado["motivo"] = "limite ou resultado inconclusivo"

        except (AssertionError, ValueError, KeyError, TypeError,
                z3.Z3Exception) as erro:

            resultado.update(
                resultado="unknown",
                motivo=str(erro),
                falha_validacao=True,
                invariante=None
            )

        return resultado


    def executar_algoritmo_experimental(S, algoritmo, config):
        """Executa e regista uma experiência individual."""

        if algoritmo == "PDR":
            funcao = verificar_pdr
            parametros = config["pdr"]

        elif algoritmo == "ITP":
            funcao = itp_mc
            parametros = config["itp"]

        elif algoritmo == "Spacer":
            funcao = verificar_spacer
            parametros = config["spacer"]

        else:
            raise ValueError(f"Algoritmo desconhecido: {algoritmo}")

        # Medição externa da função completa.
        inicio = perf_counter()
        r = funcao(S, **parametros)
        tempo_total = perf_counter() - inicio

        # As operações seguintes ficam fora da medição.
        validacao = validar_resultado_experimental(
            S, algoritmo, r
        )

        indicadores = indicadores_experimentais(algoritmo, r)

        return {
            "N": S["N"],
            "regenera": S["regenera"],
            "algoritmo": algoritmo,
            "tempo_total": tempo_total,
            "tempo_interno": r["tempo"],
            "dimensao": dimensao_invariante(
                validacao["invariante"]
            ),
            "indicadores": indicadores,
            "detalhes": r,
            **validacao
        }

    return executar_algoritmo_experimental, validar_resultado_experimental


@app.cell
def _(anel, bfs, executar_algoritmo_experimental):
    # Código desenvolvido com apoio de LLM.


    def avaliar_concordancia(registos, referencia=None):
        """Classifica os resultados de uma mesma configuração."""

        if any(r["falha_validacao"] for r in registos):
            return "falha_validacao"

        conclusivos = {
            r["resultado"]
            for r in registos
            if r["resultado"] in ("safe", "unsafe")
        }

        if len(conclusivos) > 1:
            return "divergencia"

        if referencia is not None:

            if any(r != referencia for r in conclusivos):
                return "divergencia"

        if len(registos) != 3:
            return "inconclusivo"

        if any(r["resultado"] == "unknown" for r in registos):
            return "inconclusivo"

        return "concordancia"


    def motivos_limite(registo, limiar):
        """Identifica resultados ou tempos que impedem aumentar N."""

        motivos = []

        if registo["resultado"] == "unknown":
            motivos.append("resultado inconclusivo")

        if registo["tempo_total"] > limiar:
            motivos.append("limiar temporal ultrapassado")

        return motivos


    def executar_experiencias(config):
        """Executa a comparação para valores crescentes de N."""

        resultados = []
        concordancias = {}

        ultimo_N_concordante = None
        ultimo_N_aceitavel = None

        motivos_paragem = []
        interrupcao_critica = False

        for N in range(config["N_min"], config["N_max"] + 1):

            motivos_N = []

            for regenera in (False, True):

                # Construção comum, fora da medição temporal.
                S = anel(N, regenera=regenera)

                # Referência independente para instâncias pequenas.
                referencia = None

                if N <= 3:
                    ref = bfs(N, regenera=regenera)
                    referencia = (
                        "safe" if ref["seguro"] else "unsafe"
                    )

                grupo = []

                for algoritmo in ("PDR", "ITP", "Spacer"):

                    r = executar_algoritmo_experimental(
                        S, algoritmo, config
                    )

                    r["referencia_bfs"] = referencia

                    resultados.append(r)
                    grupo.append(r)

                    estado = avaliar_concordancia(
                        grupo, referencia
                    )

                    # Problemas críticos exigem investigação.
                    if estado in ("divergencia", "falha_validacao"):

                        motivos_N.append(
                            f"N={N}, regenera={regenera}, "
                            f"{algoritmo}: {estado}"
                        )

                        interrupcao_critica = True
                        break

                    # Limites normais: conservar os resultados
                    # e concluir as experiências do mesmo N.
                    for motivo in motivos_limite(
                        r, config["limiar_tempo"]
                    ):
                        motivos_N.append(
                            f"N={N}, regenera={regenera}, "
                            f"{algoritmo}: {motivo}"
                        )

                concordancias[N, regenera] = avaliar_concordancia(
                    grupo, referencia
                )

                if interrupcao_critica:
                    break

            if all(
                concordancias.get((N, variante)) == "concordancia"
                for variante in (False, True)
            ):
                ultimo_N_concordante = N

            if motivos_N:
                motivos_paragem = motivos_N
                break

            ultimo_N_aceitavel = N

        if not motivos_paragem:
            motivos_paragem = ["Limite máximo de N atingido."]

        return {
            "resultados": resultados,
            "concordancias": concordancias,
            "ultimo_N_concordante": ultimo_N_concordante,
            "ultimo_N_aceitavel": ultimo_N_aceitavel,
            "motivos_paragem": motivos_paragem,
            "interrupcao_critica": interrupcao_critica
        }

    return avaliar_concordancia, executar_experiencias, motivos_limite


@app.cell
def _(
    And,
    Bool,
    Not,
    Or,
    anel,
    avaliar_concordancia,
    bfs,
    dimensao_invariante,
    indicadores_experimentais,
    mo,
    motivos_limite,
    resultados_itp,
    resultados_itp_reg,
    resultados_pdr,
    resultados_pdr_reg,
    resultados_spacer,
    validar_resultado_experimental,
    z3,
):
    # Código desenvolvido com apoio de LLM.

    # --- DIMENSÃO DOS INVARIANTES ---

    _a = Bool("dim_teste_a")
    _b = Bool("dim_teste_b")

    assert dimensao_invariante(None) is None
    assert dimensao_invariante(_a) == 1
    assert dimensao_invariante(z3.BoolVal(True)) == 1
    assert dimensao_invariante(Not(_a)) == 2

    assert dimensao_invariante(
        And(_a, Not(_b))
    ) == 4

    assert dimensao_invariante(
        Or(_a, And(_a, _b))
    ) == 5

    # Contar todas as ocorrências de uma subexpressão.
    _sub = And(_a, _b)

    assert dimensao_invariante(
        Or(_sub, _sub)
    ) == 7


    # --- INDICADORES DO SPACER ---

    _ind = indicadores_experimentais(
        "Spacer",
        {
            "estatisticas": {
                "SPACER max query lvl": 4,
                "SPACER num queries": 12
            }
        }
    )

    assert _ind["principal"] == 4
    assert _ind["complementares"]["num_queries"] == 12

    # Estatísticas ausentes.
    _ind = indicadores_experimentais(
        "Spacer",
        {"estatisticas": {}}
    )

    assert _ind["principal"] is None
    assert _ind["complementares"]["num_queries"] is None

    # Zero é diferente de uma estatística ausente.
    _ind = indicadores_experimentais(
        "Spacer",
        {
            "estatisticas": {
                "SPACER max query lvl": 0,
                "SPACER num queries": 0
            }
        }
    )

    assert _ind["principal"] == 0
    assert _ind["complementares"]["num_queries"] == 0


    # --- CONCORDÂNCIA E LIMITES ---

    _safe = {
        "resultado": "safe",
        "falha_validacao": False,
        "tempo_total": 1.0
    }

    _unsafe = {
        **_safe,
        "resultado": "unsafe"
    }

    _unknown = {
        **_safe,
        "resultado": "unknown"
    }

    _falha = {
        **_unknown,
        "falha_validacao": True
    }

    assert avaliar_concordancia(
        [_safe, _safe, _safe]
    ) == "concordancia"

    assert avaliar_concordancia(
        [_unsafe, _unsafe, _unsafe]
    ) == "concordancia"

    assert avaliar_concordancia(
        [_safe, _safe, _unknown]
    ) == "inconclusivo"

    assert avaliar_concordancia(
        [_safe, _unknown, _unsafe]
    ) == "divergencia"

    assert avaliar_concordancia(
        [_safe, _safe, _falha]
    ) == "falha_validacao"

    assert avaliar_concordancia(
        [_safe, _safe, _safe],
        referencia="unsafe"
    ) == "divergencia"

    assert avaliar_concordancia(
        [_safe],
        referencia="safe"
    ) == "inconclusivo"

    assert not motivos_limite(_safe, 120)

    assert motivos_limite(
        {**_safe, "tempo_total": 120},
        120
    ) == []

    assert motivos_limite(
        {**_safe, "tempo_total": 121},
        120
    ) == ["limiar temporal ultrapassado"]

    assert motivos_limite(
        _unknown, 120
    ) == ["resultado inconclusivo"]


    # --- VALIDAÇÃO DE RESULTADOS ANTERIORES ---

    for _regenera in (False, True):

        _S = anel(2, regenera=_regenera)

        _casos = {
            "PDR": (
                resultados_pdr_reg[2]
                if _regenera
                else resultados_pdr[2]
            ),
            "ITP": (
                resultados_itp_reg[2]
                if _regenera
                else resultados_itp[2]
            ),
            "Spacer": resultados_spacer[2, _regenera]
        }

        _grupo = []

        for _algoritmo, _r in _casos.items():

            _validado = validar_resultado_experimental(
                _S, _algoritmo, _r
            )

            assert not _validado["falha_validacao"]

            _ind = indicadores_experimentais(
                _algoritmo, _r
            )

            assert _ind["principal"] is not None

            if not _regenera:

                assert _validado["invariante"] is not None

                assert dimensao_invariante(
                    _validado["invariante"]
                ) > 0

            else:

                assert _validado["invariante"] is None

            _grupo.append(_validado)

        _ref = bfs(2, regenera=_regenera)

        _esperado = "safe" if _ref["seguro"] else "unsafe"

        assert avaliar_concordancia(
            _grupo, _esperado
        ) == "concordancia"


    # --- CERTIFICADO INVÁLIDO ---

    _S = anel(2)

    _r_invalido = {
        "resultado": "safe",
        "invariante": z3.BoolVal(True)
    }

    _validado = validar_resultado_experimental(
        _S, "ITP", _r_invalido
    )

    assert _validado["resultado"] == "unknown"
    assert _validado["falha_validacao"]
    assert _validado["invariante"] is None


    # --- RESULTADO GENUINAMENTE INCONCLUSIVO ---

    _validado = validar_resultado_experimental(
        _S,
        "Spacer",
        {
            "resultado": "unknown",
            "motivo": "timeout"
        }
    )

    assert _validado["resultado"] == "unknown"
    assert not _validado["falha_validacao"]
    assert _validado["motivo"] == "timeout"


    mo.md("**Testes da metodologia experimental: OK**")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5.3. Resultados experimentais

    Executamos os três algoritmos para valores crescentes de N,
    considerando o protocolo original e a variante com regeneração,
    de acordo com a metodologia definida na secção anterior.

    Apresentamos, para cada experiência, o resultado normalizado,
    o tempo total de execução, os indicadores de progresso
    específicos do algoritmo, a dimensão do invariante e
    o resultado da validação independente.

    Os resultados inconclusivos são preservados, distinguindo
    o esgotamento dos limites de execução de eventuais falhas
    na extração ou validação dos certificados.

    Identificamos o último N para o qual existe concordância
    completa entre os algoritmos e o último N que satisfaz
    também o critério temporal estabelecido.

    Todos os resultados detalhados são preservados para
    análise posterior, sem repetir as experiências para
    construir as tabelas.
    """)
    return


@app.cell
def _(config_experimental, executar_experiencias, mo):
    comparacao_experimental = executar_experiencias(
        config_experimental
    )

    mo.md(
        f"**Execuções registadas:** "
        f"{len(comparacao_experimental['resultados'])}"
    )
    return (comparacao_experimental,)


@app.cell
def _(comparacao_experimental, mo):
    # Código desenvolvido com apoio de LLM.


    def tabela_comparativa(registos, regenera):
        """Constrói a tabela experimental de uma variante."""

        linhas = [
            "| N | Algoritmo | Resultado | Tempo total (s) | "
            "Progresso | Indicadores complementares | "
            "Dimensão | Validação |",

            "|---|---|---|---|---|---|---|---|"
        ]

        for r in registos:

            if r["regenera"] != regenera:
                continue

            ind = r["indicadores"]

            principal = (
                ind["principal"]
                if ind["principal"] is not None
                else "N/D"
            )

            progresso = f"{ind['nome_principal']}: {principal}"

            comp = ind["complementares"]

            if r["algoritmo"] == "PDR":

                complementares = (
                    f"Obrigações: {comp['obrigacoes']}"
                )

            elif r["algoritmo"] == "ITP":

                complementares = (
                    f"(n,m): {comp['par_final']}; "
                    f"Majorante: {comp['iteracoes_majorante']}; "
                    f"Interp.: {comp['interpolacoes']}; "
                    f"Limites locais: {comp['limites_majorante']}"
                )

            else:

                consultas = comp["num_queries"]

                complementares = (
                    f"Num queries: "
                    f"{consultas if consultas is not None else 'N/D'}"
                )

            dimensao = (
                r["dimensao"]
                if r["dimensao"] is not None
                else "—"
            )

            if r["falha_validacao"]:
                validacao = "Falha"

            elif r["resultado"] == "safe":
                validacao = "OK (invariante)"

            elif (
                r["resultado"] == "unsafe"
                and r["algoritmo"] == "PDR"
            ):
                validacao = "OK (traço)"

            else:
                validacao = "—"

            linhas.append(
                f"| {r['N']} | {r['algoritmo']} | "
                f"{r['resultado']} | "
                f"{r['tempo_total']:.4f} | "
                f"{progresso} | {complementares} | "
                f"{dimensao} | {validacao} |"
            )

        if len(linhas) == 2:
            return "Não existem experiências nesta categoria."

        return "\n".join(linhas)


    _registos = comparacao_experimental["resultados"]

    _limite = comparacao_experimental["ultimo_N_concordante"]

    # Separar a comparação principal das experiências adicionais.
    _principais = [
        _r for _r in _registos
        if _limite is not None and _r["N"] <= _limite
    ]

    _adicionais = [
        _r for _r in _registos
        if _limite is None or _r["N"] > _limite
    ]

    # Confirmar que nenhum resultado foi omitido.
    assert len(_principais) + len(_adicionais) == len(_registos)

    # Confirmar a concordância completa na comparação principal.
    assert all(
        comparacao_experimental["concordancias"][
            _r["N"], _r["regenera"]
        ] == "concordancia"
        for _r in _principais
    )

    _saida = [
        mo.md(
            "### Comparação principal\n\n"
            + (
                f"Experiências até N = {_limite}, inclusive, "
                "com concordância completa entre os três "
                "algoritmos para ambas as variantes."
                if _limite is not None
                else "Não foi obtida concordância completa."
            )
        ),

        mo.md(
            "#### Protocolo original\n\n"
            + tabela_comparativa(_principais, False)
        ),

        mo.md(
            "#### Variante com regeneração\n\n"
            + tabela_comparativa(_principais, True)
        )
    ]

    if _adicionais:

        _saida.extend([
            mo.md(
                "### Experiências adicionais — Limite experimental\n\n"
                "Estas experiências documentam o comportamento "
                "dos algoritmos para além do último N concordante. "
                "São apresentadas separadamente por não existir "
                "concordância completa para ambas as variantes."
            ),

            mo.md(
                "#### Protocolo original\n\n"
                + tabela_comparativa(_adicionais, False)
            ),

            mo.md(
                "#### Variante com regeneração\n\n"
                + tabela_comparativa(_adicionais, True)
            )
        ])

    _saida.append(
        mo.md(
            f"**Comparação principal:** {len(_principais)} execuções.\n\n"
            f"**Experiências adicionais:** {len(_adicionais)} execuções.\n\n"
            "A dimensão corresponde ao número de nós da árvore "
            "sintática do invariante original validado.\n\n"
            "Os indicadores de progresso são específicos de cada "
            "algoritmo e não são diretamente comparáveis.\n\n"
            "N/D: estatística indisponível. "
            "—: informação não aplicável."
        )
    )

    mo.vstack(_saida)
    return


@app.cell
def _(avaliar_concordancia, comparacao_experimental, mo):
    # Código desenvolvido com apoio de LLM.

    _exp = comparacao_experimental
    _registos = _exp["resultados"]

    _linhas = [
        "### Concordância dos resultados",
        "",
        "| N | Variante | Algoritmos executados | "
        "Concordância | BFS |",
        "|---|---|---|---|---|"
    ]

    # Confirmar a concordância dos resultados armazenados.
    for (_N, _regenera), _estado in sorted(
        _exp["concordancias"].items()
    ):

        _grupo = [
            _r for _r in _registos
            if _r["N"] == _N
            and _r["regenera"] == _regenera
        ]

        _referencia = _grupo[0]["referencia_bfs"]

        assert all(
            _r["referencia_bfs"] == _referencia
            for _r in _grupo
        )

        assert avaliar_concordancia(
            _grupo, _referencia
        ) == _estado

        if _referencia is None:

            _acordo_bfs = "—"

        elif any(
            _r["resultado"] in ("safe", "unsafe")
            and _r["resultado"] != _referencia
            for _r in _grupo
        ):

            _acordo_bfs = "Divergência"

        elif (
            len(_grupo) == 3
            and all(
                _r["resultado"] == _referencia
                and not _r["falha_validacao"]
                for _r in _grupo
            )
        ):

            _acordo_bfs = "OK"

        else:

            _acordo_bfs = "Não confirmado"

        _variante = (
            "Regeneração" if _regenera else "Original"
        )

        _linhas.append(
            f"| {_N} | {_variante} | "
            f"{len(_grupo)}/3 | {_estado} | {_acordo_bfs} |"
        )


    # --- RESUMO DO LIMITE EXPERIMENTAL ---

    _ultimo_concordante = _exp["ultimo_N_concordante"]
    _ultimo_aceitavel = _exp["ultimo_N_aceitavel"]

    _linhas.extend([
        "",
        "### Limite experimental",
        "",
        f"- Último N concordante: "
        f"{_ultimo_concordante if _ultimo_concordante is not None else 'Nenhum'}",
        f"- Último N temporalmente aceitável: "
        f"{_ultimo_aceitavel if _ultimo_aceitavel is not None else 'Nenhum'}",
        f"- Execuções registadas: {len(_registos)}",
        f"- Interrupção crítica: "
        f"{'Sim' if _exp['interrupcao_critica'] else 'Não'}",
        "",
        "**Motivos de paragem:**",
        ""
    ])

    for _motivo in _exp["motivos_paragem"]:
        _linhas.append(f"- {_motivo}")


    # --- DIAGNÓSTICO DOS RESULTADOS INCONCLUSIVOS ---

    _linhas.extend([
        "",
        "### Diagnóstico dos resultados inconclusivos",
        ""
    ])

    _inconclusivos = [
        _r for _r in _registos
        if _r["resultado"] == "unknown"
    ]

    if not _inconclusivos:

        _linhas.append(
            "Não foram registados resultados inconclusivos."
        )

    for _r in _inconclusivos:

        _tipo = (
            "Falha de extração ou validação"
            if _r["falha_validacao"]
            else "Limite ou procura inconclusiva"
        )

        _detalhes = _r["detalhes"]

        _linhas.extend([
            f"- **{_r['algoritmo']}, N={_r['N']}, "
            f"regenera={_r['regenera']}**",
            f"  - Classificação: {_tipo}",
            f"  - Resultado original: {_detalhes['resultado']}",
            f"  - Motivo experimental: {_r['motivo']}"
        ])

        if _detalhes.get("motivo") is not None:

            _linhas.append(
                f"  - Motivo original: {_detalhes['motivo']}"
            )

        if _r["validacao"] is not None:

            _linhas.append(
                f"  - Validação: {_r['validacao']}"
            )


    mo.md("\n".join(_linhas))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.3.1. Análise quantitativa complementar

    Analisamos a evolução dos tempos totais, a dimensão
    dos invariantes e os indicadores de progresso.

    Os rácios temporais consideram configurações
    conclusivas, incluindo as experiências adicionais
    quando aplicável.

    Os tempos das execuções inconclusivas representam
    o custo das tentativas, não o tempo necessário para
    obter uma conclusão.

    A análise e os gráficos utilizam exclusivamente
    os resultados preservados em `comparacao_experimental`.
    """)
    return


@app.cell
def _(comparacao_experimental, config_experimental, mo):
    # Código desenvolvido com apoio de LLM.

    _registos = comparacao_experimental["resultados"]

    _algoritmos = ("PDR", "ITP", "Spacer")

    _conclusivos = [
        _r for _r in _registos
        if _r["resultado"] in ("safe", "unsafe")
    ]

    _por_chave = {
        (_r["N"], _r["regenera"], _r["algoritmo"]): _r
        for _r in _conclusivos
    }

    _linhas = [
        "#### Evolução dos tempos totais",
        "",
        "| Variante | Algoritmo | Primeiro N conclusivo | "
        "Último N conclusivo | Fator de crescimento |",
        "|---|---|---|---|---|"
    ]

    # --- EVOLUÇÃO TEMPORAL ---

    for _regenera in (False, True):

        _variante = "Regeneração" if _regenera else "Original"

        for _algoritmo in _algoritmos:

            _serie = sorted(
                [
                    _r for _r in _conclusivos
                    if _r["regenera"] == _regenera
                    and _r["algoritmo"] == _algoritmo
                ],
                key=lambda r: r["N"]
            )

            if not _serie:
                continue

            _primeiro = _serie[0]
            _ultimo = _serie[-1]

            _fator = (
                _ultimo["tempo_total"]
                / _primeiro["tempo_total"]
            )

            _linhas.append(
                f"| {_variante} | {_algoritmo} | "
                f"N={_primeiro['N']}: "
                f"{_primeiro['tempo_total']:.4f} s | "
                f"N={_ultimo['N']}: "
                f"{_ultimo['tempo_total']:.4f} s | "
                f"{_fator:.2f}× |"
            )


    # --- COMPARAÇÃO TEMPORAL COM O SPACER ---

    _linhas.extend([
        "",
        "#### Comparação temporal com o Spacer",
        ""
    ])

    for _regenera in (False, True):

        _variante = "Regeneração" if _regenera else "Original"

        for _algoritmo in ("PDR", "ITP"):

            _racios = []

            for _r in _conclusivos:

                if (
                    _r["regenera"] != _regenera
                    or _r["algoritmo"] != _algoritmo
                ):
                    continue

                _spacer = _por_chave.get(
                    (_r["N"], _regenera, "Spacer")
                )

                if _spacer is not None:

                    _racios.append(
                        _r["tempo_total"]
                        / _spacer["tempo_total"]
                    )

            if _racios:

                _linhas.append(
                    f"- **{_variante}, {_algoritmo}/Spacer:** "
                    f"rácio temporal entre "
                    f"{min(_racios):.2f}× e "
                    f"{max(_racios):.2f}×, "
                    f"em {len(_racios)} configurações conclusivas."
                )


    # --- DIMENSÃO DOS INVARIANTES ---

    _linhas.extend([
        "",
        "#### Evolução da dimensão dos invariantes",
        ""
    ])

    for _algoritmo in _algoritmos:

        _serie = sorted(
            [
                _r for _r in _conclusivos
                if _r["algoritmo"] == _algoritmo
                and not _r["regenera"]
                and _r["resultado"] == "safe"
            ],
            key=lambda r: r["N"]
        )

        if not _serie:
            continue

        _primeiro = _serie[0]
        _ultimo = _serie[-1]

        _fator = (
            _ultimo["dimensao"]
            / _primeiro["dimensao"]
        )

        _linhas.append(
            f"- **{_algoritmo}:** "
            f"{_primeiro['dimensao']} nós para "
            f"N={_primeiro['N']} e "
            f"{_ultimo['dimensao']} nós para "
            f"N={_ultimo['N']} "
            f"(fator de crescimento: {_fator:.2f}×)."
        )

    # Comparação num mesmo N, evitando comparar dimensões
    # de invariantes correspondentes a instâncias diferentes.

    _N_comum = comparacao_experimental["ultimo_N_concordante"]

    if _N_comum is not None:

        _dimensoes = {
            _algoritmo:
                _por_chave[_N_comum, False, _algoritmo]["dimensao"]
            for _algoritmo in _algoritmos
        }

        _linhas.append(
            f"- Para **N={_N_comum}**, o invariante do ITP "
            f"tem {_dimensoes['ITP'] / _dimensoes['PDR']:.2f}× "
            f"a dimensão do invariante do PDR e "
            f"{_dimensoes['ITP'] / _dimensoes['Spacer']:.2f}× "
            f"a dimensão do invariante do Spacer."
        )


    # --- INDICADORES DO ITP ---

    _linhas.extend([
        "",
        "#### Comportamento do algoritmo de interpolantes",
        ""
    ])

    for _regenera in (False, True):

        _variante = "Regeneração" if _regenera else "Original"

        _serie = sorted(
            [
                _r for _r in _conclusivos
                if _r["algoritmo"] == "ITP"
                and _r["regenera"] == _regenera
            ],
            key=lambda r: r["N"]
        )

        if not _serie:
            continue

        _detalhes = [_r["detalhes"] for _r in _serie]

        _pares_finais = sorted({
            (_r["n"], _r["m"])
            for _r in _detalhes
        })

        _linhas.extend([
            f"**{_variante}**",
            "",
            f"- Pares finais observados: {_pares_finais}.",
            f"- Pares analisados: "
            f"{sorted({_r['pares'] for _r in _detalhes})}.",
            f"- Iterações do majorante: "
            f"{_detalhes[0]['iteracoes_majorante']} → "
            f"{_detalhes[-1]['iteracoes_majorante']}.",
            f"- Interpolações: "
            f"{_detalhes[0]['interpolacoes']} → "
            f"{_detalhes[-1]['interpolacoes']}.",
            ""
        ])


    # --- LIMITAÇÕES EXPERIMENTAIS ---

    _linhas.extend([
        "#### Resultados inconclusivos",
        ""
    ])

    for _r in _registos:

        if _r["resultado"] != "unknown":
            continue

        _linhas.append(
            f"- **{_r['algoritmo']}, N={_r['N']}, "
            f"regenera={_r['regenera']}:** "
            f"{_r['tempo_total']:.4f} s; "
            f"motivo: {_r['motivo']}."
        )

        if _r["algoritmo"] == "PDR":

            _linhas.append(
                f"  - Obrigações registadas: "
                f"{_r['detalhes']['obrigacoes']}; "
                f"limite configurado: "
                f"{config_experimental['pdr']['max_passos']}."
            )


    mo.md("\n".join(_linhas))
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
    ## 5.4 Discussão dos resultados

    #### **Execução experimental de referência**

    As observações seguintes referem-se à execução experimental
    de referência realizada durante o desenvolvimento deste
    trabalho, com os parâmetros documentados na secção 5.2.

    Nesta execução foram registadas 24 experiências para
    N = 2, 3, 4 e 5, das quais 23 produziram resultados
    conclusivos.

    A comparação principal abrangeu N = 2, 3 e 4, para os
    quais foi confirmada a concordância completa entre os
    três algoritmos em ambas as variantes do protocolo.

    As experiências para N = 5 foram preservadas
    separadamente, documentando o limite experimental
    alcançado.

    Os tempos, as dimensões dos invariantes e os indicadores
    internos podem variar em futuras execuções. As tabelas,
    os gráficos e a análise quantitativa anteriores são
    gerados automaticamente a partir dos resultados
    efetivamente registados em cada execução.

    #### **Desempenho temporal**

    Na execução de referência, o Spacer apresentou uma
    vantagem temporal relativamente às restantes
    implementações nas instâncias estudadas.

    Esta comparação deve ser interpretada tendo em conta
    as diferenças entre os métodos. O PDR utiliza uma
    implementação didática sobre CFAs inteiros, enquanto
    o ITP combina consultas SMT, interpolações através do
    Spacer e uma rotina externa de procura do majorante.

    O Spacer direto utiliza o motor de resolução do Z3
    sobre as CHCs do SFOTS proposicional.

    Os resultados não permitem isolar a contribuição
    de cada uma destas diferenças para o desempenho
    observado.

    #### **Dimensão dos invariantes**

    Na execução de referência, os invariantes produzidos
    pelo ITP apresentaram um crescimento sintático mais
    acentuado do que os obtidos pelo PDR e pelo Spacer.

    A atualização disjuntiva do majorante pode acumular
    componentes parcialmente sobrepostas ou redundantes,
    como foi observado na análise realizada na alínea 3.

    Contudo, as experiências não demonstram que esta seja
    a única causa do crescimento observado.

    A dimensão sintática não mede diretamente a força
    lógica ou a precisão de um invariante.

    #### **Indicadores de progresso**

    No protocolo original, o ITP terminou sempre no par
    (1,1) durante a execução de referência.

    Apesar da estabilidade deste par, observou-se um
    aumento das iterações do majorante, das interpolações
    e dos tempos de execução.

    Na variante com regeneração, o algoritmo terminou
    sempre no par (3,2), correspondente a um traço de
    erro com cinco transições.

    Os indicadores de progresso mantiveram-se estáveis
    nesta variante, embora o custo das consultas possa
    aumentar com a dimensão das fórmulas.

    #### **Limite experimental**

    O único resultado inconclusivo da execução de
    referência ocorreu no PDR para N = 5, no protocolo
    original, associado ao limite configurado de
    300 obrigações.

    Este resultado representa uma limitação da procura
    com os parâmetros utilizados, não uma divergência
    ou uma demonstração de insegurança.

    As restantes experiências para N = 5 foram concluídas
    e preservadas como informação adicional.

    O último N concordante e o último N temporalmente
    aceitável foram ambos 4.

    Considerámos suficiente a escala experimental alcançada,
    não tendo aumentado os limites para obter resultados
    adicionais.

    #### **Validação e concordância**

    Todos os 11 invariantes obtidos na execução de
    referência passaram na validação independente
    através de e_invariante.

    Os contraexemplos concretizados pelo PDR foram também
    validados sobre o SFOTS original.

    Não ocorreram divergências entre resultados conclusivos
    nem falhas de validação.

    Para N = 2 e N = 3, os resultados concordaram com a
    exploração exaustiva dos estados acessíveis pela BFS.

    A separação entre a comparação principal e as
    experiências adicionais permite identificar
    explicitamente as instâncias em que foi satisfeita
    a concordância completa exigida pelo enunciado.

    #### **Limitações da metodologia**

    Foi realizada uma única execução por configuração,
    pelo que não foi avaliada a variabilidade estatística
    dos tempos.

    Os indicadores internos dos algoritmos têm significados
    distintos e não representam unidades de trabalho
    diretamente equivalentes.

    A dimensão dos invariantes depende da sua representação
    sintática e das operações de normalização presentes
    em cada implementação.

    A medição temporal inclui a preparação específica,
    a resolução e as operações internas de obtenção e
    validação dos certificados, que diferem entre métodos.

    Além disso, os limites de execução utilizados não
    constituem um orçamento computacional idêntico para
    os três algoritmos. Em particular, o limiar temporal
    do PDR e do ITP é avaliado após a execução, não
    constituindo um timeout rígido.

    ### **Conclusão**

    As experiências confirmaram a segurança do protocolo
    original nas instâncias verificadas e a insegurança
    da variante com regeneração.

    A comparação permitiu observar diferenças de desempenho,
    dimensão dos certificados e comportamento da procura,
    identificando também o limite experimental do PDR
    com a configuração utilizada.

    A validação independente dos certificados e a concordância
    com a BFS reforçam a confiança nos resultados obtidos.

    Os resultados caracterizam as implementações concretas
    utilizadas neste trabalho, não estabelecendo uma
    classificação universal dos algoritmos de verificação.

    A comparação experimental permitiu obter concordância completa entre os três algoritmos até N = 4, para ambas as variantes do protocolo.

    Para N = 5, o PDR devolveu um resultado inconclusivo no protocolo original devido ao limite de obrigações, enquanto o ITP e o Spacer conseguiram demonstrar a sua segurança.

    Este resultado permitiu identificar o limite experimental da configuração utilizada, sem comprometer a validade dos restantes resultados.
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

        B = And(*[
            z3.Implies(c[i], t[i])
            for i in range(N)
        ])

        C = Or(*t)

        D = And(*[
            Not(And(w[i], c[i]))
            for i in range(N)
        ])

        return {"A": A, "B": B, "C": C, "D": D}


    # --- VALIDAÇÃO DAS PROPRIEDADES ISOLADAS ---

    _linhas = [
        "| N | Prop. | Inicialização | pedir | entrar | "
        "sair | passar | Preservação global | Exclusão do erro |",
        "|---|---|---|---|---|---|---|---|---|"
    ]

    for _N in (2, 3):

        _S = anel(_N)
        _props = propriedades_candidatas(_S)

        for _nome, _F in _props.items():

            _Fp = instanciar(
                _F, _S["X"], _S["Xp"]
            )

            _validacao = e_invariante(_S, _F)
            _cond = _validacao["condicoes"]

            # Todas as propriedades são satisfeitas inicialmente.
            assert _cond["inicializacao"] == unsat

            # A falha de preservação ocorre apenas para A, N >= 3.
            _esperado_global = (
                sat if _nome == "A" and _N >= 3
                else unsat
            )

            assert _cond["preservacao"] == _esperado_global

            # Nenhuma propriedade isolada implica a segurança.
            assert _cond["exclusao_erro"] == sat

            _por_regra = []

            for _regra in ("pedir", "entrar", "sair", "passar"):

                _esperado = (
                    sat
                    if _nome == "A"
                    and _N >= 3
                    and _regra == "sair"
                    else unsat
                )

                # Verificar todas as instâncias da regra.
                for _i in range(_N):

                    verificar(
                        And(
                            _F,
                            _S["regras"][_regra, _i],
                            Not(_Fp)
                        ),
                        _esperado,
                        f"N={_N}, {_nome}, {_regra}({_i})"
                    )

                _por_regra.append(str(_esperado))

            _linhas.append(
                f"| {_N} | {_nome} | "
                f"{_cond['inicializacao']} | "
                + " | ".join(_por_regra)
                + f" | {_cond['preservacao']} | "
                f"{_cond['exclusao_erro']} |"
            )


    # --- CONTRAEXEMPLO À PRESERVAÇÃO DE A ---

    _S = anel(3)
    _props = propriedades_candidatas(_S)

    _A = _props["A"]
    _Ap = instanciar(_A, _S["X"], _S["Xp"])

    _solver = z3.Solver()

    _solver.add(
        _A,
        _S["regras"]["sair", 0],
        Not(_Ap)
    )

    assert _solver.check() == sat

    _antes, _depois = extrair_traco(
        _solver.model(),
        [_S["X"], _S["Xp"]]
    )

    # O estado anterior viola B.
    verificar(
        And(
            fixar_estado(_S["X"], _antes),
            _props["B"]
        ),
        unsat,
        "Contraexemplo de A: violação de B"
    )

    _linhas.extend([
        "",
        "**Contraexemplo à preservação de A para N = 3**",
        "",
        "Transição executada: `sair(0)`.",
        "",
        "| Processo | Antes (w,c,t) | Depois (w,c,t) |",
        "|---|---|---|"
    ])

    for _i in range(3):

        _v_antes = tuple(
            int(_antes[_i + 3 * _j])
            for _j in range(3)
        )

        _v_depois = tuple(
            int(_depois[_i + 3 * _j])
            for _j in range(3)
        )

        _linhas.append(
            f"| P{_i} | {_v_antes} | {_v_depois} |"
        )

    _linhas.extend([
        "",
        "O estado anterior satisfaz A, mas viola B. "
        "A execução de sair(0) cria um testemunho no sucessor "
        "sem eliminar o testemunho existente no terceiro processo.",
        "",
        "**Testes das propriedades candidatas: OK**"
    ])

    mo.md("\n".join(_linhas))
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
def _(
    And,
    Not,
    anel,
    bfs,
    e_invariante,
    estados_invariante,
    instanciar,
    mo,
    propriedades_candidatas,
    sat,
    unsat,
    verificar,
):
    # Código desenvolvido com apoio de LLM.


    def invariantes_manuais(S):
        """Constrói os invariantes mínimo e completo."""

        props = propriedades_candidatas(S)

        J_min = And(
            props["A"],
            props["B"]
        )

        J_completo = And(
            props["A"],
            props["B"],
            props["C"],
            props["D"]
        )

        return {
            "J_min": J_min,
            "J_completo": J_completo
        }


    # --- VALIDAÇÃO DOS INVARIANTES MANUAIS ---

    _linhas = [
        "| N | Invariante | Inicialização | Preservação | "
        "Exclusão do erro |",
        "|---|---|---|---|---|"
    ]

    _linhas_estados = [
        "| N | Invariante | Contagem teórica | "
        "Contagem SMT | BFS | Estados adicionais | Exato |",
        "|---|---|---|---|---|---|---|"
    ]

    for _N in (2, 3):

        _S = anel(_N)
        _invs = invariantes_manuais(_S)

        _R = bfs(_N)["estados_acessiveis"]

        _contagens = {
            "J_min": (2 * _N + 1) * 2**_N,
            "J_completo": 3 * _N * 2**(_N - 1)
        }

        for _nome, _inv in _invs.items():

            # Validação independente das três condições.
            _validacao = e_invariante(_S, _inv)

            assert _validacao["valido"]

            _cond = _validacao["condicoes"]

            _linhas.append(
                f"| {_N} | {_nome} | "
                f"{_cond['inicializacao']} | "
                f"{_cond['preservacao']} | "
                f"{_cond['exclusao_erro']} |"
            )

            # Enumerar os estados representados pelo invariante.
            _J = estados_invariante(_S, _inv)

            assert len(_J) == _contagens[_nome]

            # Todos os estados acessíveis satisfazem o invariante.
            assert _R.issubset(_J)

            if _nome == "J_completo":

                # Caracterização exata dos estados acessíveis.
                assert _J == _R

            else:

                # Aproximação superior estrita.
                assert _R < _J

            _linhas_estados.append(
                f"| {_N} | {_nome} | "
                f"{_contagens[_nome]} | {len(_J)} | "
                f"{len(_R)} | {len(_J - _R)} | "
                f"{'Sim' if _J == _R else 'Não'} |"
            )

        # Confirmar a relação lógica entre os invariantes.
        verificar(
            And(
                _invs["J_completo"],
                Not(_invs["J_min"])
            ),
            unsat,
            f"N={_N}: completo implica mínimo"
        )

        verificar(
            And(
                _invs["J_min"],
                Not(_invs["J_completo"])
            ),
            sat,
            f"N={_N}: mínimo não implica completo"
        )


    # --- TESTE NEGATIVO: VARIANTE COM REGENERAÇÃO ---

    _linhas_reg = [
        "| N | Inicialização | Preservação | Exclusão do erro |",
        "|---|---|---|---|"
    ]

    for _N in (2, 3):

        _S = anel(_N, regenera=True)
        _J = invariantes_manuais(_S)["J_min"]

        _validacao = e_invariante(_S, _J)
        _cond = _validacao["condicoes"]

        assert not _validacao["valido"]

        assert _cond["inicializacao"] == unsat
        assert _cond["preservacao"] == sat
        assert _cond["exclusao_erro"] == unsat

        # Confirmar que regenerar pode violar o invariante.
        _Jp = instanciar(_J, _S["X"], _S["Xp"])

        verificar(
            And(
                _J,
                _S["regras"]["regenerar", 1],
                Not(_Jp)
            ),
            sat,
            f"N={_N}: regeneração viola J_min"
        )

        _linhas_reg.append(
            f"| {_N} | "
            f"{_cond['inicializacao']} | "
            f"{_cond['preservacao']} | "
            f"{_cond['exclusao_erro']} |"
        )


    mo.md("\n".join(
        ["### Validação dos invariantes manuais", ""]
        + _linhas
        + ["", "### Comparação com os estados acessíveis", ""]
        + _linhas_estados
        + ["", "### Teste negativo — Regeneração", ""]
        + _linhas_reg
        + [
            "",
            "A regeneração preserva a relação lógica "
            "J_min implica a segurança, mas deixa de preservar "
            "o próprio invariante.",
            "",
            "**Todos os testes dos invariantes manuais: OK**"
        ]
    ))
    return (invariantes_manuais,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6.3. Comparação semântica dos invariantes

    Comparamos os invariantes construídos à mão com os invariantes
    originais obtidos pelo PDR, ITP e Spacer, preservados na
    comparação experimental da alínea 5.

    Dados dois invariantes F e G, verificamos as implicações nos
    dois sentidos através das consultas:

    $$F\land\neg G$$

    $$G\land\neg F$$

    Se ambas forem insatisfazíveis, os invariantes são equivalentes.
    Se apenas uma for insatisfazível, existe uma relação de
    implicação estrita. Se ambas forem satisfazíveis, os invariantes
    são incomparáveis.

    Uma resposta unknown torna a classificação inconclusiva.

    Verificamos também quais das propriedades A, B, C e D são
    implicadas por cada invariante automático.

    Como demonstrámos que J_completo caracteriza exatamente os
    estados acessíveis, qualquer invariante indutivo válido
    deve satisfazer:

    $$J_{\text{completo}}\Rightarrow J_{\text{auto}}$$

    Para N = 2 e N = 3, confirmamos adicionalmente estas relações
    através da enumeração SMT dos estados representados e da BFS.

    Distinguimos três aspetos:

    - Força lógica: relação de implicação entre invariantes.
    - Precisão: proximidade entre os estados representados
      pelo invariante e os estados efetivamente acessíveis.
    - Dimensão sintática: número de nós da árvore sintática.

    Um invariante sintaticamente maior não é necessariamente
    mais forte ou mais preciso.

    Não voltamos a executar os algoritmos de verificação nem
    aplicamos reduções aos invariantes originais.
    """)
    return


@app.cell
def _(
    Not,
    anel,
    bfs,
    comparacao_experimental,
    dimensao_invariante,
    e_invariante,
    estados_invariante,
    invariantes_manuais,
    mo,
    propriedades_candidatas,
    sat,
    unsat,
    z3,
):
    # Código desenvolvido com apoio de LLM.


    def testar_implicacao(F, G):
        """Verifica F implica G através de F e não G."""

        solver = z3.Solver()
        solver.add(F, Not(G))

        return solver.check()


    def classificar_relacao(r1, r2):
        """Classifica a relação entre o manual e o automático."""

        if r1 == z3.unknown or r2 == z3.unknown:
            return "Inconclusivo"

        if r1 == unsat and r2 == unsat:
            return "Equivalentes"

        if r1 == unsat and r2 == sat:
            return "Manual mais forte"

        if r1 == sat and r2 == unsat:
            return "Automático mais forte"

        return "Incomparáveis"


    _linhas_relacoes = [
        "| N | Algoritmo | Manual | Manual → Auto | "
        "Auto → Manual | Relação |",
        "|---|---|---|---|---|---|"
    ]

    _linhas_props = [
        "| N | Algoritmo | A | B | C | D |",
        "|---|---|---|---|---|---|"
    ]

    _linhas_estados = [
        "| N | Invariante | Estados | Adicionais à BFS | "
        "Exato | Dimensão sintática |",
        "|---|---|---|---|---|---|"
    ]

    _diagnosticos = []

    for _N in (2, 3):

        _S = anel(_N)
        _props = propriedades_candidatas(_S)
        _manuais = invariantes_manuais(_S)

        _R = bfs(_N)["estados_acessiveis"]

        # Recuperar os certificados originais da alínea 5.
        _automaticos = {
            _r["algoritmo"]: _r["invariante"]
            for _r in comparacao_experimental["resultados"]
            if _r["N"] == _N
            and not _r["regenera"]
            and _r["resultado"] == "safe"
        }

        assert set(_automaticos) == {"PDR", "ITP", "Spacer"}

        _invs = {**_manuais, **_automaticos}

        _conjuntos = {}

        # --- ENUMERAÇÃO E COMPARAÇÃO COM A BFS ---

        for _nome, _inv in _invs.items():

            assert _inv is not None
            assert e_invariante(_S, _inv)["valido"]

            _J = estados_invariante(_S, _inv)

            assert _R.issubset(_J)

            _conjuntos[_nome] = _J

            _linhas_estados.append(
                f"| {_N} | {_nome} | {len(_J)} | "
                f"{len(_J - _R)} | "
                f"{'Sim' if _J == _R else 'Não'} | "
                f"{dimensao_invariante(_inv)} |"
            )

        assert _conjuntos["J_completo"] == _R
        assert _R < _conjuntos["J_min"]

        # --- COMPARAÇÃO SEMÂNTICA ---

        for _algoritmo, _auto in _automaticos.items():

            for _nome, _manual in _manuais.items():

                _r1 = testar_implicacao(_manual, _auto)
                _r2 = testar_implicacao(_auto, _manual)

                _relacao = classificar_relacao(_r1, _r2)

                # Confirmar as implicações conclusivas através
                # dos conjuntos de estados enumerados.
                _M = _conjuntos[_nome]
                _J = _conjuntos[_algoritmo]

                if _r1 != z3.unknown:
                    assert (_r1 == unsat) == _M.issubset(_J)

                if _r2 != z3.unknown:
                    assert (_r2 == unsat) == _J.issubset(_M)

                # J_completo deve implicar todos os certificados.
                if _nome == "J_completo":

                    assert _M.issubset(_J)
                    assert _r1 != sat

                    if _r1 == z3.unknown:
                        _diagnosticos.append(
                            f"N={_N}, {_algoritmo}: "
                            "implicação inconclusiva no SMT, "
                            "confirmada pela inclusão dos conjuntos."
                        )

                _linhas_relacoes.append(
                    f"| {_N} | {_algoritmo} | {_nome} | "
                    f"{_r1} | {_r2} | {_relacao} |"
                )

            # --- PROPRIEDADES IMPLICADAS ---

            _valores = []

            for _F in _props.values():

                _r = testar_implicacao(_auto, _F)

                if _r == unsat:
                    _valores.append("Sim")
                elif _r == sat:
                    _valores.append("Não")
                else:
                    _valores.append("Inconclusivo")

            _linhas_props.append(
                f"| {_N} | {_algoritmo} | "
                + " | ".join(_valores)
                + " |"
            )


    mo.md("\n".join(
        ["### Relações lógicas entre invariantes", ""]
        + _linhas_relacoes
        + [
            "",
            "UNSAT confirma a implicação indicada; "
            "SAT demonstra que não é válida.",
            "",
            "### Propriedades implicadas pelos invariantes automáticos",
            ""
        ]
        + _linhas_props
        + ["", "### Precisão e dimensão dos invariantes", ""]
        + _linhas_estados
        + ["", "### Validação"]
        + (
            _diagnosticos
            if _diagnosticos
            else [
                "Todos os certificados foram validados.",
                "",
                "As relações de implicação conclusivas concordam "
                "com os conjuntos de estados enumerados.",
                "",
                "J_completo implica todos os invariantes "
                "automáticos analisados."
            ]
        )
    ))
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

    _linhas = [
        "| N | Propriedade | Caso base | "
        "Passo indutivo | Segurança demonstrada |",
        "|---|---|---|---|---|"
    ]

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

            # Cópia superficial: apenas o predicado de erro muda.
            _S_reforcado = {
                **_S,
                "E": Not(_F)
            }

            # Confirmar que todas as restantes componentes
            # são preservadas.
            assert all(
                _S_reforcado[_chave] is _valor
                for _chave, _valor in _S.items()
                if _chave != "E"
            )

            _r = k_inducao(_S_reforcado, 1)

            # Todas as propriedades são satisfeitas inicialmente.
            assert _r["base"] == unsat

            _esperado = (
                unsat
                if _nome in ("P ∧ J_min", "P ∧ J_completo")
                else sat
            )

            assert _r["passo"] == _esperado

            _demonstrada = (
                _r["base"] == unsat
                and _r["passo"] == unsat
            )

            _linhas.append(
                f"| {_N} | {_nome} | "
                f"{_r['base']} | {_r['passo']} | "
                f"{'Sim' if _demonstrada else 'Não'} |"
            )

        # Confirmar que o SFOTS original não foi modificado.
        assert _S["E"] is _E_original


    mo.md("\n".join(
        ["### Resultados da 1-indução", ""]
        + _linhas
        + [
            "",
            "Os reforços individuais são insuficientes.",
            "",
            "Ambos os invariantes manuais permitem demonstrar "
            "a segurança através da 1-indução, mantendo "
            "inalterados os predicados I e T.",
            "",
            "**Todos os testes da k-indução reforçada: OK**"
        ]
    ))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Discussão final das extensões

    Nas instâncias analisadas da execução experimental de
    referência, os invariantes descobertos pelo ITP são
    logicamente equivalentes a J_completo, caracterizando
    exatamente o conjunto dos estados acessíveis.

    Apesar dessa equivalência, apresentam dimensões sintáticas
    significativamente diferentes, evidenciando que a dimensão
    de uma fórmula não determina a sua força lógica.

    O invariante J_min é estritamente mais forte do que os
    invariantes obtidos pelo PDR e pelo Spacer nas instâncias
    analisadas. Contudo, todos estes invariantes são suficientes
    para demonstrar a segurança.

    Distinguimos, assim, a precisão de um invariante relativamente
    aos estados acessíveis da sua suficiência para excluir os
    estados de erro.

    A igualdade entre cardinalidades de conjuntos de estados
    não implica, por si só, equivalência lógica entre invariantes.

    A propriedade original de exclusão mútua e os reforços
    individuais com A, B, C ou D não são suficientes para
    demonstrar a segurança através da 1-indução.

    Em contrapartida, o reforço com J_min ou J_completo permite
    obter um caso base e um passo indutivo insatisfazíveis,
    sem modificar os predicados inicial e de transição.

    Estas extensões demonstram a importância da escolha de
    uma hipótese indutiva suficientemente forte e complementam
    a análise dos certificados descobertos automaticamente,
    sem interferir com os resultados da componente obrigatória.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Registo da interação

    Ligação à conversa utilizada no desenvolvimento:

    [Registo da interação com a LLM](https://chatgpt.com/share/6b14954d-ddd0-83eb-8583-e3c4142ab8a6)
    """)
    return


if __name__ == "__main__":
    app.run()
