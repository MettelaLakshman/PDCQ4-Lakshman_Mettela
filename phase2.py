def helper(n: int, s: str, val: int):
    w = n // 2 + 1
    c = 0
    output = ""
    for i in range(1, n + 1):
        # upper part spaces
        if i <= w:
            output += " " * (w - i)
            sp = 2 * i - 1
        else:
            output += " " * (i - w)
            sp = 2 * (n - i + 1) - 1

        # printing characters or dashed pattern
        if c % 2 == 0:
            for k in range(sp):
                output += s[(val + k) % len(s)]
        else:
            for k in range(sp):
                if k == 0 or k == sp - 1:
                    output += s[(val + k) % len(s)]
                else:
                    output += "-"
        output += "\n"   
        c += 1
        val += 1

    return output   


def generate_pattern(n):
    s = "SOLUTIONSFORMULAQ"
    if n<=100:
        if n % 2 == 0:
            n += 1
        return helper(n, s, 9)
