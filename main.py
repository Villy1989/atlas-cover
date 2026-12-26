"""Transpose set cover to hitting set, then search by increasing budget."""
import os


def solve(n, sets):
    columns = [0] * n
    for j, mask in enumerate(sets):
        flag = 1 << j
        while mask:
            low = mask & -mask
            columns[low.bit_length()-1] |= flag
            mask ^= low
    if 0 in columns:
        return -1

    # Hitting a smaller column also satisfies every superset.
    essential = []
    for col in sorted(set(columns), key=int.bit_count):
        if all(old & col != old for old in essential):
            essential.append(col)

    covers = [0] * len(sets)
    for index, col in enumerate(essential):
        while col:
            choice = col & -col
            covers[choice.bit_length()-1] |= 1 << index
            col ^= choice
    maximum = max(map(int.bit_count, covers))
    failed = {}

    def possible(todo, budget):
        if not todo:
            return True
        if todo.bit_count() > maximum * budget or failed.get(todo, -1) >= budget:
            return False
        options = essential[(todo & -todo).bit_length()-1]
        tails = set()
        while options:
            choice = options & -options
            tail = todo & ~covers[choice.bit_length()-1]
            if not tail:
                return True
            tails.add(tail)
            options ^= choice
        if budget > 1:
            for tail in sorted(tails, key=int.bit_count):
                if possible(tail, budget-1):
                    return True
        failed[todo] = budget
        return False

    # Pairwise disjoint columns require distinct choices.
    used = lower = 0
    for col in essential:
        if not used & col:
            used |= col
            lower += 1
    size = len(essential)
    lower = max(lower, (size+maximum-1)//maximum)
    for limit in range(lower, size):
        if possible((1 << size)-1, limit):
            return limit
    return size


if __name__ == '__main__':
    root = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    filename, = os.listdir(root)
    with open(os.path.join(root, filename), 'rb') as src:
        cases = int(src.readline())
        answers = []
        for case in range(cases):
            width, total = map(int, src.readline().split())
            rows = []
            for j in range(total):
                bits = 0
                for item in src.readline().split()[1:]:
                    bits |= 1 << int(item)
                rows.append(bits)
            answers.append(str(solve(width, rows)))
    with open(os.path.join(out, filename[:-3]+'.out'), 'wb') as dest:
        dest.write(('\n'.join(answers)+'\n').encode())
