import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # TP4 — Exercício 1: Pâncreas artificial

    ## Introdução

    Neste trabalho pretende-se modelar e verificar formalmente um controlador de uma bomba de insulina através de um autómato híbrido, seguindo a metodologia do Capítulo 5 — Sistemas Híbridos.

    O controlador utiliza a glicose prevista para antecipar situações de hipoglicemia, considerando o efeito da insulina ativa e uma entrada não determinista de glicose.

    A segurança e o comportamento temporal do sistema serão analisados através de BMC, k-indução e invariantes indutivos.

    **Utilização de LLM:** ChatGPT (GPT-6.2).

    **Diálogo de desenvolvimento:** [Link](https://chatgpt.com/share/6b300d1c-ed90-83eb-a402-4518d68af811)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Representação do autómato híbrido

    Seguindo o Capítulo 5, representamos o autómato híbrido por $\mathcal{A}=\langle X,\Sigma,F,J,E\rangle$, onde $X$ representa as variáveis contínuas, $\Sigma$ a máquina de estados, $F$ os fluxos, $J$ os jumps e $E$ os rótulos das transições.

    ### 1.1. Modos de funcionamento

    | Modo | Representação | Taxa de infusão |
    |---|---:|---:|
    | BASAL | 0 | $u_b$ |
    | BOLUS | 1 | $u_B$ |
    | SUSP | 2 | $0$ |
    | ALARME | 3 | Não aplicável |

    ### 1.2. Variáveis

    | Variável | Significado | Unidade |
    |---|---|---|
    | $G$ | Glicose | mg/dL |
    | $I$ | Insulina ativa | U |
    | $t$ | Relógio local | min |
    | $r$ | Entrada não determinista de glicose | mg/dL/min |

    As variáveis contínuas são $X=(G,I,t)$, sendo $r\in[0,r_{\max}]$ uma entrada externa escolhida independentemente em cada passo operacional.

    A glicose prevista é dada por:

    $$
    G_p=G-\frac{a}{b}I
    $$

    Tanto $G_p$ como a taxa de infusão $u$ são grandezas derivadas.

    ### 1.3. Parâmetros

    | Parâmetro | Valor | Significado |
    |---|---:|---|
    | $\Delta$ | 10 | Período de amostragem |
    | $a$ | 0,02 | Coeficiente de ação da insulina |
    | $b$ | 0,05 | Taxa de eliminação da insulina |
    | $u_b$ | 1 | Infusão basal |
    | $u_B$ | 3 | Infusão reforçada |
    | $r_{\max}$ | 1,2 | Entrada máxima de glicose |
    | $L_s$ | 90 | Limiar de suspensão |
    | $T_B$ | 30 | Tempo limite de BOLUS |
    | $T_S$ | 30 | Tempo mínimo de suspensão |

    ### 1.4. Estado inicial

    $$
    m=\text{BASAL}\land
    100\leq G\leq180\land
    0\leq I\leq20\land t=0
    $$

    A entrada inicial satisfaz $0\leq r\leq r_{\max}$.

    ### 1.5. Fluxos

    | Modo | $\dot{G}$ | $\dot{I}$ | $\dot{t}$ |
    |---|---|---|---|
    | BASAL | $r-aI$ | $u_b-bI$ | $1$ |
    | BOLUS | $r-aI$ | $u_B-bI$ | $1$ |
    | SUSP | $r-aI$ | $-bI$ | $1$ |
    | ALARME | — | — | — |

    O modo ALARME não admite evolução temporal.

    ### 1.6. Invariantes e condições de evolução temporal

    Distinguimos os invariantes de localização, válidos em todos os estados de um modo, das condições de evolução temporal, verificadas apenas no estado de partida de um passo temporizado.

    Não são impostas restrições de localização adicionais ao domínio das variáveis. As condições de evolução temporal resultam da negação das guardas de saída.

    | Modo | Invariante | Condição de evolução temporal |
    |---|---|---|
    | BASAL | $\top$ | $G_p\geq L_s\land50\leq G\leq180$ |
    | BOLUS | $\top$ | $G_p\geq L_s\land t<T_B\land140<G\leq300$ |
    | SUSP | $\top$ | $(G\leq100\lor t<T_S)\land50\leq G\leq300$ |
    | ALARME | $\top$ | $\bot$ |

    Um estado que ativa uma guarda é válido, mas não permite uma nova transição temporizada.

    ### 1.7. Guardas e resets

    | Rótulo | Origem | Destino | Guarda | Reset |
    |---|---|---|---|---|
    | $e_1$ | BASAL | SUSP | $G_p<L_s$ | $t:=0$ |
    | $e_2$ | BASAL | BOLUS | $G>180\land G_p\geq L_s$ | $t:=0$ |
    | $e_3$ | BOLUS | SUSP | $G_p<L_s$ | $t:=0$ |
    | $e_4$ | BOLUS | BASAL | $t\geq T_B\lor G\leq140$ | — |
    | $e_5$ | SUSP | BASAL | $G>100\land t\geq T_S$ | — |
    | $e_6$ | Modos operacionais | ALARME | $G<50\lor G>300$ | — |
    | $e_7$ | ALARME | ALARME | $\top$ | — |

    As transições discretas são urgentes e instantâneas, preservando $G$ e $I$. O relógio é preservado quando não existe reset. A entrada $r$ não produz efeitos físicos nestas transições.

    Quando várias guardas estão ativas, a escolha da transição é não determinista.

    Por convenção, ALARME possui uma autotransição de imobilidade que preserva todas as variáveis, incluindo $r$, sem passagem de tempo.

    ### 1.8. Diagrama do autómato

    Os rótulos das transições correspondem às guardas e aos resets da tabela anterior.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    # Diagrama gerado com apoio de LLM

    mo.Html("""
    <svg xmlns="http://www.w3.org/2000/svg"
         viewBox="0 0 760 325"
         style="width:100%; max-width:760px; background:white;"
         font-family="Arial, sans-serif">

        <defs>
            <marker id="seta" markerWidth="8" markerHeight="8"
                    refX="7" refY="4" orient="auto">
                <path d="M0,0 L8,4 L0,8 Z" fill="#344054"/>
            </marker>
        </defs>

        <rect width="760" height="325" fill="white"/>

        <!-- Estado inicial -->
        <path d="M380 6 V35" stroke="#344054" stroke-width="1.6"
              marker-end="url(#seta)"/>
        <text x="395" y="20" font-size="12" fill="#344054">Inicial</text>

        <!-- Transições discretas operacionais -->
        <g fill="none" stroke="#344054" stroke-width="1.6"
           marker-end="url(#seta)">
            <path d="M445 89 L570 250"/>
            <path d="M315 89 L190 250"/>
            <path d="M210 277 H550"/>
            <path d="M155 250 L300 66"/>
            <path d="M605 250 L460 66"/>
        </g>

        <!-- Transições para ALARME -->
        <g fill="none" stroke="#B42318" stroke-width="1.6"
           stroke-dasharray="5 4" marker-end="url(#seta)">
            <path d="M380 89 V164"/>
            <path d="M210 258 L300 205"/>
            <path d="M550 258 L460 205"/>
        </g>

        <!-- Autotransição de ALARME -->
        <path d="M360 218 C335 258 425 258 400 218"
              fill="none" stroke="#344054" stroke-width="1.6"
              marker-end="url(#seta)"/>

        <!-- Modos operacionais -->
        <g fill="#EFF6FF" stroke="#3666A0" stroke-width="1.5">
            <rect x="300" y="35" width="160" height="54" rx="8"/>
            <rect x="50" y="250" width="160" height="54" rx="8"/>
            <rect x="550" y="250" width="160" height="54" rx="8"/>
        </g>

        <!-- Modo ALARME -->
        <rect x="300" y="164" width="160" height="54" rx="8"
              fill="#FEE4E2" stroke="#B42318" stroke-width="1.5"/>

        <!-- Nomes dos modos -->
        <g text-anchor="middle" fill="#101828"
           font-size="15" font-weight="bold">
            <text x="380" y="57">BASAL</text>
            <text x="130" y="272">BOLUS</text>
            <text x="630" y="272">SUSP</text>
            <text x="380" y="186">ALARME</text>
        </g>

        <!-- Taxas de infusão -->
        <g text-anchor="middle" font-size="13" fill="#344054">
            <text x="380" y="76">u = u_b</text>
            <text x="130" y="291">u = u_B</text>
            <text x="630" y="291">u = 0</text>
            <text x="380" y="205">Absorvente</text>
        </g>

        <!-- Rótulos das transições -->
        <g font-size="14" font-weight="bold"
           text-anchor="middle" fill="#344054">
            <text x="487" y="176">e₁</text>
            <text x="273" y="176">e₂</text>
            <text x="380" y="269">e₃</text>
            <text x="202" y="159">e₄</text>
            <text x="558" y="159">e₅</text>
            <text x="425" y="240">e₇</text>
        </g>

        <!-- Rótulos das transições de ALARME -->
        <g font-size="14" font-weight="bold" fill="#B42318">
            <text x="392" y="130">e₆</text>
            <text x="244" y="222">e₆</text>
            <text x="505" y="222">e₆</text>
        </g>

    </svg>
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Codificação do autómato como FOTS

    Representamos o autómato híbrido através de um sistema de transições de primeira ordem:

    $$
    \mathcal{S}=\langle X,\mathsf{Init},T\rangle
    $$

    Cada cópia das variáveis de estado é dada por:

    $$
    X_i=(m_i,G_i,I_i,t_i,r_i)
    $$

    O modo é representado por um inteiro e as restantes variáveis por grandezas do tipo REAL de pySMT. Os parâmetros são representados por constantes racionais exatas.

    ### 2.1. Discretização

    Aplicando o método de Euler com período de amostragem $\Delta$, obtemos:

    $$
    \begin{aligned}
    G' &= G+\Delta(r-aI)\\
    I' &= I+\Delta(u-bI)\\
    t' &= t+\Delta
    \end{aligned}
    $$

    A relação de transição é definida por:

    $$
    T(X,X')=T_{\text{temp}}(X,X')\lor T_{\text{não-temp}}(X,X')
    $$

    As transições temporizadas preservam o modo e aplicam as equações de Euler apenas quando nenhuma guarda de saída está ativa.

    As transições não temporizadas preservam $G$ e $I$, respeitando os resets definidos na alínea 1. A autotransição de ALARME preserva todas as variáveis.

    A entrada $r'$ pode assumir independentemente qualquer valor em $[0,r_{\max}]$, exceto na autotransição de ALARME.

    ### 2.2. Implementação

    A função `cria_modelo(P)` recebe os parâmetros do sistema e devolve um dicionário com as funções de criação das variáveis, inicialização e transição.

    As guardas são definidas uma única vez e reutilizadas na construção das transições discretas e na verificação da urgência.
    """)
    return


@app.cell
def _():
    # Código gerado com apoio de LLM.

    from fractions import Fraction

    from pysmt.shortcuts import (
        Symbol, Int, Real,
        And, Or, Not, Equals,
        GE, LE, GT, LT,
        Plus, Minus, Times,
        is_sat
    )

    from pysmt.typing import INT, REAL

    BASAL, BOLUS, SUSP, ALARME = range(4)

    P = {
        "Delta": 10,
        "a": Fraction("0.02"),
        "b": Fraction("0.05"),
        "u_b": 1,
        "u_B": 3,
        "r_max": Fraction("1.2"),
        "L_s": 90,
        "T_B": 30,
        "T_S": 30
    }
    return (
        ALARME,
        And,
        BASAL,
        BOLUS,
        Equals,
        Fraction,
        GE,
        GT,
        INT,
        Int,
        LE,
        LT,
        Minus,
        Not,
        Or,
        P,
        Plus,
        REAL,
        Real,
        SUSP,
        Symbol,
        Times,
        is_sat,
    )


@app.cell
def _(
    ALARME,
    And,
    BASAL,
    BOLUS,
    Equals,
    Fraction,
    GE,
    GT,
    INT,
    Int,
    LE,
    LT,
    Minus,
    Not,
    Or,
    P,
    Plus,
    REAL,
    Real,
    SUSP,
    Symbol,
    Times,
):
    # Código gerado com apoio de LLM.

    def cria_modelo(P):
        p = {k: Fraction(str(v)) for k, v in P.items()}

        D, a, b, ub, uB, rmax, Ls, TB, TS = (
            Real(p[k]) for k in (
                "Delta", "a", "b", "u_b", "u_B",
                "r_max", "L_s", "T_B", "T_S"
            )
        )

        a_b = Real(p["a"] / p["b"])
        zero = Real(0)

        # Cópias das variáveis de estado
        def X(i):
            return (
                Symbol(f"m_{i}", INT),
                Symbol(f"G_{i}", REAL),
                Symbol(f"I_{i}", REAL),
                Symbol(f"t_{i}", REAL),
                Symbol(f"r_{i}", REAL)
            )

        # Domínio da entrada não determinista
        def entrada(r):
            return And(GE(r, zero), LE(r, rmax))

        # Predicado inicial
        def init(x):
            m, G, I, t, r = x

            return And(
                Equals(m, Int(BASAL)),
                GE(G, Real(100)),
                LE(G, Real(180)),
                GE(I, zero),
                LE(I, Real(20)),
                Equals(t, zero),
                entrada(r)
            )

        # Guardas: (condição, destino, reset do relógio)
        def guardas(x):
            m, G, I, t, r = x

            basal = Equals(m, Int(BASAL))
            bolus = Equals(m, Int(BOLUS))
            susp = Equals(m, Int(SUSP))

            Gp = Minus(G, Times(a_b, I))

            return [
                # e1: BASAL -> SUSP
                (And(basal, LT(Gp, Ls)), SUSP, True),

                # e2: BASAL -> BOLUS
                (And(basal, GT(G, Real(180)), GE(Gp, Ls)),
                 BOLUS, True),

                # e3: BOLUS -> SUSP
                (And(bolus, LT(Gp, Ls)), SUSP, True),

                # e4: BOLUS -> BASAL
                (And(bolus, Or(GE(t, TB), LE(G, Real(140)))),
                 BASAL, False),

                # e5: SUSP -> BASAL
                (And(susp, GT(G, Real(100)), GE(t, TS)),
                 BASAL, False),

                # e6: modos operacionais -> ALARME
                (And(
                    Or(basal, bolus, susp),
                    Or(LT(G, Real(50)), GT(G, Real(300)))
                ), ALARME, False)
            ]

        # Relações temporizada e não temporizada
        def partes(x, y):
            m, G, I, t, r = x
            mp, Gp, Ip, tp, rp = y

            regras = guardas(x)
            dominio_r = And(entrada(r), entrada(rp))

            # Transições discretas urgentes
            discretas = [
                And(
                    guarda,
                    Equals(mp, Int(destino)),
                    Equals(tp, zero if reset else t)
                )
                for guarda, destino, reset in regras
            ]

            # e7: autotransição de imobilidade em ALARME
            discretas.append(
                And(
                    Equals(m, Int(ALARME)),
                    Equals(mp, m),
                    Equals(tp, t),
                    Equals(rp, r)
                )
            )

            nao_temporizada = And(
                dominio_r,
                Equals(Gp, G),
                Equals(Ip, I),
                Or(discretas)
            )

            # Taxa de infusão e evolução da insulina por modo
            fluxos = [
                And(
                    Equals(m, Int(modo)),
                    Equals(
                        Ip,
                        Plus(I, Times(D, Minus(u, Times(b, I))))
                    )
                )
                for modo, u in (
                    (BASAL, ub),
                    (BOLUS, uB),
                    (SUSP, zero)
                )
            ]

            # Passo de Euler, permitido apenas sem guardas ativas
            temporizada = And(
                dominio_r,
                Equals(mp, m),
                Not(Or([guarda for guarda, _, _ in regras])),
                Equals(
                    Gp,
                    Plus(G, Times(D, Minus(r, Times(a, I))))
                ),
                Equals(tp, Plus(t, D)),
                Or(fluxos)
            )

            return temporizada, nao_temporizada

        # Relação de transição global
        def T(x, y):
            return Or(partes(x, y))

        return {
        "X": X,
        "init": init,
        "T": T,
        "guardas": guardas
    }


    modelo = cria_modelo(P)
    return cria_modelo, modelo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.3. Validação do modelo

    A codificação do FOTS é validada através de consultas SMT que abrangem a inicialização, a dinâmica de Euler, as guardas, os resets, a urgência, o não determinismo, o comportamento absorvente de ALARME e a parametrização.

    As consultas são comparadas automaticamente com os resultados esperados de satisfabilidade. Estes testes verificam a codificação do modelo, não constituindo uma prova das propriedades de segurança.
    """)
    return


@app.cell
def _(
    ALARME,
    And,
    BASAL,
    BOLUS,
    Equals,
    Fraction,
    Int,
    Not,
    P,
    Real,
    SUSP,
    cria_modelo,
    is_sat,
    mo,
    modelo,
):
    # Código gerado com apoio de LLM.

    def fixar_estado(x, valores):
        return And(
            Equals(x[0], Int(valores[0])),
            And([
                Equals(var, Real(Fraction(str(valor))))
                for var, valor in zip(x[1:], valores[1:])
            ])
        )


    _x = modelo["X"](0)
    _y = modelo["X"](1)
    _T = modelo["T"](_x, _y)

    # Testes do predicado inicial
    _iniciais = [
        ("Estado inicial válido", (BASAL, 100, 20, 0, 0), True),
        ("Glicose inicial inválida", (BASAL, 99, 20, 0, 0), False),
        ("Modo inicial inválido", (BOLUS, 150, 10, 0, 0), False)
    ]

    _testes = [
        (
            nome,
            And(modelo["init"](_x), fixar_estado(_x, estado)),
            esperado
        )
        for nome, estado, esperado in _iniciais
    ]

    # Transições: (descrição, origem, destino, resultado esperado)
    _casos = [
        # Dinâmica de Euler
        ("Euler BASAL",
         (BASAL, 100, 20, 0, 0),
         (BASAL, 96, 20, 10, "1.2"), True),

        ("Euler BOLUS",
         (BOLUS, 210, 0, 0, "0.5"),
         (BOLUS, 215, 30, 10, 0), True),

        ("Euler SUSP",
         (SUSP, 110, 20, 20, "0.5"),
         (SUSP, 111, 10, 30, 0), True),

        ("Euler incorreto",
         (BASAL, 100, 20, 0, 0),
         (BASAL, 97, 20, 10, 0), False),

        # Mudanças de modo e resets
        ("BASAL -> SUSP",
         (BASAL, 96, 20, 10, 0),
         (SUSP, 96, 20, 0, "1.2"), True),

        ("BASAL -> BOLUS",
         (BASAL, 181, 20, 40, 0),
         (BOLUS, 181, 20, 0, 0), True),

        ("Reset incorreto",
         (BASAL, 181, 20, 40, 0),
         (BOLUS, 181, 20, 40, 0), False),

        # Duas guardas simultaneamente ativas
        ("BOLUS -> SUSP",
         (BOLUS, 105, 45, 30, 0),
         (SUSP, 105, 45, 0, 0), True),

        ("BOLUS -> BASAL",
         (BOLUS, 105, 45, 30, 0),
         (BASAL, 105, 45, 30, 0), True),

        ("SUSP -> BASAL",
         (SUSP, 111, 10, 30, 0),
         (BASAL, 111, 10, 30, 0), True),

        # Urgência
        ("Urgência BASAL",
         (BASAL, 96, 20, 10, 0),
         (BASAL, 92, 20, 20, 0), False),

        ("Urgência BOLUS",
         (BOLUS, 210, 30, 30, 0),
         (BOLUS, 204, 45, 40, 0), False),

        ("Urgência SUSP",
         (SUSP, 111, 10, 30, 0),
         (SUSP, 109, 5, 40, 0), False),

        ("Urgência ALARME",
         (SUSP, 49, 20, 0, 0),
         (SUSP, 45, 10, 10, 0), False),

        # Entrada em ALARME a partir dos três modos
        ("BASAL -> ALARME",
         (BASAL, 49, 20, 10, 0),
         (ALARME, 49, 20, 10, 0), True),

        ("BOLUS -> ALARME",
         (BOLUS, 301, 0, 10, 0),
         (ALARME, 301, 0, 10, 0), True),

        ("SUSP -> ALARME",
         (SUSP, 301, 0, 10, 0),
         (ALARME, 301, 0, 10, 0), True),

        ("Autotransição ALARME",
         (ALARME, 49, 20, 10, "0.5"),
         (ALARME, 49, 20, 10, "0.5"), True),

        # Domínio da entrada
        ("Entrada r inválida",
         (BASAL, 100, 20, 0, "1.3"),
         (BASAL, 109, 20, 10, 0), False),

        ("Entrada r' inválida",
         (BASAL, 100, 20, 0, 0),
         (BASAL, 96, 20, 10, "1.3"), False)
    ]

    _testes.extend([
        (
            nome,
            And(_T, fixar_estado(_x, origem), fixar_estado(_y, destino)),
            esperado
        )
        for nome, origem, destino, esperado in _casos
    ])

    # Verificação simbólica da imobilidade de ALARME
    _testes.append((
        "Preservação de todas as variáveis em ALARME",
        And(
            _T,
            Equals(_x[0], Int(ALARME)),
            Not(And([Equals(v, w) for v, w in zip(_x, _y)]))
        ),
        False
    ))

    # Parametrização do limiar de suspensão
    _modelo_alterado = cria_modelo({**P, "L_s": 88})

    _testes.append((
        "Parametrização de L_s",
        And(
            _modelo_alterado["T"](_x, _y),
            fixar_estado(_x, (BASAL, 96, 20, 10, 0)),
            fixar_estado(_y, (BASAL, 92, 20, 20, 0))
        ),
        True
    ))

    # Execução comum dos testes
    for _nome, _formula, _esperado in _testes:
        _resultado = is_sat(_formula, solver_name="z3")

        assert _resultado == _esperado, (
            f"{_nome}: esperado {_esperado}, obtido {_resultado}"
        )

    mo.md(f"**Validação concluída:** {len(_testes)} testes passaram.")
    return (fixar_estado,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Bounded Model Checking

    O Bounded Model Checking (BMC) procura contraexemplos a uma propriedade num número limitado de transições.

    Para cada comprimento $k$, verifica-se a satisfabilidade da fórmula:

    $$
    \mathsf{Init}(X_0)\land
    \bigwedge_{i=0}^{k-1}T(X_i,X_{i+1})
    \land\neg prop(X_k)
    $$

    A procura começa em $k=0$ e termina quando é encontrado um contraexemplo ou quando todas as consultas até ao limite $K$ são insatisfazíveis.

    Utilizamos uma abordagem incremental, mantendo as transições anteriores no solver e acrescentando apenas uma nova transição em cada iteração. As operações `push` e `pop` permitem testar temporariamente a negação da propriedade.

    Os contraexemplos encontrados são validados automaticamente, verificando a inicialização, a relação de transição e a urgência das transições discretas.

    A ausência de contraexemplos até $K$ não constitui uma prova de segurança para um número arbitrário de transições.
    """)
    return


@app.cell
def _():
    from time import perf_counter
    from pysmt.shortcuts import Solver
    from pysmt.exceptions import SolverReturnedUnknownResultError


    return Solver, SolverReturnedUnknownResultError, perf_counter


@app.cell
def _(And, BASAL, BOLUS, Or, SUSP, fixar_estado, is_sat, mo):
    # Código gerado com apoio de LLM.

    def validar_traco(modelo, traco):
        x = modelo["X"](0)
        y = modelo["X"](1)

        assert traco, "Traço vazio"

        # Verificar o estado inicial
        assert is_sat(
            And(modelo["init"](x), fixar_estado(x, traco[0])),
            solver_name="z3"
        ), "Estado inicial inválido"

        T = modelo["T"](x, y)

        guardas_ativas = Or([
            guarda for guarda, _, _ in modelo["guardas"](x)
        ])

        for i, (origem, destino) in enumerate(zip(traco, traco[1:])):
            origem_fixa = fixar_estado(x, origem)
            estados = And(origem_fixa, fixar_estado(y, destino))

            # Verificar a urgência nos passos temporizados
            if origem[0] == destino[0] and origem[0] in (BASAL, BOLUS, SUSP):
                assert not is_sat(
                    And(origem_fixa, guardas_ativas),
                    solver_name="z3"
                ), f"Violação da urgência no passo {i}"

            # Verificar a relação de transição
            assert is_sat(
                And(estados, T),
                solver_name="z3"
            ), f"Transição inválida: {i} -> {i+1}"


    def apresentar_traco(traco):
        modos = ("BASAL", "BOLUS", "SUSP", "ALARME")

        linhas = [
            "| Passo | Modo | G | I | t | r |",
            "|---:|---|---:|---:|---:|---:|"
        ]

        for i, (m, G, I, t, r) in enumerate(traco):
            linhas.append(
                f"| {i} | {modos[m]} | {G} | {I} | {t} | {r} |"
            )

        return mo.md("\n".join(linhas))


    return apresentar_traco, validar_traco


@app.cell
def _(Fraction, Not, Solver, SolverReturnedUnknownResultError, validar_traco):
    # Código gerado com apoio de LLM.

    def bmc(modelo, prop, K):
        if K < 0:
            raise ValueError("K deve ser não negativo")

        X = modelo["X"]
        estados = [X(0)]

        with Solver(name="z3", incremental=True) as solver:
            solver.add_assertion(modelo["init"](estados[0]))

            for k in range(K + 1):
                # Acrescentar uma nova transição
                if k > 0:
                    estados.append(X(k))
                    solver.add_assertion(
                        modelo["T"](estados[k-1], estados[k])
                    )

                # Procurar uma violação da propriedade
                solver.push()
                solver.add_assertion(Not(prop(estados[k])))

                try:
                    resultado = solver.solve()
                except SolverReturnedUnknownResultError as erro:
                    raise RuntimeError(
                        f"BMC inconclusivo para k={k}: UNKNOWN"
                    ) from erro

                if resultado:
                    # Extrair valores exatos antes de remover a consulta
                    traco = [
                        tuple(
                            int(solver.get_py_value(v)) if j == 0
                            else Fraction(str(solver.get_py_value(v)))
                            for j, v in enumerate(estado)
                        )
                        for estado in estados
                    ]

                    solver.pop()

                    validar_traco(modelo, traco)
                    return k, traco

                solver.pop()

        return None


    return (bmc,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.1. Verificação das propriedades de segurança

    Pretende-se verificar as seguintes propriedades até 20 transições:

    - Ausência de hipoglicemia:

    $$
    P_1(X)\equiv G\geq70
    $$

    - Inalcançabilidade do modo ALARME:

    $$
    P_2(X)\equiv m\neq\text{ALARME}
    $$

    As propriedades são verificadas separadamente, registando-se o resultado e o tempo de execução de cada verificação.
    """)
    return


@app.cell
def _(
    ALARME,
    Equals,
    GE,
    Int,
    Not,
    Real,
    apresentar_traco,
    bmc,
    mo,
    modelo,
    perf_counter,
):
    # Código gerado com apoio de LLM.

    def prop_glicose(x):
        return GE(x[1], Real(70))


    def prop_alarme(x):
        return Not(Equals(x[0], Int(ALARME)))


    resultados_bmc = {}

    for _nome, _prop in (
        ("Glicose >= 70", prop_glicose),
        ("ALARME inalcançável", prop_alarme)
    ):
        _inicio = perf_counter()
        _resultado = bmc(modelo, _prop, 20)
        _tempo = perf_counter() - _inicio

        resultados_bmc[_nome] = (_resultado, _tempo)


    _linhas = [
        "| Propriedade | Resultado | Tempo (s) |",
        "|---|---|---:|"
    ]

    _saidas = []

    for _nome, (_resultado, _tempo) in resultados_bmc.items():
        if _resultado is None:
            _descricao = "UNSAT até 20 transições"
        else:
            _k, _traco = _resultado
            _descricao = f"SAT (k={_k})"

            _saidas.extend([
                mo.md(f"**Contraexemplo: {_nome}**"),
                apresentar_traco(_traco)
            ])

        _linhas.append(
            f"| {_nome} | {_descricao} | {_tempo:.4f} |"
        )

    mo.vstack([mo.md("\n".join(_linhas))] + _saidas)
    return prop_alarme, prop_glicose


@app.cell
def _(Equals, Int, Not, SUSP, apresentar_traco, bmc, mo, modelo):
    # Código gerado com apoio de LLM.

    # Propriedade de teste deliberadamente falsa
    _resultado_teste = bmc(
        modelo,
        lambda x: Not(Equals(x[0], Int(SUSP))),
        5
    )

    assert _resultado_teste is not None, (
        "O BMC não encontrou o contraexemplo esperado"
    )

    _k_teste, _traco_teste = _resultado_teste

    assert _k_teste == 2, "Comprimento inesperado do contraexemplo"
    assert len(_traco_teste) == _k_teste + 1
    assert _traco_teste[-1][0] == SUSP

    mo.vstack([
        mo.md(
            "### 3.2. Teste de extração e validação de traços\n\n"
            "Propriedade auxiliar: o modo SUSP nunca é alcançado.\n\n"
            f"**Contraexemplo encontrado e validado: "
            f"{_k_teste} transições.**"
        ),
        apresentar_traco(_traco_teste)
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. k-indução e invariantes indutivos

    ### 4.1. k-indução

    Pretende-se demonstrar a propriedade $P(X)\equiv G\geq70$ através de k-indução.

    O caso base verifica a propriedade em todos os estados alcançáveis até $k-1$ transições, reutilizando o BMC da alínea anterior.

    O passo indutivo verifica a insatisfabilidade de:

    $$
    \bigwedge_{i=0}^{k-1}
    \left(P(X_i)\land T(X_i,X_{i+1})\right)
    \land\neg P(X_k)
    $$

    A propriedade é demonstrada quando ambas as verificações são insatisfazíveis.

    Ao contrário do caso base, o passo indutivo não exige que o primeiro estado satisfaça o predicado inicial. Assim, um contraexemplo de indução pode conter estados inalcançáveis a partir da inicialização do sistema.

    Em SUSP, apesar de a infusão estar interrompida, a insulina residual continua a atuar. Para $r=0$, a dinâmica é dada por $G'=G-0,2I$. Assim, um estado com $G=70$ e $I>0$ pode evoluir para $G'<70$. A hipótese indutiva $G\geq70$ não estabelece uma relação suficiente entre a glicose e a insulina ativa, admitindo estados que permitem violar a propriedade. Isto motiva a construção de um invariante mais forte baseado na glicose prevista.

    Consideram-se os valores $k\in\{1,3,5\}$, de modo a analisar a indução simples e o efeito do aumento da hipótese indutiva.
    """)
    return


@app.cell
def _(Fraction, Not, Solver, SolverReturnedUnknownResultError, bmc):
    # Código gerado com apoio de LLM

    def k_inducao(modelo, prop, k):
        if k < 1:
            raise ValueError("k deve ser positivo")

        # Caso base: estados alcançáveis até k-1 transições
        cex_base = bmc(modelo, prop, k - 1)

        # Passo indutivo: sem predicado inicial
        X = modelo["X"]
        estados = [X(i) for i in range(k + 1)]

        cex_inducao = None

        with Solver(name="z3") as solver:
            for i in range(k):
                solver.add_assertion(prop(estados[i]))
                solver.add_assertion(
                    modelo["T"](estados[i], estados[i + 1])
                )

            solver.add_assertion(Not(prop(estados[k])))

            try:
                sat = solver.solve()
            except SolverReturnedUnknownResultError as erro:
                raise RuntimeError(
                    f"Passo indutivo inconclusivo para k={k}: UNKNOWN"
                ) from erro

            if sat:
                cex_inducao = [
                    tuple(
                        int(solver.get_py_value(v)) if j == 0
                        else Fraction(str(solver.get_py_value(v)))
                        for j, v in enumerate(estado)
                    )
                    for estado in estados
                ]

        return {
            "base": "UNSAT" if cex_base is None else "SAT",
            "passo": "SAT" if sat else "UNSAT",
            "cex_base": cex_base,
            "cex_inducao": cex_inducao
        }


    return (k_inducao,)


@app.cell
def _(apresentar_traco, k_inducao, mo, modelo, perf_counter, prop_glicose):
    # Código gerado com apoio de LLM.

    resultados_inducao = {}

    for _k in (1, 3, 5):
        _inicio = perf_counter()
        _resultado = k_inducao(modelo, prop_glicose, _k)
        _tempo = perf_counter() - _inicio

        resultados_inducao[_k] = (_resultado, _tempo)


    _linhas = [
        "| k | Caso base | Passo indutivo | Tempo (s) |",
        "|---:|---|---|---:|"
    ]

    _saidas = []

    for _k, (_resultado, _tempo) in resultados_inducao.items():
        _linhas.append(
            f"| {_k} | {_resultado['base']} | "
            f"{_resultado['passo']} | {_tempo:.4f} |"
        )

        if _resultado["cex_base"] is not None:
            _j, _traco = _resultado["cex_base"]

            _saidas.extend([
                mo.md(f"**Contraexemplo alcançável (k={_k}, j={_j})**"),
                apresentar_traco(_traco)
            ])

        if _resultado["cex_inducao"] is not None:
            _saidas.extend([
                mo.md(f"**Contraexemplo de indução (k={_k})**"),
                apresentar_traco(_resultado["cex_inducao"])
            ])

    mo.vstack([mo.md("\n".join(_linhas))] + _saidas)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 4.2. Construção do invariante indutivo

    A propriedade $G\geq70$ não relaciona a glicose com a insulina ativa. Para fortalecer a hipótese indutiva, estudamos a evolução da glicose prevista:

    $$
    \begin{aligned}
    G_p' &= G'-\frac{a}{b}I'\\
    &=G+\Delta(r-aI)
    -\frac{a}{b}\left(I+\Delta(u-bI)\right)\\
    &=G_p+\Delta\left(r-\frac{a}{b}u\right)
    \end{aligned}
    $$

    Com os parâmetros originais, obtemos:

    | Modo | Evolução de $G_p$ | Variação possível |
    |---|---|---|
    | BASAL | $G_p'=G_p+10r-4$ | $[-4,8]$ |
    | BOLUS | $G_p'=G_p+10r-12$ | $[-12,0]$ |
    | SUSP | $G_p'=G_p+10r$ | $[0,12]$ |

    Nas transições não temporizadas, $G_p$ permanece inalterado.

    #### Limites da insulina ativa

    A evolução da insulina é dada por:

    $$
    I'=0,5I+10u
    $$

    Como $0\leq u\leq3$ e inicialmente $0\leq I\leq20$, podemos estabelecer o limite:

    $$
    0\leq I\leq60
    $$

    Este intervalo é preservado, pois $0\leq I'\leq0,5(60)+30=60$.

    #### Limite inferior da glicose prevista

    Inicialmente, $G_p\geq100-0,4(20)=92$.

    Nos modos BASAL e BOLUS, um passo temporizado exige $G_p\geq90$. A diminuição máxima de $G_p$ é de 4 e 12 unidades, respetivamente. Em SUSP, a glicose prevista nunca diminui.

    Assim, propomos o limite global:

    $$
    G_p\geq90-12=78
    $$

    #### Limite superior da glicose prevista

    Em BASAL, um passo temporizado exige $G\leq180$. Como $I\geq0$, temos $G_p\leq180$, pelo que:

    $$
    G_p'\leq180+8=188
    $$

    Em BOLUS, $G_p'\leq G_p$, preservando este limite.

    Na entrada em SUSP, verifica-se $G_p<90$ e o relógio é reiniciado. Como $G_p$ cresce no máximo $1,2$ unidades por minuto, obtemos a condição:

    $$
    m=\text{SUSP}\Rightarrow G_p\leq90+1,2t
    $$

    Esta condição é preservada durante os passos temporizados em SUSP:

    $$
    G_p'\leq90+1,2t+12=90+1,2t'
    $$

    A evolução temporal em SUSP exige ainda $G\leq100\lor t<30$.

    - Se $G\leq100$, então $G_p'\leq112$.
    - Se $t<30$, então $G_p'<90+1,2(30)+12=138$.

    Em ambos os casos é preservado o limite global $G_p\leq188$.

    #### Candidato a invariante

    Reunindo as condições anteriores, propomos:

    $$
    \begin{aligned}
    Inv(X)\equiv{}&
    0\leq I\leq60\\
    &\land78\leq G_p\leq188\\
    &\land(m=\text{SUSP}\Rightarrow G_p\leq90+1,2t)\\
    &\land m\neq\text{ALARME}
    \end{aligned}
    $$

    Como $G=G_p+0,4I$, os limites anteriores implicam:

    $$
    78\leq G\leq188+0,4(60)=212
    $$

    Este intervalo garante $G\geq70$ e impede a ativação da guarda de entrada em ALARME. A exclusão explícita desse modo no invariante permite demonstrar a sua inalcançabilidade por indução.

    ### 4.3. Verificação do invariante

    A validade do candidato é verificada através da insatisfabilidade de:

    | Condição | Fórmula |
    |---|---|
    | Inicialização | $\mathsf{Init}(X)\land\neg Inv(X)$ |
    | Preservação | $Inv(X)\land T(X,X')\land\neg Inv(X')$ |
    | Implicação de $P_1$ | $Inv(X)\land\neg P_1(X)$ |
    | Implicação de $P_2$ | $Inv(X)\land\neg P_2(X)$ |

    A inicialização e a preservação são comuns às duas propriedades, sendo verificadas apenas uma vez.
    """)
    return


@app.cell
def _(
    ALARME,
    And,
    Equals,
    Fraction,
    GE,
    Int,
    LE,
    Minus,
    Not,
    Or,
    Plus,
    Real,
    SUSP,
    Solver,
    SolverReturnedUnknownResultError,
    Times,
    prop_alarme,
    prop_glicose,
):
    # Código gerado com apoio de LLM

    def invariante(x):
        m, G, I, t, r = x

        Gp = Minus(G, Times(Real(Fraction("0.4")), I))

        return And(
            # Limites da insulina ativa
            GE(I, Real(0)),
            LE(I, Real(60)),

            # Limites da glicose prevista
            GE(Gp, Real(78)),
            LE(Gp, Real(188)),

            # Relação entre Gp e t no modo SUSP
            Or(
                Not(Equals(m, Int(SUSP))),
                LE(
                    Gp,
                    Plus(Real(90), Times(Real(Fraction("1.2")), t))
                )
            ),

            # Exclusão do modo ALARME
            Not(Equals(m, Int(ALARME)))
        )


    def e_invariante(modelo, inv):
        x = modelo["X"](0)
        y = modelo["X"](1)

        # Fórmulas cuja insatisfabilidade se pretende verificar
        consultas = [
            (
                "Inicialização",
                And(modelo["init"](x), Not(inv(x))),
                [x]
            ),
            (
                "Preservação",
                And(inv(x), modelo["T"](x, y), Not(inv(y))),
                [x, y]
            ),
            (
                "Implicação de G >= 70",
                And(inv(x), Not(prop_glicose(x))),
                [x]
            ),
            (
                "Implicação de ALARME inalcançável",
                And(inv(x), Not(prop_alarme(x))),
                [x]
            )
        ]

        resultados = {}

        for nome, formula, estados in consultas:
            cex = None

            with Solver(name="z3") as solver:
                solver.add_assertion(formula)

                try:
                    sat = solver.solve()
                except SolverReturnedUnknownResultError:
                    resultados[nome] = ("UNKNOWN", None)
                    continue

                if sat:
                    cex = [
                        tuple(
                            int(solver.get_py_value(v)) if j == 0
                            else Fraction(str(solver.get_py_value(v)))
                            for j, v in enumerate(estado)
                        )
                        for estado in estados
                    ]

            resultados[nome] = ("SAT" if sat else "UNSAT", cex)

        return resultados

    return e_invariante, invariante


@app.cell
def _(apresentar_traco, e_invariante, invariante, mo, modelo, perf_counter):
    # Código gerado com apoio de LLM.

    _inicio = perf_counter()
    resultados_invariante = e_invariante(modelo, invariante)
    _tempo = perf_counter() - _inicio

    _linhas = [
        "| Condição | Resultado SMT | Verificação |",
        "|---|---|---|"
    ]

    _saidas = []

    _interpretacao = {
        "Inicialização":
            "Existe um estado inicial que não satisfaz o invariante.",

        "Preservação":
            "Existe uma transição que parte de um estado que satisfaz "
            "o invariante e termina num estado que o viola.",

        "Implicação de G >= 70":
            "O invariante admite um estado com glicose inferior a 70.",

        "Implicação de ALARME inalcançável":
            "O invariante admite um estado no modo ALARME."
    }

    for _nome, (_resultado, _cex) in resultados_invariante.items():
        _estado = {
            "UNSAT": "Válida",
            "SAT": "Inválida",
            "UNKNOWN": "Inconclusiva"
        }[_resultado]

        _linhas.append(f"| {_nome} | {_resultado} | {_estado} |")

        if _cex is not None:
            _saidas.extend([
                mo.md(
                    f"**Contraexemplo — {_nome}**\n\n"
                    f"{_interpretacao[_nome]}"
                ),
                apresentar_traco(_cex)
            ])

    if all(
        resultado == "UNSAT"
        for resultado, _ in resultados_invariante.values()
    ):
        _conclusao = (
            "O candidato é um invariante indutivo que demonstra "
            "ambas as propriedades de segurança para qualquer "
            "número de transições."
        )
    elif any(
        resultado == "SAT"
        for resultado, _ in resultados_invariante.values()
    ):
        _conclusao = (
            "O candidato falhou pelo menos uma condição. "
            "É necessário analisar os contraexemplos."
        )
    else:
        _conclusao = "A verificação do invariante é inconclusiva."

    mo.vstack([
        mo.md("\n".join(_linhas)),
        mo.md(f"**Tempo total:** {_tempo:.4f} s")
    ] + _saidas + [
        mo.md(f"**Conclusão:** {_conclusao}")
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. Vivacidade limitada

    Considera-se o cenário pós-refeição, com um estado inicial diferente do utilizado nas verificações anteriores:

    $$
    m=\text{BOLUS}\land G=210\land I=0
    \land t=0\land 0\leq r\leq0,5
    $$

    Pretende-se determinar o comprimento máximo de um traço em que todos os estados satisfazem $G>180$ e o respetivo tempo decorrido.

    ### 5.1. Análise do comportamento

    O limite $0\leq I\leq60$ continua a ser preservado pela dinâmica da insulina. Enquanto $G>180$, temos:

    $$
    G_p=G-0,4I>156>90
    $$

    Assim, não é possível entrar em SUSP. Enquanto ALARME não for atingido, todos os passos temporizados ocorrem em BOLUS. Após três passos de Euler, ocorre a sequência instantânea BOLUS → BASAL → BOLUS, reiniciando o relógio.

    Designando por $n$ o número de transições temporizadas:

    $$
    I_{n+1}=0,5I_n+30
    $$

    Como $I_0=0$, obtemos:

    $$
    I_n=60(1-2^{-n})
    $$

    Utilizando $r\leq0,5$:

    $$
    G_{n+1}\leq G_n+5-0,2I_n
    =G_n-7+12\cdot2^{-n}
    $$

    Consequentemente:

    $$
    G_n\leq210-7n+24(1-2^{-n})
    $$

    Este majorante, atingível com $r=0,5$ em todos os passos temporizados, nunca ultrapassa 215. As transições discretas preservam $G$, pelo que ALARME não pode ser atingido enquanto $G>180$. A sua autotransição não permite, portanto, prolongar estes traços.

    Para um prefixo admissível com $n$ passos temporizados, o comprimento máximo é:

    $$
    \ell_{\max}(n)=n+2\left\lfloor\frac{n}{3}\right\rfloor
    $$

    Como esta expressão é estritamente crescente, maximizar o comprimento do traço permite, neste cenário, maximizar o tempo decorrido.

    O majorante da glicose satisfaz:

    $$
    G_7\leq184,8125,\qquad
    G_8\leq177,90625
    $$

    Assim, a análise matemática estabelece sete passos temporizados como máximo, limite atingível com a entrada máxima de glicose.

    ### 5.2. Verificação incremental

    Para cada comprimento $k$, verifica-se a satisfabilidade de:

    $$
    \mathsf{Init}_{\text{refeição}}(X_0)
    \land
    \bigwedge_{i=0}^{k-1}T(X_i,X_{i+1})
    \land
    \bigwedge_{i=0}^{k}(G_i>180)
    $$

    As restrições são acumuladas no solver até ser obtido UNSAT. O último traço satisfazível possui comprimento máximo, uma vez que qualquer traço mais longo teria um prefixo do comprimento rejeitado.

    O tempo decorrido é calculado por $n\Delta$, contando apenas as transições temporizadas.

    Distingue-se a última amostragem com $G>180$ da primeira amostragem com $G\leq180$. O instante exato de passagem pelo limiar entre amostragens não é determinado pelo modelo discreto.
    """)
    return


@app.cell
def _(And, BOLUS, Equals, Fraction, GE, Int, LE, P, Real, cria_modelo):
    # Código gerado com apoio de LLM.

    P_pos_refeicao = {
        **P,
        "r_max": Fraction("0.5")
    }

    modelo_pos_refeicao = cria_modelo(P_pos_refeicao)

    modelo_pos_refeicao["init"] = lambda x: And(
        Equals(x[0], Int(BOLUS)),
        Equals(x[1], Real(210)),
        Equals(x[2], Real(0)),
        Equals(x[3], Real(0)),
        GE(x[4], Real(0)),
        LE(x[4], Real(P_pos_refeicao["r_max"]))
    )
    return P_pos_refeicao, modelo_pos_refeicao


@app.cell
def _(
    BASAL,
    BOLUS,
    Fraction,
    GT,
    Real,
    SUSP,
    Solver,
    SolverReturnedUnknownResultError,
    validar_traco,
):
    # Código gerado com apoio de LLM.

    def vivacidade_limitada(modelo):
        X = modelo["X"]
        estados = [X(0)]
        ultimo_traco = None

        with Solver(name="z3", incremental=True) as solver:
            solver.add_assertion(modelo["init"](estados[0]))
            solver.add_assertion(GT(estados[0][1], Real(180)))

            k = 0

            while True:
                try:
                    sat = solver.solve()
                except SolverReturnedUnknownResultError as erro:
                    raise RuntimeError(
                        f"Vivacidade inconclusiva para k={k}: UNKNOWN"
                    ) from erro

                if not sat:
                    break

                # Guardar o último traço satisfazível
                ultimo_traco = [
                    tuple(
                        int(solver.get_py_value(v)) if j == 0
                        else Fraction(str(solver.get_py_value(v)))
                        for j, v in enumerate(estado)
                    )
                    for estado in estados
                ]

                # Prolongar o traço com mais uma transição
                k += 1
                estados.append(X(k))

                solver.add_assertion(
                    modelo["T"](estados[k-1], estados[k])
                )

                solver.add_assertion(
                    GT(estados[k][1], Real(180))
                )

        if ultimo_traco is None:
            raise ValueError("Não existe estado inicial com G > 180")

        # Validar o traço relativamente ao modelo pós-refeição
        validar_traco(modelo, ultimo_traco)

        assert all(estado[1] > 180 for estado in ultimo_traco), (
            "O traço contém um estado com G <= 180"
        )

        # Contar apenas as transições temporizadas
        n_temp = sum(
            origem[0] == destino[0]
            and origem[0] in (BASAL, BOLUS, SUSP)
            for origem, destino in zip(
                ultimo_traco, ultimo_traco[1:]
            )
        )

        return len(ultimo_traco) - 1, n_temp, ultimo_traco

    return (vivacidade_limitada,)


@app.cell
def _(
    P_pos_refeicao,
    apresentar_traco,
    mo,
    modelo_pos_refeicao,
    perf_counter,
    vivacidade_limitada,
):
    # Código gerado com apoio de LLM.

    _inicio = perf_counter()

    resultado_vivacidade = vivacidade_limitada(
        modelo_pos_refeicao
    )

    _tempo = perf_counter() - _inicio

    _k, _n_temp, _traco = resultado_vivacidade

    _delta = P_pos_refeicao["Delta"]
    _ultimo_instante = _n_temp * _delta
    _primeira_amostragem = (_n_temp + 1) * _delta

    mo.vstack([
        mo.md(f"""
    ### 5.3. Resultados

    | Grandeza | Resultado |
    |---|---:|
    | Comprimento máximo do traço | {_k} |
    | Número de estados | {len(_traco)} |
    | Transições temporizadas | {_n_temp} |
    | Transições não temporizadas | {_k - _n_temp} |
    | Primeira consulta UNSAT | k = {_k + 1} |
    | Última amostragem com G > 180 | {_ultimo_instante} min |
    | Primeira amostragem com G ≤ 180, no pior caso | {_primeira_amostragem} min |
    | Tempo de execução | {_tempo:.4f} s |

    **Traço máximo encontrado e validado:**
    """),
        apresentar_traco(_traco),
        mo.md(
            f"A consulta para {_k + 1} transições é UNSAT, "
            "pelo que não existe um traço mais longo que "
            "mantenha G > 180 em todos os estados.\n\n"
            f"No pior caso, a última amostragem com hiperglicemia "
            f"ocorre aos {_ultimo_instante} minutos. "
            f"Pela análise matemática da dinâmica, na amostragem "
            f"seguinte, aos {_primeira_amostragem} minutos, "
            "a glicose já não ultrapassa 180 mg/dL."
        )
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. Alteração do limiar de suspensão

    Considera-se a alteração do limiar de suspensão para $L_s=72$, mantendo os restantes parâmetros e o predicado inicial original.

    Pretende-se verificar se o invariante da alínea 4 continua válido e procurar contraexemplos às propriedades de segurança através de BMC.

    ### 6.1. Condição de segurança

    Da alínea 4, sabemos que:

    $$
    G_p'=G_p+\Delta\left(r-\frac{a}{b}u\right)
    $$

    Nos modos BASAL e BOLUS, a urgência da suspensão exige $G_p\geq L_s$ antes de cada passo temporizado.

    Considerando $r\geq0$ e $0\leq u\leq u_B$, obtemos:

    $$
    G_p'\geq L_s-\Delta\frac{a}{b}u_B
    $$

    Em SUSP, $G_p'\geq G_p$, enquanto nas transições não temporizadas a glicose prevista permanece inalterada.

    Para preservar $G_p\geq70$, basta exigir:

    $$
    L_s-\Delta\frac{a}{b}u_B\geq70
    $$

    Consequentemente:

    $$
    \boxed{L_s\geq70+\Delta\frac{a}{b}u_B}
    $$

    Com os parâmetros originais:

    $$
    L_s\geq70+10\frac{0,02}{0,05}(3)=82
    $$

    O limiar original satisfaz esta condição, mas o limiar alterado não:

    | $L_s$ | Limite inferior deduzido | Condição satisfeita |
    |---:|---:|---|
    | 90 | 78 | Sim |
    | 72 | 60 | Não |

    A condição é suficiente para evitar hipoglicemia, assumindo $G_p\geq70$ inicialmente, entrada não negativa, $\Delta>0$, $a\geq0$, $b>0$, $0\leq u_b\leq u_B$ e preservação de $I\geq0$. Esta última é garantida pela dinâmica quando $0\leq\Delta b\leq1$ e a insulina inicial é não negativa.

    Nestas condições, $G=G_p+\frac{a}{b}I\geq G_p\geq70$.

    A condição não é necessária, pois não considera todas as restrições dos modos. Com os restantes parâmetros originais, BOLUS exige $G>140$ e, como $I\leq60$, resulta $G_p>116$ e $G_p'>104$. Em BASAL, a diminuição máxima é 4, pelo que $L_s=74$ também é suficiente para preservar $G_p\geq70$.

    Esta dedução não garante a ausência de hiperglicemia nem a inalcançabilidade de ALARME perante alterações arbitrárias dos parâmetros.

    Mantendo os restantes parâmetros originais e considerando
    $82\leq L_s\leq90$, podemos adaptar o argumento da alínea 4
    ao intervalo $70\leq G_p\leq188$.

    O limite inferior é preservado, pois $L_s-12\geq70$.
    O limite superior continua válido, uma vez que a dinâmica
    não é alterada e a entrada em SUSP continua a satisfazer
    $G_p<L_s\leq90$.

    Mantendo também $0\leq I\leq60$, obtemos:

    $$
    70\leq G=G_p+0,4I\leq212
    $$

    Assim, não ocorre hipoglicemia e a guarda de entrada em
    ALARME nunca é ativada. Como o sistema começa em BASAL,
    ambas as propriedades de segurança são satisfeitas.

    Esta conclusão é válida para o modelo discretizado com os
    restantes parâmetros originais, não sendo generalizável
    a alterações arbitrárias dos parâmetros.

    ### 6.2. Verificação do modelo alterado

    Verifica-se o invariante original sem modificar as suas condições e repetem-se as verificações BMC até 20 transições.

    Um contraexemplo à preservação do invariante não corresponde necessariamente a um estado alcançável. Em contrapartida, um contraexemplo devolvido pelo BMC representa uma violação de segurança alcançável a partir da inicialização do sistema.
    """)
    return


@app.cell
def _(
    P,
    bmc,
    cria_modelo,
    e_invariante,
    invariante,
    mo,
    perf_counter,
    prop_alarme,
    prop_glicose,
):
    # Código gerado com apoio de LLM

    # Alterar exclusivamente o limiar de suspensão
    P_ls72 = {**P, "L_s": 72}
    modelo_ls72 = cria_modelo(P_ls72)

    # Verificar o invariante original
    resultados_invariante_ls72 = e_invariante(
        modelo_ls72, invariante
    )

    # Repetir as verificações BMC
    resultados_bmc_ls72 = {}

    for _nome, _prop in (
        ("Glicose >= 70", prop_glicose),
        ("ALARME inalcançável", prop_alarme)
    ):
        _inicio = perf_counter()
        _resultado = bmc(modelo_ls72, _prop, 20)
        _tempo = perf_counter() - _inicio

        resultados_bmc_ls72[_nome] = (_resultado, _tempo)

    # Validações obrigatórias do enunciado
    assert resultados_invariante_ls72["Preservação"][0] == "SAT", (
        "Não foi confirmada a falha de preservação do invariante"
    )

    assert resultados_bmc_ls72["Glicose >= 70"][0] is not None, (
        "O BMC não encontrou uma violação de G >= 70"
    )

    mo.md(
        "**Validação concluída:** foi confirmada a falha de "
        "preservação do invariante original e encontrada uma "
        "violação de segurança alcançável."
    )
    return P_ls72, resultados_bmc_ls72, resultados_invariante_ls72


@app.cell
def _(
    Fraction,
    P_ls72,
    apresentar_traco,
    mo,
    resultados_bmc_ls72,
    resultados_invariante_ls72,
):
    # Código gerado com apoio de LLM

    # Resultados da verificação do invariante
    _linhas_inv = [
        "| Condição | Resultado SMT |",
        "|---|---|"
    ]

    for _nome, (_resultado, _) in resultados_invariante_ls72.items():
        _linhas_inv.append(f"| {_nome} | {_resultado} |")


    # Resultados do BMC
    _linhas_bmc = [
        "| Propriedade | Resultado | Tempo (s) |",
        "|---|---|---:|"
    ]

    _saidas_bmc = []

    for _nome, (_resultado, _tempo) in resultados_bmc_ls72.items():
        if _resultado is None:
            _descricao = "UNSAT até 20 transições"
        else:
            _k, _traco = _resultado
            _descricao = f"SAT (k={_k})"

            _saidas_bmc.extend([
                mo.md(f"**Contraexemplo: {_nome}**"),
                apresentar_traco(_traco)
            ])

        _linhas_bmc.append(
            f"| {_nome} | {_descricao} | {_tempo:.4f} |"
        )


    # Contraexemplo à preservação do invariante
    _cex_inv = resultados_invariante_ls72["Preservação"][1]

    _coef = (
        Fraction(str(P_ls72["a"]))
        / Fraction(str(P_ls72["b"]))
    )

    _gp_antes = _cex_inv[0][1] - _coef * _cex_inv[0][2]
    _gp_depois = _cex_inv[1][1] - _coef * _cex_inv[1][2]


    # Contraexemplo alcançável à propriedade G >= 70
    _k_erro, _traco_erro = resultados_bmc_ls72["Glicose >= 70"][0]

    _linhas_gp = [
        "| Passo | Glicose prevista (Gp) |",
        "|---:|---:|"
    ]

    for _i, (_, _G, _I, _, _) in enumerate(_traco_erro):
        _gp = _G - _coef * _I
        _linhas_gp.append(f"| {_i} | {_gp} |")


    # Valores associados ao último passo do contraexemplo
    _origem = _traco_erro[-2]
    _destino = _traco_erro[-1]

    mo.vstack([
        mo.md(
            "### 6.3. Resultados da verificação do invariante\n\n"
            + "\n".join(_linhas_inv)
        ),

        mo.md("**Contraexemplo à preservação:**"),
        apresentar_traco(_cex_inv),

        mo.md(
            f"A glicose prevista passa de {_gp_antes} para "
            f"{_gp_depois} mg/dL, violando o limite inferior "
            "Gp >= 78 do invariante original. Este contraexemplo "
            "não demonstra, isoladamente, uma violação alcançável."
        ),

        mo.md(
            "### 6.4. Resultados do BMC\n\n"
            + "\n".join(_linhas_bmc)
        ),

        *_saidas_bmc,

        mo.md(
            "### 6.5. Interpretação do contraexemplo de segurança\n\n"
            "Evolução da glicose prevista no contraexemplo:\n\n"
            + "\n".join(_linhas_gp)
        ),

        mo.md(
            "A redução do limiar permite prolongar a administração "
            "de insulina até valores inferiores de glicose prevista. "
            "Após a suspensão, a insulina ativa continua a atuar, "
            "mesmo sem nova administração.\n\n"

            f"No último passo, a entrada de glicose é {_origem[4]}, "
            f"a insulina ativa diminui de {_origem[2]} para "
            f"{_destino[2]} U e a glicose diminui de {_origem[1]} "
            f"para {_destino[1]} mg/dL.\n\n"

            f"O BMC encontrou uma violação alcançável de G >= 70 "
            f"após {_k_erro} transições. O traço foi validado "
            "relativamente ao estado inicial, à relação de "
            "transição e à urgência das guardas."
        )
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7. Extensão opcional — Hiperglicemia persistente

    Pretende-se demonstrar que uma entrada persistente de glicose superior à capacidade máxima de compensação da insulina pode conduzir ao modo ALARME.

    ### 7.1. Fundamentação matemática

    Da alínea 4, sabemos que a glicose prevista evolui segundo:

    $$
    G_p'=G_p+\Delta\left(r-\frac{a}{b}u\right)
    $$

    Como $0\leq u\leq u_B$, escolhendo $r=r_{\max}$ em todos os passos temporizados, obtemos:

    $$
    G_p'\geq G_p+\Delta\left(r_{\max}-\frac{a}{b}u_B\right)
    $$

    Se

    $$
    \boxed{r_{\max}>\frac{a}{b}u_B}
    $$

    então a glicose prevista aumenta estritamente em cada passo temporizado, mesmo com a taxa máxima de infusão.

    Mantendo os restantes parâmetros originais, consideremos um estado inicial com $G=180$ e $I=0$. Como $G_p$ começa em 180 e permanece crescente, nunca é ativada uma guarda de suspensão. Enquanto não for atingido ALARME, o controlador pode continuar a evoluir temporalmente, alternando entre BASAL e BOLUS sempre que necessário.

    Após $n$ transições temporizadas:

    $$
    G_p^{(n)}\geq180+n\Delta\left(r_{\max}-\frac{a}{b}u_B\right)
    $$

    Como $I\geq0$, temos $G\geq G_p$. Consequentemente, após um número finito de passos, $G>300$ e a transição urgente para ALARME fica disponível.

    Com os parâmetros originais:

    $$
    \frac{a}{b}u_B=\frac{0,02}{0,05}\times3=1,2
    $$

    Escolhendo $r_{\max}=3$, a glicose prevista aumenta pelo menos 18 mg/dL por passo temporizado:

    $$
    G_p^{(n)}\geq180+18n
    $$

    Assim, são suficientes, no máximo, sete passos temporizados para ultrapassar 300 mg/dL. Considerando também as mudanças instantâneas de modo, o limite de 20 transições utilizado anteriormente é suficiente para encontrar um contraexemplo.

    Esta demonstração estabelece a possibilidade de alcançar ALARME, independentemente do resultado experimental do BMC.

    ### 7.2. Verificação experimental

    Do ponto de vista clínico, no contexto deste modelo simplificado, uma entrada persistente de glicose superior à capacidade máxima de compensação da insulina provoca hiperglicemia progressiva, mesmo quando o controlador utiliza a taxa máxima de infusão.
    """)
    return


@app.cell
def _(P, apresentar_traco, bmc, cria_modelo, mo, prop_alarme):
    # Código gerado com apoio de LLM.

    P_hiper = {**P, "r_max": 3}
    modelo_hiper = cria_modelo(P_hiper)

    resultado_hiper = bmc(modelo_hiper, prop_alarme, 20)

    assert resultado_hiper is not None, "Contraexemplo esperado não encontrado."

    _k, _traco = resultado_hiper

    assert _traco[-1][1] > 300, "ALARME não foi atingido por hiperglicemia."

    mo.vstack([
        mo.md(
            f"**Resultado:** ALARME alcançado após {_k} transições, "
            f"com glicose final de {_traco[-1][1]} mg/dL. "
            "O contraexemplo foi validado automaticamente."
        ),
        apresentar_traco(_traco)
    ])
    return


if __name__ == "__main__":
    app.run()
