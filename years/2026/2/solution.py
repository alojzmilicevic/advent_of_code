from common.solution import Solution


class Day(Solution):
    d = {
        "r": 0,
        "o": 1,
        "y": 2,
        "g": 3,
        "b": 4,
        "v": 5,
    }

    colors = "roygbv"
    

    def get_dx(self, a, b):
        n = len(self.colors)
        a = self.d[a]
        b = self.d[b]

        dx = (b - a - 1) % n + 1

        return dx

    def get_total_dist(self, data):
        cur = "r"
        steps = 0

        for i in data:
            steps += self.get_dx(cur, i)
            cur = i
        
        return steps
    
    def part1(self):
        
        total_steps = self.get_total_dist(self.data[0])

        return total_steps

    def part2(self):
        data = sorted(self.data[0], key=lambda dist: self.get_dx("r", dist), reverse=True)
        return self.get_total_dist(data)



Day().solve()
