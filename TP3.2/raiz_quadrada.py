import marimo

__generated_with = "0.25.0"
app = marimo.App()


@app.cell
def _():
    import marimo as mo
    from z3 import And, BVAddNoOverflow, BVMulNoOverflow, BitVec, BitVecSort, BitVecVal, BoolSort, BoolVal, Const, ForAll, Function, If, Implies, Int, IntSort, IntVal, LShR, Not, Or, Solver, SolverFor, UDiv, UGE, UGT, ULE, ULT, sat, set_param, simplify, substitute, unsat

    set_param(proof=True)
    set_param(model=True)
    return (
        And,
        BVAddNoOverflow,
        BVMulNoOverflow,
        BitVec,
        BitVecSort,
        BitVecVal,
        BoolSort,
        BoolVal,
        Const,
        ForAll,
        Function,
        If,
        Implies,
        Int,
        IntSort,
        IntVal,
        Not,
        Or,
        Solver,
        SolverFor,
        UGT,
        ULE,
        ULT,
        mo,
        sat,
        set_param,
        substitute,
        unsat,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Exercício 2 — Raiz quadrada inteira

    ```text
    INPUT n
    assume 0 <= n < B
    r, s, t = 0, 1, 1
    while s <= n:
        r, t = r + 1, t + 2
        s = s + t
    OUTPUT r
    assert r^2 <= n < (r+1)^2
    ```

    As variáveis são inteiros sem sinal de `w` bits (com `w` par). Define-se $U = 2^w - 1$ e $M = 2^w$. O estado de erro é o *overflow* na soma `s + t`.

    **Organização do notebook (um bloco por pedido do enunciado):**

    | Secção | Pedido |
    |---|---|
    | 1 | CFA: locais, guardas, transformadores *weakest pre-condition*, locais `error` e `stop` |
    | 2 | Sistemas de CHCs (pré-condições e pós-condições) resolvidos com o Spacer, em `BitVec` e em `Int`, e limites encontrados |
    | 3 | Maior `B` (em função de `w`) para o qual `error` é inacessível; seguro para `B`, inseguro para `B + 1` (BMC e $k$-indução) |
    | 4 | Terminação com metodologia dos *look-aheads* (`k_lookahead`) e função variante `var` |

    **Convenção sobre os resultados do Spacer** (vale para todo o notebook): num sistema de CHCs o Spacer devolve:
    - `sat` $\rightarrow$ existe uma interpretação dos predicados (`Inv` ou `Pre`) que satisfaz as cláusulas $\Rightarrow$ `error` é **inacessível** (programa **seguro**);
    - `unsat` $\rightarrow$ existe uma derivação até à negação da propriedade $\Rightarrow$ `error` é **acessível** (programa **inseguro**, há contraexemplo);
    - `unknown` $\rightarrow$ o Spacer não concluiu (atingiu o *timeout* de 10 s ou o limite `max_unfold` sem sintetizar o invariante).
    """)
    return


@app.cell
def _(
    And,
    BVAddNoOverflow,
    BVMulNoOverflow,
    BitVec,
    BitVecVal,
    BoolVal,
    ForAll,
    Implies,
    Not,
    UGT,
    ULE,
    ULT,
    substitute,
):
    # --- 1. Estrutura do CFA ---
    CFA_LOCAIS = ["L0", "L1", "L2", "L3", "L4", "L5", "L6", "L7", "stop", "error"]
    CFA_INICIAL = "L0"
    CFA_FINAIS = {"stop", "error"}

    # --- 2. Guardas ---
    def guarda_admissao(st, B, n_bits):
        if B <= 0:
            return BoolVal(False)
        if B >= (1 << n_bits):
            return BoolVal(True)
        return ULT(st["n"], BitVecVal(B, n_bits))

    def guarda_ciclo(st):
        return ULE(st["s"], st["n"])

    def guarda_saida(st):
        return UGT(st["s"], st["n"])

    def guarda_no_overflow(st):
        return BVAddNoOverflow(st["s"], st["t"], False)

    def guarda_overflow(st):
        return Not(guarda_no_overflow(st))

    def guarda_assert(st, n_bits):
        n, r = st["n"], st["r"]
        um = BitVecVal(1, n_bits)
        r1 = r + um
        return And(
            BVMulNoOverflow(r, r, False),
            ULE(r * r, n),
            Implies(
                And(
                    BVAddNoOverflow(r, um, False),
                    BVMulNoOverflow(r1, r1, False),
                ),
                ULT(n, r1 * r1),
            ),
        )

    # --- 3. Weakest Pre-condition (wp) por local ---
    def wp_L0(st, wp_l1, n_bits):
        # INPUT n: quantificação universal sobre o novo valor de n
        n_novo = BitVec("n_novo", n_bits)
        return ForAll([n_novo], substitute(wp_l1, (st["n"], n_novo)))

    def wp_L1(st, wp_l2, B, n_bits):
        # assume 0 <= n < B
        return Implies(guarda_admissao(st, B, n_bits), wp_l2)

    def wp_L2(st, wp_l3, n_bits):
        # r, s, t = 0, 1, 1
        return substitute(
            wp_l3,
            (st["r"], BitVecVal(0, n_bits)),
            (st["s"], BitVecVal(1, n_bits)),
            (st["t"], BitVecVal(1, n_bits)),
        )

    def wp_L3(st, wp_corpo, wp_saida):
        # while s <= n: corpo (L4) | senão: saída (L6)
        return And(
            Implies(guarda_ciclo(st), wp_corpo),
            Implies(guarda_saida(st), wp_saida),
        )

    def wp_L4(st, wp_l5, n_bits):
        # r, t = r + 1, t + 2
        return substitute(
            wp_l5,
            (st["r"], st["r"] + BitVecVal(1, n_bits)),
            (st["t"], st["t"] + BitVecVal(2, n_bits)),
        )

    def wp_L5(st, wp_l3, wp_err):
        # s = s + t: se não há overflow regressa a L3; caso contrário vai para error
        return And(
            Implies(
                guarda_no_overflow(st),
                substitute(wp_l3, (st["s"], st["s"] + st["t"])),
            ),
            Implies(guarda_overflow(st), wp_err),
        )

    def wp_L6(st, wp_l7):
        # OUTPUT r
        return wp_l7

    def wp_L7(st, wp_ok, wp_err, n_bits):
        # assert r^2 <= n < (r + 1)^2
        g_assert = guarda_assert(st, n_bits)
        return And(
            Implies(g_assert, wp_ok),
            Implies(Not(g_assert), wp_err),
        )

    # Verificação de paragem/terminação
    def wp_stop(stop_val=True):
        return BoolVal(stop_val)

    def wp_error(error_val=False):
        return BoolVal(error_val)

    return (
        CFA_INICIAL,
        CFA_LOCAIS,
        guarda_admissao,
        guarda_assert,
        guarda_ciclo,
        guarda_no_overflow,
        guarda_overflow,
        guarda_saida,
    )


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. CFA do programa

    ### 1.1 Locais

    | Local | Significado |
    |---|---|
    | $L_0$ | `INPUT n` |
    | $L_1$ | `assume 0 <= n < B` |
    | $L_2$ | `r, s, t = 0, 1, 1` |
    | $L_3$ | teste do ciclo `s <= n` |
    | $L_4$ | `r, t = r + 1, t + 2` |
    | $L_5$ | `s = s + t` (ponto crítico de *overflow*) |
    | $L_6$ | `OUTPUT r` |
    | $L_7$ | `assert r^2 <= n < (r+1)^2` |
    | `stop` | terminação normal |
    | `error` | estado de erro |

    O local `error` tem **duas** arestas de entrada: o *overflow* em `s + t` (definido no enunciado como estado de erro) e a eventual violação da asserção final em $L_7$. Como a asserção é sempre satisfeita sempre que não ocorre *overflow*, a segunda aresta nunca é ativada em execuções válidas.

    As atualizações `r = r + 1` e `t = t + 2` em $L_4$ não causam *overflow* antes de $L_5$, pois o *overflow* de `s + t` ocorre sempre primeiro.

    ### 1.2 Transições (guarda)

    | Origem | Destino | Guarda |
    |---|---|---|
    | $L_0$ | $L_1$ | `INPUT n` (`n` fica arbitrário; `r, s, t` preservados) |
    | $L_1$ | $L_2$ | `guarda_admissao`: $0 \le n < B$ (`ULT(n, B)` em `BitVec`) |
    | $L_2$ | $L_3$ | `r = 0; s = 1; t = 1` |
    | $L_3$ | $L_4$ | `guarda_ciclo`: $s \le n$ (`ULE(s, n)`) |
    | $L_3$ | $L_6$ | `guarda_saida`: $s > n$ (`UGT(s, n)`) |
    | $L_4$ | $L_5$ | `r = r + 1; t = t + 2` (simultâneo) |
    | $L_5$ | $L_3$ | `guarda_no_overflow`: `BVAddNoOverflow(s, t, False)`, executa `s = s + t` |
    | $L_5$ | `error` | `guarda_overflow`: $\lnot \text{BVAddNoOverflow}(s, t, \text{False})$ (*overflow*) |
    | $L_6$ | $L_7$ | `OUTPUT r` |
    | $L_7$ | `stop` | `guarda_assert`: $r^2 \le n < (r+1)^2$ sem *overflow* nas multiplicações |
    | $L_7$ | `error` | $\lnot \text{guarda\_assert}$ |
    | `stop` | `stop` | estado terminal absorvente |
    | `error` | `error` | estado terminal absorvente |

    ### 1.3 Transformadores *weakest pre-condition* (`wp`)

    Dado um predicado pós-condição $Q$, $wp_{L_i}(Q)$ calcula a condição mais fraca antes do local $L_i$ que garante $Q$:

    | Local | Transformador no código (`wp_Li`) |
    |---|---|
    | $L_0$ (`INPUT n`) | $\forall n_{\text{novo}}.\ Q[n_{\text{novo}}/n]$ (`ForAll([n_novo], substitute(...))`) |
    | $L_1$ (`assume`) | $\text{guarda\_admissao}(st, B, w) \Rightarrow Q$ |
    | $L_2$ (inicialização) | $Q[0/r,\, 1/s,\, 1/t]$ |
    | $L_3$ (ciclo) | $(\text{guarda\_ciclo} \Rightarrow Q_{\text{corpo}}) \land (\text{guarda\_saida} \Rightarrow Q_{\text{saída}})$ |
    | $L_4$ (passo) | $Q[(r+1)/r,\, (t+2)/t]$ |
    | $L_5$ (`s = s + t`) | $(\text{guarda\_no\_overflow} \Rightarrow Q[(s+t)/s]) \land (\text{guarda\_overflow} \Rightarrow Q_{\text{err}})$ |
    | $L_6$ (`OUTPUT`) | $Q$ |
    | $L_7$ (`assert`) | $(\text{guarda\_assert} \Rightarrow Q_{\text{ok}}) \land (\lnot\text{guarda\_assert} \Rightarrow Q_{\text{err}})$ |
    | `stop` | `BoolVal(True)` |
    | `error` | `BoolVal(False)` |

    ### 1.4 Locais especiais e codificação em SOFTS (`Ts`)
    - **`error`**: representa violação de segurança (`T.Bad = (pc == loc_id["error"])`).
    - **`stop`**: representa terminação correta (`pc == loc_id["stop"]`).
    - Para transformar o CFA num sistema de transições simbólico (`Ts`), introduz-se a variável inteira `pc` com o índice de cada local e constrói-se a relação de transição global `T.Tr` como a disjunção (`Or`) de todas as arestas do autómato.
    """)
    return


@app.cell
def _(BoolVal, Const, SolverFor, sat, set_param, substitute, unsat):
    def solve_horn(chc, pp=True, q3=False, max_unfold=10, verbosity=0):
        set_param(verbose=verbosity)

        s = SolverFor('HORN')
        s.set('engine', 'spacer')
        s.set('spacer.order_children', 2)
        s.set('timeout', 10000)
        if not pp:
            s.set('xform.inline_eager', False)
            s.set('xform.inline_linear', False)
            s.set('xform.slice', False)

        if max_unfold > 0:
            s.set('spacer.max_level', max_unfold)

        if q3:
            s.set('spacer.ground_pobs', False)
            s.set('spacer.q3.use_qgen', True)

        s.add(chc)
        if verbosity > 0:
            print(s.sexpr())
        res = s.check()
        answer = None
        if res == sat:
            answer = s.model()
        elif res == unsat:
            answer = s.proof()
        return res, answer

    class Ts(object):
        def __init__(self, name='Ts'):
            self.name = name
            self._vars = []
            self._inputs = []
            self._named_vars = dict()
            self._var_names = list()
            self.Tr = BoolVal(True)
            self.Init = BoolVal(True)
            self.Bad = BoolVal(False)


        def add_var(self, sort, name=None):
            pre, post = self._new_var_name(name=name)
            v_in = Const(pre, sort)
            v_out = Const(post, sort)
            self._vars.append((v_in, v_out))
            self._var_names.append(name)
            if name is not None:
                self._named_vars[name] = (v_in, v_out) 

            return (v_in, v_out)

        def get_var(self, idx):
            if isinstance(idx, int):
                return self._vars[idx]
            elif idx in self._named_vars:
                return self._named_vars[idx]
            return None

        def get_var_name(self, idx):
            if idx < len(self._var_names):
                return self._var_names[idx]
            return None

        def get_pre_var(self, idx):
            res = self.get_var(idx)
            if res is not None:
                return res[0]
            return None

        def get_pre_vars(self, vars):
            return (self.get_pre_var(v) for v in vars.split())

        def get_post_var(self, idx):
            res = self.get_var(idx)
            if res is not None:
                return res[1]
            return None

        def add_input(self, sort, name=None):
            v = Const(self._new_input_name(name=name), sort)
            self._inputs.append(v)
            return v
        def inputs(self):
            return self._inputs
        def pre_vars(self):
            return [u for (u, v) in self._vars]
        def post_vars(self):
            return [v for (u, v) in self._vars]
        def vars(self):
            return self.pre_vars() + self.post_vars()
        def pre_post_vars(self):
            return self._vars
        def all(self):
            return self.vars() + self.inputs()
        def sig(self):
            return [v.sort() for (u, v) in self._vars]
        def to_post(self, e):
            return substitute(e, *self._vars)

        def _new_input_name(self, name=None):
            if name is not None:
                return str(name)
            else:
                return self._mk_input_name(len(self._inputs))

        def _mk_input_name(self, idx):
            return 'i_' + str(idx)

        def _new_var_name(self, name=None):
            if name is not None:
                assert name not in self._named_vars
                assert str(name) not in self._named_vars
                return str(name), str(name) + "'" 
            else:
                idx = len(self._vars)
                return self._mk_var_name(idx), self._mk_post_var_name(idx)

        def _mk_var_name(self, idx):
            return 'v_' + str(idx)
        def _mk_post_var_name(self, idx):
            return 'v_out_' + str(idx)

        def __repr__(self):
            return 'Transition System: ' + self.name + '\n' + \
                '\tInit: ' + str(self.Init) + '\n' + \
                '\tBad: ' + str(self.Bad) + '\n' + \
                '\tTr: ' + str(self.Tr)

        def __str__(self):
            return repr(self)


    return Ts, solve_horn


@app.cell
def _(
    And,
    BitVecSort,
    BitVecVal,
    BoolVal,
    CFA_INICIAL,
    CFA_LOCAIS,
    IntSort,
    IntVal,
    Not,
    Or,
    Ts,
    guarda_admissao,
    guarda_assert,
    guarda_ciclo,
    guarda_no_overflow,
    guarda_overflow,
    guarda_saida,
):
    def cfa_bitvec(n_bits, B=None):
        assert n_bits % 2 == 0 and n_bits > 0, "n_bits deve ser um inteiro par positivo"
        if B is None:
            B = ((1 << (n_bits // 2)) - 1) ** 2

        loc_id = {loc: idx for idx, loc in enumerate(CFA_LOCAIS)}
        T = Ts(f"CFA_Ts_bv{n_bits}_B{B}")

        pc_pre, pc_post = T.add_var(IntSort(), name="pc")
        n_pre, n_post = T.add_var(BitVecSort(n_bits), name="n")
        r_pre, r_post = T.add_var(BitVecSort(n_bits), name="r")
        s_pre, s_post = T.add_var(BitVecSort(n_bits), name="s")
        t_pre, t_post = T.add_var(BitVecSort(n_bits), name="t")

        st_pre = {"pc": pc_pre, "n": n_pre, "r": r_pre, "s": s_pre, "t": t_pre}
        st_post = {"pc": pc_post, "n": n_post, "r": r_post, "s": s_post, "t": t_post}

        def manter_vars(vars_lista, st_pre, st_post):
            return [st_post[v] == st_pre[v] for v in vars_lista]

        cfa_transicoes_ts = [
            # L0 -> L1: INPUT n (n_post arbitrário; r, s, t preservados)
            (
                "L0", "L1",
                And(
                    st_pre["pc"] == loc_id["L0"], st_post["pc"] == loc_id["L1"],
                    BoolVal(True),
                    *manter_vars(["r", "s", "t"], st_pre, st_post)
                ),
            ),
            # L1 -> L2: assume 0 <= n < B (guarda_admissao; todas as variáveis preservadas)
            (
                "L1", "L2",
                And(
                    st_pre["pc"] == loc_id["L1"], st_post["pc"] == loc_id["L2"],
                    guarda_admissao(st_pre, B, n_bits),
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post)
                ),
            ),
            # L2 -> L3: r, s, t = 0, 1, 1 (n preservado)
            (
                "L2", "L3",
                And(
                    st_pre["pc"] == loc_id["L2"], st_post["pc"] == loc_id["L3"],
                    BoolVal(True),
                    st_post["r"] == BitVecVal(0, n_bits), st_post["s"] == BitVecVal(1, n_bits), st_post["t"] == BitVecVal(1, n_bits),
                    *manter_vars(["n"], st_pre, st_post)
                ),
            ),
            # L3 -> L4: guarda s <= n (guarda_ciclo; todas as variáveis preservadas)
            (
                "L3", "L4",
                And(
                    st_pre["pc"] == loc_id["L3"], st_post["pc"] == loc_id["L4"],
                    guarda_ciclo(st_pre),
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post)
                ),
            ),
            # L3 -> L6: guarda s > n (guarda_saida; todas as variáveis preservadas)
            (
                "L3", "L6",
                And(
                    st_pre["pc"] == loc_id["L3"], st_post["pc"] == loc_id["L6"],
                    guarda_saida(st_pre),
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post)
                ),
            ),
            # L4 -> L5: r, t = r + 1, t + 2 (n e s preservados)
            (
                "L4", "L5",
                And(
                    st_pre["pc"] == loc_id["L4"], st_post["pc"] == loc_id["L5"],
                    BoolVal(True),
                    st_post["r"] == st_pre["r"] + BitVecVal(1, n_bits), st_post["t"] == st_pre["t"] + BitVecVal(2, n_bits),
                    *manter_vars(["n", "s"], st_pre, st_post)
                ),
            ),
            # L5 -> L3: sem overflow em s + t e s = s + t (n, r, t preservados)
            (
                "L5", "L3",
                And(
                    st_pre["pc"] == loc_id["L5"], st_post["pc"] == loc_id["L3"],
                    guarda_no_overflow(st_pre),
                    st_post["s"] == st_pre["s"] + st_pre["t"],
                    *manter_vars(["n", "r", "t"], st_pre, st_post)
                ),
            ),
            # L5 -> error: overflow em s + t (guarda_overflow; todas as variáveis preservadas)
            (
                "L5", "error",
                And(
                    st_pre["pc"] == loc_id["L5"], st_post["pc"] == loc_id["error"],
                    guarda_overflow(st_pre),
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post)
                ),
            ),
            # L6 -> L7: OUTPUT r (todas as variáveis preservadas)
            (
                "L6", "L7",
                And(
                    st_pre["pc"] == loc_id["L6"], st_post["pc"] == loc_id["L7"],
                    BoolVal(True),
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post)
                ),
            ),
            # L7 -> stop: asserção satisfeita (guarda_assert; todas as variáveis preservadas)
            (
                "L7", "stop",
                And(
                    st_pre["pc"] == loc_id["L7"], st_post["pc"] == loc_id["stop"],
                    guarda_assert(st_pre, n_bits),
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post)
                ),
            ),
            # L7 -> error: asserção violada (Not(guarda_assert); todas as variáveis preservadas)
            (
                "L7", "error",
                And(
                    st_pre["pc"] == loc_id["L7"], st_post["pc"] == loc_id["error"],
                    Not(guarda_assert(st_pre, n_bits)),
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post)
                ),
            ),
            # stop -> stop: estado terminal absorvente (todas as variáveis preservadas)
            (
                "stop", "stop",
                And(
                    st_pre["pc"] == loc_id["stop"], st_post["pc"] == loc_id["stop"],
                    BoolVal(True),
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post)
                ),
            ),
            # error -> error: estado terminal absorvente (todas as variáveis preservadas)
            (
                "error", "error",
                And(
                    st_pre["pc"] == loc_id["error"], st_post["pc"] == loc_id["error"],
                    BoolVal(True),
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post)
                ),
            ),
        ]

        T.Init = st_pre["pc"] == loc_id[CFA_INICIAL]
        T.Bad = st_pre["pc"] == loc_id["error"]
        T.Tr = Or(*[cond for _, _, cond in cfa_transicoes_ts])
                
        return {
            "T": T,
            "B": B,
            "n_bits": n_bits,
            "loc_id": loc_id,
            "st_pre": st_pre,
            "st_post": st_post,
            "transicoes": cfa_transicoes_ts,
        }


    def cfa_int(B):
        loc_id = {loc: idx for idx, loc in enumerate(CFA_LOCAIS)}
        T = Ts(f"CFA_Ts_int_B{B}")

        pc_pre, pc_post = T.add_var(IntSort(), name="pc")
        n_pre, n_post = T.add_var(IntSort(), name="n")
        r_pre, r_post = T.add_var(IntSort(), name="r")
        s_pre, s_post = T.add_var(IntSort(), name="s")
        t_pre, t_post = T.add_var(IntSort(), name="t")

        st_pre = {"pc": pc_pre, "n": n_pre, "r": r_pre, "s": s_pre, "t": t_pre}
        st_post = {"pc": pc_post, "n": n_post, "r": r_post, "s": s_post, "t": t_post}

        def manter_vars(vars_lista, s_pre, s_post):
            return [s_post[v] == s_pre[v] for v in vars_lista]

        g_admissao_int = (
            BoolVal(False)
            if B <= 0
            else And(IntVal(0) <= st_pre["n"], st_pre["n"] < IntVal(B))
        )
        g_ciclo_int = st_pre["s"] <= st_pre["n"]
        g_saida_int = st_pre["s"] > st_pre["n"]
        g_no_overflow_int = BoolVal(True)
        g_overflow_int = BoolVal(False)
        g_assert_int = And(
            st_pre["r"] * st_pre["r"] <= st_pre["n"],
            st_pre["n"] < (st_pre["r"] + IntVal(1)) * (st_pre["r"] + IntVal(1)),
        )

        cfa_transicoes_ts = [
            (
                "L0", "L1",
                And(
                    st_pre["pc"] == loc_id["L0"], st_post["pc"] == loc_id["L1"],
                    *manter_vars(["r", "s", "t"], st_pre, st_post),
                ),
            ),
            (
                "L1", "L2",
                And(
                    st_pre["pc"] == loc_id["L1"], st_post["pc"] == loc_id["L2"],
                    g_admissao_int,
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post),
                ),
            ),
            (
                "L2", "L3",
                And(
                    st_pre["pc"] == loc_id["L2"], st_post["pc"] == loc_id["L3"],
                    st_post["r"] == IntVal(0), st_post["s"] == IntVal(1), st_post["t"] == IntVal(1),
                    *manter_vars(["n"], st_pre, st_post),
                ),
            ),
            (
                "L3", "L4",
                And(
                    st_pre["pc"] == loc_id["L3"], st_post["pc"] == loc_id["L4"],
                    g_ciclo_int,
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post),
                ),
            ),
            (
                "L3", "L6",
                And(
                    st_pre["pc"] == loc_id["L3"], st_post["pc"] == loc_id["L6"],
                    g_saida_int,
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post),
                ),
            ),
            (
                "L4", "L5",
                And(
                    st_pre["pc"] == loc_id["L4"], st_post["pc"] == loc_id["L5"],
                    st_post["r"] == st_pre["r"] + IntVal(1), st_post["t"] == st_pre["t"] + IntVal(2),
                    *manter_vars(["n", "s"], st_pre, st_post),
                ),
            ),
            (
                "L5", "L3",
                And(
                    st_pre["pc"] == loc_id["L5"], st_post["pc"] == loc_id["L3"],
                    g_no_overflow_int,
                    st_post["s"] == st_pre["s"] + st_pre["t"],
                    *manter_vars(["n", "r", "t"], st_pre, st_post),
                ),
            ),
            (
                "L5", "error",
                And(
                    st_pre["pc"] == loc_id["L5"], st_post["pc"] == loc_id["error"],
                    g_overflow_int,
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post),
                ),
            ),
            (
                "L6", "L7",
                And(
                    st_pre["pc"] == loc_id["L6"], st_post["pc"] == loc_id["L7"],
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post),
                ),
            ),
            (
                "L7", "stop",
                And(
                    st_pre["pc"] == loc_id["L7"], st_post["pc"] == loc_id["stop"],
                    g_assert_int,
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post),
                ),
            ),
            (
                "L7", "error",
                And(
                    st_pre["pc"] == loc_id["L7"], st_post["pc"] == loc_id["error"],
                    Not(g_assert_int),
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post),
                ),
            ),
            (
                "stop", "stop",
                And(
                    st_pre["pc"] == loc_id["stop"], st_post["pc"] == loc_id["stop"],
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post),
                ),
            ),
            (
                "error", "error",
                And(
                    st_pre["pc"] == loc_id["error"], st_post["pc"] == loc_id["error"],
                    *manter_vars(["n", "r", "s", "t"], st_pre, st_post),
                ),
            ),
        ]

        T.Init = st_pre["pc"] == loc_id[CFA_INICIAL]
        T.Bad = st_pre["pc"] == loc_id["error"]
        T.Tr = Or(*[cond for _, _, cond in cfa_transicoes_ts])

        return {
            "T": T,
            "B": B,
            "loc_id": loc_id,
            "st_pre": st_pre,
            "st_post": st_post,
            "transicoes": cfa_transicoes_ts,
        }

    return cfa_bitvec, cfa_int


@app.cell
def _(
    And,
    BoolSort,
    BoolVal,
    ForAll,
    Function,
    Implies,
    Ts,
    cfa_bitvec,
    cfa_int,
):
    def mk_ts(modo, n_bits, B):
        modo_norm = modo.lower()
        if modo_norm == "int":
            cfa_info = cfa_int(B)
        elif modo_norm in ("bitvec", "bv"):
            cfa_info = cfa_bitvec(n_bits, B=B)
        else:
            raise ValueError("modo deve ser 'int' ou 'bitvec'")

        return cfa_info["T"], cfa_info

    def vc_gen_pos(T: Ts):
        Inv = Function('Inv', *(T.sig() + [BoolSort()]))

        InvPre = Inv(*T.pre_vars())
        InvPost = Inv(*T.post_vars())

        all_vars = T.all()
        vc_init = ForAll(all_vars, Implies(T.Init, InvPre))
        vc_ind  = ForAll(all_vars, Implies(And(InvPre, T.Tr), InvPost))
        vc_bad  = ForAll(all_vars, Implies(And(InvPre, T.Bad), BoolVal(False)))

        return [vc_init, vc_ind, vc_bad], InvPre

    def vc_gen_pre(T: Ts):
        Pre = Function('Pre', *(T.sig() + [BoolSort()]))

        PreIn = Pre(*T.pre_vars())
        PreOut = Pre(*T.post_vars())

        all_vars = T.all()
        vc_err  = ForAll(all_vars, Implies(T.Bad, PreIn))
        vc_back = ForAll(all_vars, Implies(And(T.Tr, PreOut), PreIn))
        vc_init = ForAll(all_vars, Implies(And(T.Init, PreIn), BoolVal(False)))

        return [vc_err, vc_back, vc_init], PreIn

    return mk_ts, vc_gen_pos, vc_gen_pre


@app.cell
def _(mo):
    mo.md("""
    ## Testes do Tópico 2: Modelação em CFA / Ts e Limites do Spacer
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Sistemas de CHCs e Spacer

    A partir do sistema de transições `T` (construído por `cfa_bitvec` ou `cfa_int` via `mk_ts`), geram-se dois sistemas de Cláusulas de Horn Restritas (CHCs):

    **Orientado às pós-condições (`vc_gen_pos` — forward)** — procura um invariante indutivo $\text{Inv}(\vec{x})$:
    1. $\text{Init}(\vec{x}) \Rightarrow \text{Inv}(\vec{x})$
    2. $\text{Inv}(\vec{x}) \land \text{Tr}(\vec{x}, \vec{x}') \Rightarrow \text{Inv}(\vec{x}')$
    3. $\text{Inv}(\vec{x}) \land \text{Bad}(\vec{x}) \Rightarrow \mathit{false}$

    **Orientado às pré-condições (`vc_gen_pre` — backward)** — procura um conjunto de estados inseguros $\text{Pre}(\vec{x})$:
    1. $\text{Bad}(\vec{x}) \Rightarrow \text{Pre}(\vec{x})$
    2. $\text{Tr}(\vec{x}, \vec{x}') \land \text{Pre}(\vec{x}') \Rightarrow \text{Pre}(\vec{x})$
    3. $\text{Init}(\vec{x}) \land \text{Pre}(\vec{x}) \Rightarrow \mathit{false}$

    Para comparar `Int` e `BitVec` em igualdade de circunstâncias, a função `comparar_par(B, n_bits_bv, max_unfold)` executa ambos os domínios para o **mesmo limite `B`** e o **mesmo orçamento de desenrolamento `max_unfold`** (`spacer.max_level`), com `timeout = 10000 ms = 10s`.
    """)
    return


@app.cell
def _(mk_ts, solve_horn, vc_gen_pos, vc_gen_pre):
    def comparar_par(B, n_bits_bv, max_unfold):
        # 1. Domínio Int
        T_int, _ = mk_ts(modo="int", n_bits=n_bits_bv, B=B)
        chc_pos_int, _ = vc_gen_pos(T_int)
        chc_pre_int, _ = vc_gen_pre(T_int)
        int_pos, _ = solve_horn(chc_pos_int, pp=True, max_unfold=max_unfold)
        int_pre, _ = solve_horn(chc_pre_int, pp=True, max_unfold=max_unfold)

        # 2. Domínio BitVec (mesmo B e mesmo max_unfold)
        T_bv, _ = mk_ts(modo="bitvec", n_bits=n_bits_bv, B=B)
        chc_pos_bv, _ = vc_gen_pos(T_bv)
        chc_pre_bv, _ = vc_gen_pre(T_bv)
        bv_pos, _ = solve_horn(chc_pos_bv, pp=True, max_unfold=max_unfold)
        bv_pre, _ = solve_horn(chc_pre_bv, pp=True, max_unfold=max_unfold)

        print(f"=== B = {B} | BitVec w = {n_bits_bv} | max_unfold = {max_unfold} ===")
        print(f"Int -> vc_gen_pos: {int_pos}, vc_gen_pre: {int_pre}")
        print(f"BitVec -> vc_gen_pos: {bv_pos}, vc_gen_pre: {bv_pre}\n")

# --- B = 0, w = 2 ---
    comparar_par(B=0, n_bits_bv=2, max_unfold=3)
    comparar_par(B=0, n_bits_bv=2, max_unfold=4)
    comparar_par(B=0, n_bits_bv=2, max_unfold=5)

    # --- B = 1, w = 2 ---
    comparar_par(B=1, n_bits_bv=2, max_unfold=6)
    comparar_par(B=1, n_bits_bv=2, max_unfold=7)
    comparar_par(B=1, n_bits_bv=2, max_unfold=9)
    comparar_par(B=1, n_bits_bv=2, max_unfold=10)

    # --- B = 2, w = 2 ---
    comparar_par(B=2, n_bits_bv=2, max_unfold=7)
    comparar_par(B=2, n_bits_bv=2, max_unfold=8)
    comparar_par(B=2, n_bits_bv=2, max_unfold=17)
    comparar_par(B=2, n_bits_bv=2, max_unfold=18)

    # --- B = 9, w = 4 ---
    comparar_par(B=9, n_bits_bv=4, max_unfold=14)
    comparar_par(B=9, n_bits_bv=4, max_unfold=15)
    comparar_par(B=9, n_bits_bv=4, max_unfold=17)
    comparar_par(B=9, n_bits_bv=4, max_unfold=18)

    # --- B = 10, w = 4 ---
    comparar_par(B=10, n_bits_bv=4, max_unfold=13)
    comparar_par(B=10, n_bits_bv=4, max_unfold=14)
    comparar_par(B=10, n_bits_bv=4, max_unfold=23)
    comparar_par(B=10, n_bits_bv=4, max_unfold=24)

    # --- B = 16, w = 4 ---
    comparar_par(B=16, n_bits_bv=4, max_unfold=10)
    comparar_par(B=16, n_bits_bv=4, max_unfold=15)
    comparar_par(B=16, n_bits_bv=4, max_unfold=20)
    comparar_par(B=16, n_bits_bv=4, max_unfold=30)
    comparar_par(B=16, n_bits_bv=4, max_unfold=35)
    comparar_par(B=16, n_bits_bv=4, max_unfold=60)
    comparar_par(B=16, n_bits_bv=4, max_unfold=65)
    comparar_par(B=16, n_bits_bv=4, max_unfold=70)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### 2.1 Limites encontrados

    | Caso de teste | `BitVec`: 1.º `max_unfold` diferente de `unknown` | Resultado (`BitVec`) | `Int`: 1.º `max_unfold` diferente de `unknown` | Resultado (`Int`) |
    |---|---|---|---|---|
    | **$B = 0$** ($w=2$) | `3` | `pos: unknown, pre: sat` | `3` | `pos: unknown, pre: sat` |
    | **$B = 1$** ($w=2$) | `7` | `pos: sat, pre: sat` | `10` | `pos: unknown, pre: sat` |
    | **$B = 2$** ($w=2$) | `8` | `pos: unsat, pre: unsat` | `17` | `pos: unknown, pre: sat` |
    | **$B = 9$** ($w=4$) | `14` | `pos: unknown, pre: sat` | `18` | `pos: unknown, pre: sat` |
    | **$B = 10$** ($w=4$) | `14` | `pos: unsat, pre: unsat` | `24 ` | `pos: unknown, pre: sat` |
    | **$B = 16$** ($w=4$) | `15` | `pos: unsat, pre: unsat` | `30` | `pos: unknown, pre: sat` |

    **Análise dos limites observados:**
    - Quando o Spacer responde, sempre que dá `sat` ou `unsat`, bate certo com o que devia acontecer. Em `BitVec` dá `sat` quando é seguro ($B \le B_{\max}$) e `unsat` quando rebenta com *overflow* ($B > B_{\max}$). Em `Int`, como não há *overflow* de bits, os casos decididos dão `sat`.
    - `Int` sofre com as contas ao quadrado (`vc_gen_pos` encrava): a asserção final tem `r*r` e `(r+1)*(r+1)`, o que mete o problema em aritmética inteira não-linear, por isso `vc_gen_pos` fica quase sempre em `unknown` (não consegue inventar invariantes ao quadrado), enquanto `vc_gen_pre` (a andar para trás a partir do erro) ainda resolve vários casos, mas precisa de mais `max_unfold` do que `BitVec`.
    - Mais `max_unfold` nem sempre ajuda (`B = 16` em `Int`): em `Int` com `B = 16`, `vc_gen_pre` dá `sat` entre `30` e `65`, mas volta a dar `unknown` no `70`. Como o Spacer usa heurísticas para tentar generalizar lemas e gerir obrigações de prova, mexer no limite de níveis pode mudar a ordem da pesquisa e fazê-lo bater nos `10s` de *timeout* antes de fechar.
    - `BitVec` apanha os erros depressa: quando há *overflow* (`B` acima do limite seguro), `BitVec` chega a `unsat` com valores de `max_unfold` relativamente baixos (`8` com `w=2` e `14–15` com `w=4`), porque o espaço de estados é finito e o caminho até ao erro é curto.
    """)
    return


@app.cell
def _(
    And,
    BVAddNoOverflow,
    BVMulNoOverflow,
    BitVec,
    BitVecVal,
    CFA_INICIAL,
    CFA_LOCAIS,
    If,
    Implies,
    Int,
    IntVal,
    Not,
    Or,
    Solver,
    UGT,
    ULE,
    ULT,
    guarda_admissao,
    guarda_assert,
    guarda_ciclo,
    guarda_no_overflow,
    guarda_overflow,
    guarda_saida,
    sat,
):
    loc_id = {loc: idx for idx, loc in enumerate(CFA_LOCAIS)}
    idx_to_loc = {idx: loc for loc, idx in loc_id.items()}

    def declare(i, n_bits):
        return {
            "pc": Int(f"pc_{i}"),
            "n": BitVec(f"n_{i}", n_bits),
            "r": BitVec(f"r_{i}", n_bits),
            "s": BitVec(f"s_{i}", n_bits),
            "t": BitVec(f"t_{i}", n_bits),
        }

    def init(st, n_bits):
        return And(
            st["pc"] == IntVal(loc_id[CFA_INICIAL]),
            st["r"] == BitVecVal(0, n_bits),
            st["s"] == BitVecVal(0, n_bits),
            st["t"] == BitVecVal(0, n_bits),
        )

    def make_trans(B, n_bits):
        def manter_vars(vars_lista, st_pre, st_post):
            return [st_post[v] == st_pre[v] for v in vars_lista]

        def trans(st_curr, st_next):
            return Or(
                And(
                    st_curr["pc"] == IntVal(loc_id["L0"]),
                    st_next["pc"] == IntVal(loc_id["L1"]),
                    *manter_vars(["r", "s", "t"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["L1"]),
                    st_next["pc"] == IntVal(loc_id["L2"]),
                    guarda_admissao(st_curr, B, n_bits),
                    *manter_vars(["n", "r", "s", "t"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["L2"]),
                    st_next["pc"] == IntVal(loc_id["L3"]),
                    st_next["r"] == BitVecVal(0, n_bits),
                    st_next["s"] == BitVecVal(1, n_bits),
                    st_next["t"] == BitVecVal(1, n_bits),
                    *manter_vars(["n"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["L3"]),
                    st_next["pc"] == IntVal(loc_id["L4"]),
                    guarda_ciclo(st_curr),
                    *manter_vars(["n", "r", "s", "t"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["L3"]),
                    st_next["pc"] == IntVal(loc_id["L6"]),
                    guarda_saida(st_curr),
                    *manter_vars(["n", "r", "s", "t"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["L4"]),
                    st_next["pc"] == IntVal(loc_id["L5"]),
                    st_next["r"] == st_curr["r"] + BitVecVal(1, n_bits),
                    st_next["t"] == st_curr["t"] + BitVecVal(2, n_bits),
                    *manter_vars(["n", "s"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["L5"]),
                    st_next["pc"] == IntVal(loc_id["L3"]),
                    guarda_no_overflow(st_curr),
                    st_next["s"] == st_curr["s"] + st_curr["t"],
                    *manter_vars(["n", "r", "t"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["L5"]),
                    st_next["pc"] == IntVal(loc_id["error"]),
                    guarda_overflow(st_curr),
                    *manter_vars(["n", "r", "s", "t"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["L6"]),
                    st_next["pc"] == IntVal(loc_id["L7"]),
                    *manter_vars(["n", "r", "s", "t"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["L7"]),
                    st_next["pc"] == IntVal(loc_id["stop"]),
                    guarda_assert(st_curr, n_bits),
                    *manter_vars(["n", "r", "s", "t"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["L7"]),
                    st_next["pc"] == IntVal(loc_id["error"]),
                    Not(guarda_assert(st_curr, n_bits)),
                    *manter_vars(["n", "r", "s", "t"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["stop"]),
                    st_next["pc"] == IntVal(loc_id["stop"]),
                    *manter_vars(["n", "r", "s", "t"], st_curr, st_next),
                ),
                And(
                    st_curr["pc"] == IntVal(loc_id["error"]),
                    st_next["pc"] == IntVal(loc_id["error"]),
                    *manter_vars(["n", "r", "s", "t"], st_curr, st_next),
                ),
            )

        return trans

    def inv(st, B, n_bits):
        pc, n, r, s, t = st["pc"], st["n"], st["r"], st["s"], st["t"]

        # n
        B_bv = BitVecVal(B, n_bits)
        # r
        um = BitVecVal(1, n_bits)
        M_menos_1 = BitVecVal((1 << (n_bits // 2)) - 1, n_bits)
        M_menos_2 = BitVecVal((1 << (n_bits // 2)) - 2, n_bits)
        r_quad = r * r
        r_mais_1 = r + um
        r_mais_1_quad = r_mais_1 * r_mais_1
        # t
        dois = BitVecVal(2, n_bits)
        dois_r = r * dois
        dois_r_mais_1 = dois_r + um
        # Verificações de n
        verif_n_limite = ULT(n, B_bv)
        # Verificações de s
        verif_s_l3 = And(s == r_mais_1_quad,)
        verif_s_l4 = And(verif_s_l3,
                         ULE(s, n))
        verif_s_l5 = And(s == r_quad,
                         ULE(s, n),
                         BVAddNoOverflow(s, t, False))
        verif_s_saida = And(s == r_mais_1_quad,
                            UGT(s, n))
        # Verificações de r
        verif_r_l3 = And(ULT(r, M_menos_1),
                         BVMulNoOverflow(r, r, False),
                         ULE(r_quad, n),
                         BVAddNoOverflow(r, um, False),
                         BVMulNoOverflow(r_mais_1, r_mais_1, False))
        verif_r_l5 = And(ULE(r, M_menos_2),
                         BVMulNoOverflow(r, r, False))
        # Verificações de t
        verif_t = And(BVMulNoOverflow(dois, r, False),
                      BVAddNoOverflow(dois_r, um, False),
                      t == dois_r_mais_1)
        # --- 3. Composição por local (pc) ---
        cond_l3 = And(verif_n_limite, verif_s_l3, verif_r_l3, verif_t)
        cond_l4 = And(verif_n_limite, verif_s_l4, verif_r_l3, verif_t)
        cond_l5 = And(verif_n_limite, verif_s_l5, verif_r_l5, verif_t)
        cond_saida = And(verif_n_limite, verif_s_saida, verif_r_l3, verif_t)

        return And(
            pc >= IntVal(loc_id["L0"]),
            pc <= IntVal(loc_id["stop"]),
            pc != IntVal(loc_id["error"]),
            Implies(pc == IntVal(loc_id["L2"]), verif_n_limite),
            Implies(pc == IntVal(loc_id["L3"]), cond_l3),
            Implies(pc == IntVal(loc_id["L4"]), cond_l4),
            Implies(pc == IntVal(loc_id["L5"]), cond_l5),
            Implies(
                Or(
                    pc == IntVal(loc_id["L6"]),
                    pc == IntVal(loc_id["L7"]),
                    pc == IntVal(loc_id["stop"]),
                ),
                cond_saida,
            ),
        )

    def imprimir_ce(model, states, titulo):
        print(titulo)
        for i, st in enumerate(states):
            pc_val = model.eval(st["pc"])
            print(
                f"Estado {i}: pc={idx_to_loc.get(pc_val, f"L{pc_val}")}, "
                f"n={model.eval(st['n'])}, "
                f"r={model.eval(st['r'])}, "
                f"s={model.eval(st['s'])}, "
                f"t={model.eval(st['t'])}"
            )

    def bmc_always(B, n_bits, init, trans, inv, K):
        for k in range(1, K + 1):
            s = Solver()
            states = [declare(i, n_bits) for i in range(k + 1)]

            constraints = [init(states[0], n_bits)]
            for i in range(k):
                constraints.append(trans(states[i], states[i + 1]))

            constraints.append(Not(inv(states[k], B, n_bits)))
            s.add(And(*constraints))

            if s.check() == sat:
                imprimir_ce(s.model(), states, f"Contraexemplo em k={k} transições:")
                return False

        print(f"Sem contraexemplos até K={K} transições.")
        return True

    def kinduction_always(B, n_bits, init, trans, inv, k):
        solver = Solver()

        states_base = [declare(i, n_bits) for i in range(k)]
        base_constraints = [init(states_base[0], n_bits)]
        for i in range(k - 1):
            base_constraints.append(trans(states_base[i], states_base[i + 1]))

        caso_base = And(
            And(*base_constraints),
            Or(*[Not(inv(st, B, n_bits)) for st in states_base]),
        )

        solver.add(caso_base)
        if solver.check() == sat:
            imprimir_ce(solver.model(), states_base, f"Falha no caso base (k={k}):")
            return False

        solver.reset()
        states_ind = [declare(i, n_bits) for i in range(k + 1)]
        inductive_constraints = []
        for i in range(k):
            inductive_constraints.append(trans(states_ind[i], states_ind[i + 1]))

        inductive_constraints.append(And(*[inv(states_ind[i], B, n_bits) for i in range(k)]))
        inductive_constraints.append(Not(inv(states_ind[k], B, n_bits)))

        solver.add(And(*inductive_constraints))
        if solver.check() == sat:
            imprimir_ce(solver.model(), states_ind, f"Falha no passo indutivo (k={k}):")
            return False

        print(f"Propriedade válida por {k}-indução.")
        return True

    def var(st, n_bits):
        pc, n, s = st["pc"], st["n"], st["s"]
        zero = BitVecVal(0, n_bits)
        max_bv = BitVecVal((1 << n_bits) - 1, n_bits)
        return If(
            pc <= IntVal(2),
            max_bv,
            If(ULE(s, n), n - s + BitVecVal(1, n_bits), zero),
        )

    def k_lookahead(B, n_bits, init, trans, V, k):
        states = [declare(i, n_bits) for i in range(k + 1)]
        transitions = [trans(states[i], states[i + 1]) for i in range(k)]
        chain = And(*transitions)

        v0 = V(states[0], n_bits)
        vk = V(states[-1], n_bits)
        decreases = Or(
                       ULT(vk, v0), 
                       vk == BitVecVal(0, n_bits)
                       )

        solver = Solver()
        solver.add(init(states[0], n_bits))
        solver.add(And(chain, Not(decreases)))

        if solver.check() == sat:
            imprimir_ce(solver.model(), states, f"Falha: {k} transições sem decrescer:")
            return False

        print(f"Variante válido com {k}-lookahead.")
        return True

    return (
        bmc_always,
        init,
        inv,
        k_lookahead,
        kinduction_always,
        make_trans,
        var,
    )


@app.cell
def _(mo):
    mo.md("""
    ## Testes do Tópico 3: Segurança e Invariantes (BMC e k-Indução)
    """)
    return


@app.cell
def _(bmc_always, init, inv, kinduction_always, make_trans):
    casos_topico3 = [
        # (n_bits, B, k_ind, K_bmc, esperado)
        (2, 1, 1, 12, "SEGURO (B = B_max = 1)"),
        (2, 2, 1, 12, "INSEGURO (B = B_max + 1 = 2 -> overflow em n=1)"),
        (4, 9, 1, 20, "SEGURO (B = B_max = 9)"),
        (4, 10, 1, 20, "INSEGURO (B = B_max + 1 = 10 -> overflow em n=9)"),
        (8, 225, 1, 60, "SEGURO (B = B_max = 225)"),
        (8, 226, 1, 60, "INSEGURO (B = B_max + 1 = 226 -> overflow em n=225)"),
    ]

    print("=== Tópico 3: BMC e k-Indução ===")
    for n_b, B_val, k_ind, K_bmc, desc in casos_topico3:
        print(f"\n--- Teste w={n_b}, B={B_val} [{desc}] ---")
        trans_fn = make_trans(B_val, n_b)
        ok_bmc = bmc_always(B_val, n_b, init, trans_fn, inv, K=K_bmc)
        if ok_bmc:
            kinduction_always(B_val, n_b, init, trans_fn, inv, k=k_ind)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Maior `B` para o qual `error` é inacessível

    ### 3.1 Descobrir na mão o maior `B` seguro (`B_max(w)`)
    Quando chegamos ao início da $k$-ésima volta do ciclo em `L3` ($k \ge 0$), vale sempre:
    $$r = k, \qquad s = (k + 1)^2, \qquad t = 2k + 1$$

    Em cada volta, o programa faz `r = r + 1`, `t = t + 2` e calcula `s = s + t = (k + 2)^2`. O *overflow* acontece em `L5` quando `(k + 2)^2 > U = 2^w - 1`.

    Como `w` é par, chamemos $h = 2^{w/2}$, o que dá $U = h^2 - 1$. No pior caso, a última volta executada acontece para o maior `n < B`, entrando no ciclo com `(k + 1)^2 <= n` e tentando calcular `(k + 2)^2`. Para não haver *overflow*, o maior quadrado calculado tem de ficar em `(k + 2)^2 <= h^2 - 1`, ou seja, `k + 2 <= h - 1`. Assim, a última volta segura tem `s = (h - 2)^2` e calcula `(h - 1)^2`, enquanto qualquer `n >= (h - 1)^2` obriga a mais uma volta que calcula `h^2 = 2^w > U`. Logo:

    $$B_{\max}(w) = \left(2^{w/2} - 1\right)^2$$

    * **Seguro para $B = B_{\max}(w)$:** Qualquer `n < (h - 1)^2` acaba com `s = (r + 1)^2 <= (h - 1)^2 <= U`, sem *overflow* e cumprindo `r^2 <= n < (r + 1)^2`.
    * **Inseguro para $B = B_{\max}(w) + 1$:** Se `n = B_max(w) = (h - 1)^2` entra em `L1`, o ciclo dá `h - 1` voltas e chega a `L5` com `s = (h - 1)^2` e `t = 2h - 1`, rebentando o limite (`s + t = h^2 = 2^w`).

    ### 3.2 Provar com BMC e `k`-indução (`bmc_always` e `kinduction_always`)
    Em vez de depender da síntese automática de invariantes, definimos explicitamente o invariante `inv(st, B, n_bits)` por local (de `L2` até `stop`), garantindo `pc != error`, `ULT(n, B)`, `s = (r + 1)^2` em `L3/L4`, `s = r^2` com `BVAddNoOverflow(s, t)` em `L5`, e `t = 2r + 1`[cite: 17].

    * **Com $B = B_{\max}(w)$** ($w \in \{2, 4, 8\}$): o `bmc_always` não encontra falhas e o `kinduction_always` fecha a prova por **1-indução** (caso base e passo indutivo passam).
    * **Com $B = B_{\max}(w) + 1$**: o `bmc_always` apanha o contraexemplo certo com `n = B_max(w)`:
      * `w = 2, B = 2`: *overflow* em `k = 5` passos (`n = 1, r = 1, s = 1, t = 3` em `L5`);
      * `w = 4, B = 10`: *overflow* em `k = 11` passos (`n = 9, r = 3, s = 9, t = 7` em `L5`);
      * `w = 8, B = 226`: *overflow* em `k = 47` passos (`n = 225, r = 15, s = 225, t = 31` em `L5`).
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## Testes do Tópico 4: Terminação com `k_lookahead` e Variante `var`
    """)
    return


@app.cell
def _(BitVecVal, If, ULE, init, k_lookahead, make_trans, var):
    print("=== Tópico 4: Terminação com k-Lookahead ===")
    for n_b2, B_val2 in [(4, 9), (4,10)]:
        print(f"\n--- Teste de Terminação: w={n_b2}, B={B_val2} ---\n")
        trans_fn2 = make_trans(B_val2, n_b2)
        for k_teste in [2,3,4,5]:
            print(f"Testando k={k_teste}:")
            k_lookahead(B_val2, n_b2, init, trans_fn2, var, k=k_teste)

    def var_invalido(st, n_b2its):
        return If(ULE(st["s"], st["n"]), st["n"], BitVecVal(0, n_b2its))

    print("\n--- Teste de Falha com Variante Inadequado (V = n, constante) ---")
    k_lookahead(9, 4, init, make_trans(9, 4), var_invalido, k=6)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4. Terminação (`k_lookahead` e Variante `var`)

    Para provar que o programa termina sempre (atingindo `stop` ou `error` em número finito de passos), utilizou-se a metodologia dos **$k$-look-aheads** (`k_lookahead`) com a função variante sem sinal `var(st, n_bits)`:

    $$V(\text{st}) = \begin{cases} 2^w - 1, & \text{se } pc \le 2 \quad (L_0, L_1, L_2) \\ n - s + 1, & \text{se } pc > 2 \land s \le n \\ 0, & \text{caso contrário} \end{cases}$$

    - **Limitação inferior:** Como `n` e `s` são vetores de bits sem sinal (`BitVec`), $V(\text{st}) \ge 0$ sempre, atingindo $0$ assim que o ciclo termina ($s > n$ em $L_6, L_7, \text{stop}$) ou ocorre *overflow* (`error`).
    - **Decréscimo em $k$ passos (`ULT(vk, v0) or vk == 0`):**
      - Para **$k = 2$**, a verificação falha no prefixo inicial $L_0 \to L_1 \to L_2$ (2 transições), onde $V$ se mantém constante em $2^w - 1$ antes de entrar no ciclo.
      - Para **$k \ge 3$** ($k \in \{3, 4, 5\}$), a verificação tem sucesso tanto no caso seguro ($w=4, B=9$) como no caso com *overflow* ($w=4, B=10$): cada iteração completa do ciclo ($L_3 \to L_4 \to L_5 \to L_3$) consome exatamente **3 transições** e incrementa $s$ em $t \ge 1$ (fazendo $n - s + 1$ decrescer estritamente) ou transita para $L_6$/`error` (onde $V = 0$).
    - **Controlo negativo (`var_invalido`):** Testando uma variante que devolve $n$ dentro do ciclo (constante ao longo das iterações), `k_lookahead` deteta corretamente a falha com contraexemplo em $k = 6$ transições, confirmando que a prova não é trivialmente satisfeita.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    [Registo da interação com a LLM](https://share.gemini.google/kdcK6e2F5CwI)

    `https://share.gemini.google/kdcK6e2F5CwI`
    """)
    return


if __name__ == "__main__":
    app.run()
