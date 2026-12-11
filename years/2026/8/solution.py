# tags:
from common.solution import Solution


class Day(Solution):
    def parse_input(self, raw):
        fields = dict(line.split(": ", 1) for line in raw.splitlines() if line.strip())
        return fields["Seed"], int(fields["Password start"]), int(fields["Password length"])
    
    def part1(self):
        seed, start, length = self.test_data
        
    
    def part2(self):
        return None


Day().solve()
