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
    mo.md(r"""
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
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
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
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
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
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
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

    ### 1.2.1. Criação de clones

    Para representar diferentes estados de um traço, precisamos de
    criar cópias das variáveis de estado.

    Cada clone mantém a ordem das variáveis de X, mas utiliza uma
    etiqueta que permite distinguir diferentes estados.
    """)
    return


@app.cell
def _(Bool):
    def clone(S, tag):
        """Cria um vetor de estado identificado por uma etiqueta."""
        return [Bool(f"{v}__clone_{tag}") for v in S["X"]]

    return (clone,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.2.2. Instanciação dos predicados

    A função `instanciar` permite reutilizar os predicados do SFOTS
    sobre diferentes vetores de estado, através da substituição
    simultânea das variáveis.

    Por exemplo, permite obter $I(X_0)$ a partir de $I(X)$ ou
    $T(X_0,X_1)$ a partir de $T(X,X')$.
    """)
    return


@app.cell
def _(substitute):
    def instanciar(formula, origem, destino):
        if len(origem) != len(destino):
            raise ValueError(
                "Os vetores devem ter o mesmo comprimento."
            )

        return substitute(formula, *zip(origem, destino))

    return (instanciar,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.2.3. Construção genérica das transições

    Cada regra de transição é constituída por uma guarda, que
    determina quando pode ser executada, e pelas atualizações das
    variáveis de estado.

    Se M representa o conjunto de variáveis atualizadas pela regra,
    a relação de transição correspondente é dada por:

    $$
    T_r(X,X') =
    G(X)
    \land
    \bigwedge_{v\in M}(v'=f_v(X))
    \land
    \bigwedge_{v\in X\setminus M}(v'=v)
    $$

    As variáveis que não são atualizadas mantêm o seu valor.

    Para evitar a repetição destas condições em todas as regras,
    utilizamos uma função auxiliar que gera automaticamente as
    condições de preservação.
    """)
    return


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
    ## 1.4. Testes e validação

    Antes de utilizar o SFOTS nos algoritmos de verificação,
    pretendemos confirmar que a sua construção respeita o enunciado.

    Para isso, utilizamos consultas ao Z3 para testar comportamentos
    permitidos e proibidos.

    Uma consulta satisfazível (SAT) confirma a existência do
    comportamento considerado. Uma consulta insatisfazível (UNSAT)
    confirma que esse comportamento não é possível.

    Estes testes validam a construção do modelo, mas não constituem
    ainda uma prova formal da segurança do protocolo.
    """)
    return


@app.cell
def _(And, Not, Solver, sat, unsat):
    # Código gerado pela LLM (ChatGPT).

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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.4.1. Estado inicial e Predicado de Erro

    Verificamos se o predicado inicial é satisfazível e se
    corresponde exclusivamente à configuração em que todos os
    processos estão inativos e apenas o processo 0 possui o
    testemunho.

    Verificamos também se a função anel rejeita valores inválidos
    de N.

    O predicado de erro deve ser verdadeiro quando existem pelo
    menos dois processos na secção crítica.

    Testamos configurações com zero, um, dois e três processos
    na secção crítica.
    """)
    return


@app.cell
def _(And, anel, estado_teste, fixar_estado, mo, sat, unsat, verificar):
    # Código gerado pela LLM (ChatGPT).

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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.4.2. Regras de transição e condições de preservação

    Para cada regra do protocolo, testamos uma configuração em que
    a sua guarda é satisfeita e configurações em que não pode ser
    executada.

    Nos casos permitidos, verificamos também que o estado seguinte
    é exatamente o esperado, garantindo que as restantes variáveis
    mantêm os seus valores.
    """)
    return


@app.cell
def _(anel, estado_teste, mo, testar_bloqueio, testar_passo):
    # Código gerado pela LLM (ChatGPT).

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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.4.3. Relação de transição global e variante com regeneração

    Em cada transição é executada uma única regra por um único
    processo.

    Verificamos que não é possível executar simultaneamente dois
    pedidos de acesso e que não foram introduzidas transições
    de identidade no modelo.

    A variante com regeneração acrescenta uma regra que permite
    a um processo à espera e sem testemunho obter um novo testemunho.

    Testamos as condições necessárias para executar esta regra
    e verificamos que ela só está disponível quando o parâmetro
    regenera é verdadeiro.
    """)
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
    # Código gerado pela LLM (ChatGPT).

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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.4.4. Criação de clones e instanciação

    Como os algoritmos de verificação utilizam vários vetores de
    estado, verificamos se os clones são criados corretamente e
    se os predicados I, T e E podem ser instanciados sobre esses
    vetores.

    Verificamos também se etiquetas diferentes produzem variáveis
    distintas e se a mesma etiqueta identifica o mesmo vetor
    simbólico.
    """)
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
    # Código gerado pela LLM (ChatGPT).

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

    Para obter uma referência independente dos algoritmos de
    verificação, implementamos uma pesquisa em largura (BFS)
    sobre os estados acessíveis do protocolo.

    Os estados são representados por tuplos de booleanos, mantendo
    a ordem das variáveis do SFOTS:

    $$X = w \mathbin{+\!\!+} c \mathbin{+\!\!+} t$$

    Os sucessores são calculados diretamente a partir das regras
    do protocolo, sem recorrer à relação de transição do Z3.

    Utilizamos uma fila para explorar os estados por ordem crescente
    de distância ao estado inicial e um dicionário para guardar os
    estados visitados, os seus predecessores e as ações executadas.

    Um estado é considerado de erro quando pelo menos dois processos
    estão na secção crítica.

    O primeiro estado de erro encontrado permite reconstruir um
    traço de comprimento mínimo. A exploração continua até serem
    visitados todos os estados acessíveis.
    """)
    return


@app.function
# Código gerado pela LLM (ChatGPT).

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
    # Código gerado pela LLM (ChatGPT).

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
    # Código gerado pela LLM (ChatGPT).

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
    """)
    return


@app.cell
def _(And, Or, clone, instanciar):
    # Código gerado pela LLM (ChatGPT).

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
    # Código gerado pela LLM (ChatGPT).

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
    # Código gerado pela LLM (ChatGPT).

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
    # 3. Verificação por PDR e interpolantes

    ## 3.1. Verificação independente de invariantes

    Antes de aplicar os algoritmos de verificação, definimos uma
    função que permite validar os invariantes obtidos.

    Um predicado J constitui um invariante indutivo de segurança
    se satisfizer três condições:

    - Inicialização: $I(X) \Rightarrow J(X)$;
    - Preservação: $J(X)\land T(X,X') \Rightarrow J(X')$;
    - Exclusão do erro: $J(X) \Rightarrow \neg E(X)$.

    Para verificar estas condições, testamos a insatisfazibilidade
    das seguintes fórmulas:

    $$I(X)\land\neg J(X)$$

    $$J(X)\land T(X,X')\land\neg J(X')$$

    $$J(X)\land E(X)$$

    Se as três consultas devolverem UNSAT, o candidato constitui
    um invariante indutivo que demonstra a segurança do sistema.

    Esta verificação é independente dos algoritmos utilizados
    para descobrir o invariante.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3.1.1. Função e_invariante
    """)
    return


@app.cell
def _(And, Not, Solver, instanciar, unsat):
    # Código gerado pela LLM (ChatGPT).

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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3.1.2 Testes da verificação de invariantes
    """)
    return


@app.cell
def _(Bool, Not, anel, e_invariante, mo, sat, unsat):
    # Código gerado pela LLM (ChatGPT).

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
    ## 3.2. Adaptação e aplicação do PDR

    Utilizamos a implementação do PDR disponibilizada pelo professor
    no ficheiro `cap4/pdr_lia.py` do repositório LC:

    https://github.com/jmvalenca/LC

    As definições necessárias do algoritmo original são reutilizadas
    sem modificar a sua implementação.

    Como esta implementação trabalha com variáveis inteiras e CFAs,
    é necessário traduzir o nosso SFOTS proposicional para essa
    representação.

    Os invariantes obtidos serão posteriormente convertidos para
    a representação original e validados de forma independente.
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
    ### 3.2.1. Tradução do SFOTS para CFA

    Cada variável booleana b do SFOTS é representada por uma
    variável inteira z, restringida ao domínio {0,1}.

    A tradução é realizada através da substituição de cada
    variável booleana pela expressão $z=1$.

    Definimos a restrição de domínio:

    $$D(Z)=\bigwedge_{z\in Z}(0\leq z\leq1)$$

    Neste domínio, podemos simplificar as expressões traduzidas
    através das equivalências:

    $$\neg(z=1)\equiv z=0$$

    $$(z'=1)\leftrightarrow(z=1)\equiv z'=z$$

    Estas simplificações permitem representar as negações,
    atribuições e condições de preservação através de igualdades
    aritméticas diretas.

    O CFA possui três locais: system, do e error.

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

    Esta tradução preserva a semântica do SFOTS, sem introduzir
    restrições adicionais ao protocolo ou modificar o algoritmo PDR.
    """)
    return


@app.cell
def _(And, CFA, Not, instanciar, z3):
    # Código gerado pela LLM (ChatGPT).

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
    ### 3.2.2. Validação da tradução

    Antes de executar o PDR, verificamos se a tradução preserva
    a semântica dos predicados do SFOTS.

    Relacionamos cada variável booleana com a variável inteira
    correspondente e procuramos diferenças entre as fórmulas
    originais e os ramos do CFA.

    Verificamos também se os ramos respeitam as restrições de
    domínio necessárias.

    A ausência de contraexemplos confirma a equivalência das
    duas representações para as instâncias consideradas.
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
    # Código gerado pela LLM (ChatGPT).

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
    ### 3.2.3. Conversão dos invariantes

    O PDR devolve um conjunto de invariantes associados aos locais
    do CFA.

    Para validar o invariante no SFOTS original, utilizamos o
    predicado associado ao local do.

    Cada variável inteira z é substituída pela expressão:

    $$z\mapsto \operatorname{If}(b,1,0)$$

    em que b é a variável booleana correspondente.

    Depois da substituição, simplificamos a fórmula e verificamos
    que esta não depende de variáveis livres adicionais.
    """)
    return


@app.cell
def _(get_vars, instanciar, z3):
    # Código gerado pela LLM (ChatGPT).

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
    # Código gerado pela LLM (ChatGPT).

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
    ### 3.2.4. Aplicação do PDR

    Executamos o PDR disponibilizado pelo professor sobre o CFA
    obtido a partir do SFOTS.

    Mantemos inicialmente os parâmetros padrão do algoritmo:
    generalização e MBP ativos, um limite de 10 níveis de frames
    e um limite de 300 obrigações de prova.

    O resultado sat indica a existência de um modelo das CHCs,
    enquanto unsat indica a existência de um caminho de erro.
    O resultado unknown é inconclusivo.

    Os invariantes obtidos são verificados através de e_modelo
    e, depois da conversão, através de e_invariante.

    Registamos também o tempo de execução, o nível atingido e
    o número de obrigações de prova tratadas.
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
    # Código gerado pela LLM (ChatGPT).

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
    # Código gerado pela LLM (ChatGPT).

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
    #### Análise semântica do invariante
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
    # Código gerado pela LLM (ChatGPT).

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
    #### Simplificação do invariante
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
    # Código gerado pela LLM (ChatGPT).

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
    ### 3.2.5. Discussão dos resultados

    A tradução do SFOTS para CFA permite aplicar o PDR
    original do professor a um sistema proposicional,
    através da representação das variáveis booleanas
    por inteiros no domínio {0,1}.

    As simplificações aritméticas utilizadas na tradução
    preservam a semântica do protocolo, conforme verificado
    pelos testes de equivalência.

    A aplicação do PDR permite procurar invariantes
    indutivos de segurança, cuja validade é confirmada
    independentemente através de e_modelo e e_invariante.

    Os resultados são comparados com a exploração exaustiva
    dos estados acessíveis, realizada através da BFS.

    A análise semântica e a remoção de redundâncias permitem
    interpretar e simplificar os invariantes descobertos,
    sem alterar o seu significado lógico nem fornecer
    invariantes auxiliares ao algoritmo.
    """)
    return


if __name__ == "__main__":
    app.run()
