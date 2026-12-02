"""Alinhamento global de sequencias por programacao dinamica iterativa."""


def alinhar(x, y, delta=1, alpha=1):
    """Retorna ``(custo, (x_alinhado, y_alinhado))``.

    ``delta`` e o custo de um gap e ``alpha`` e o custo de um mismatch.
    Caracteres iguais tem custo zero.
    """
    if delta < 0 or alpha < 0:
        raise ValueError("os custos de gap e mismatch devem ser nao negativos")

    m, n = len(x), len(y)
    M = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        M[i][0] = i * delta
    for j in range(1, n + 1):
        M[0][j] = j * delta

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            custo_diagonal = M[i - 1][j - 1] + (0 if x[i - 1] == y[j - 1] else alpha)
            M[i][j] = min(
                custo_diagonal,
                M[i - 1][j] + delta,
                M[i][j - 1] + delta,
            )

    alinhado_x = []
    alinhado_y = []
    i, j = m, n
    while i > 0 or j > 0:
        if i > 0 and j > 0:
            custo = 0 if x[i - 1] == y[j - 1] else alpha
            if M[i][j] == M[i - 1][j - 1] + custo:
                alinhado_x.append(x[i - 1])
                alinhado_y.append(y[j - 1])
                i -= 1
                j -= 1
                continue

        if i > 0 and M[i][j] == M[i - 1][j] + delta:
            alinhado_x.append(x[i - 1])
            alinhado_y.append("-")
            i -= 1
        else:
            alinhado_x.append("-")
            alinhado_y.append(y[j - 1])
            j -= 1

    alinhado_x.reverse()
    alinhado_y.reverse()
    return M[m][n], ("".join(alinhado_x), "".join(alinhado_y))


def corrigir_endereco(digitado, cadastro):
    """Retorna o endereco cadastrado mais proximo e seu custo de alinhamento."""
    if not cadastro:
        raise ValueError("o cadastro de enderecos nao pode ser vazio")

    digitado_normalizado = digitado.casefold()
    melhor_endereco = cadastro[0]
    melhor_custo = alinhar(digitado_normalizado, melhor_endereco.casefold())[0]

    for endereco in cadastro[1:]:
        custo = alinhar(digitado_normalizado, endereco.casefold())[0]
        if custo < melhor_custo:
            melhor_endereco = endereco
            melhor_custo = custo

    return melhor_endereco, melhor_custo
