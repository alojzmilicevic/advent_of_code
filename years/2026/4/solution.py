from common.solution import Solution


def column_ok(col):
    return len(set(col) - {"?"}) <= 1

def sweep(word, k):
    return all(column_ok(word[c::k]) for c in range(k))

class Day(Solution):
    def calc(self, data):
        total = 0

        for word in data:
            for k in range (1,len(word) + 1):
                if sweep(word, k):
                    total += k
                    break

        return total
    
    def part1(self):
        return self.calc(self.data)
    
    def part2(self):
        word = ["".join(self.data)]
        return self.calc(word)



Day().solve()
