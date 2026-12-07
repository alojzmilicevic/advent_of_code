from common.solution import Solution


def get_substrings(word):
    return [word[:i] for i in range(1, len(word) + 1)]

def sweep(word, kernel):
    k = len(kernel)
    for i in range(0, len(word), k):
        chunk = word[i:i + k]
        if not kernel.startswith(chunk):
            print(f"chunk {chunk!r} is not kernel {kernel!r}")
            return False
    
    return k

class Day(Solution):
    def part1(self):
        data = self.test_data
        test_word = "rgbrgbrgbr"
        subs = get_substrings(test_word)
        res = sweep(test_word, subs[2])
        print(res)
        return None
    
    def part2(self):
        return None


Day().solve()
