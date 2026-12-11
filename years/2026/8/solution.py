# tags:
from common.solution import Solution
import math

class Day(Solution):
    def parse_input(self, raw):
        fields = dict(line.split(": ", 1) for line in raw.splitlines() if line.strip())
        return fields["Seed"], int(fields["Password start"]), int(fields["Password length"])
    

    def find_target(self, target, x):
        k = target - len(x)
        if k <= 0:
            return 0
        n = (math.isqrt(8 * k + 1) - 1) // 2
        if self.sum_series(n, x) < target:
            n += 1
        return n

    def sum_series(self, n, x):
        return n * (n + 1) // 2 + len(x)

    def char_at(self, p, x):
        while p >= len(x):
            N = self.find_target(p + 1, x)
            j = p - self.sum_series(N - 1, x)    
            p = 2 * N - 2 - j                    
        return x[p]

    def part1(self):
        seed, start, length = self.data
        
        return "".join(self.char_at(start - 1 + i, seed) for i in range(length))        
        
        
    
    def part2(self):
        seed, start, length = self.data
        start = 100000000000000 + start
        
        return "".join(self.char_at(start - 1 + i, seed) for i in range(length)) 


Day().solve()
