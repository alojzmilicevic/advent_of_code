from common.solution import Solution


def get_substrings(word):
    return [word[:i] for i in range(1, len(word) + 1)]

def sweep(word, kernel):
    k = len(kernel)
    for i in range(0, len(word), k):
        chunk = word[i:i + k]
        if not kernel.startswith(chunk):
            return float("inf")
    
    return k

class Day(Solution):
    def part1(self):
        total = 0
        data = self.test_data
        for word in data:
            kernels = get_substrings(word)
            best = float("inf")
            for kernel in kernels:
                res = sweep(word, kernel)
                if res < best:
                    best = res
            total += best
            print(word, best)
        
        return total
    
    def part2(self):
        return None


Day().solve()
