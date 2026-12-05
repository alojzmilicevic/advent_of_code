from common.solution import Solution


class Day(Solution):
    def has_square(self, row, col):
            return self.data[row][col] == "#"
    
    def is_square(self, row, col, i):
        offset_vector = [(row, col+1+i), (row + 1 + i, col), (row + 1 + i, col + 1 + i)]

        for x in range(0, len(offset_vector)):
            if not self.has_square(*offset_vector[x]):
                return False

        return True

    def part1(self):
        n = len(self.data)
        total = 0
        for row in range(0, n):
            for col in range(0, n):
                if self.has_square(row, col):
                    for i in range(0, n-max(row,col) - 1):
                        if self.is_square(row, col, i):
                            total += 1
                        

            
        return total
    
    def part2(self):
        return None


Day().solve()
