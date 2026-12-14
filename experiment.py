"""Exhaustive image counts and affine relation tests for cyclic chi."""


def chi(x, n):
    def rotate(y):
        return (y >> 1) | ((y & 1) << (n - 1))

    b = rotate(x)
    return x ^ (~b & rotate(b))


def measure(f, n):
    outputs = set()
    basis = {}
    for x in range(1 << n):
        y = f(x, n)
        outputs.add(y)
        # One augmented graph row (1, x, f(x)), packed as an integer.
        row = (1 << (2 * n)) | (x << n) | y
        while row:
            pivot = row.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = row
                break
            row ^= basis[pivot]
    return (1 << n) - len(outputs), 2 * n + 1 - len(basis)


if __name__ == "__main__":
    assert measure(lambda x, n: x, 4) == (0, 4)
    assert measure(lambda x, n: 1, 4) == (15, 4)
    print("n missing independent_relations")
    for n in range(4, 19, 2):
        result = measure(chi, n)
        print(n, *result)
        assert result == (1 << (n // 2), 0)
