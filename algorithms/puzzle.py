import heapq

class EightPuzzleSolver:
    """
    Class giải quyết bài toán 8-Puzzle bằng thuật toán A* (AKT).
    Hỗ trợ 2 hàm Heuristic: Manhattan Distance và Misplaced Tiles.
    """

    # Trạng thái đích: 1 2 3 / 4 5 6 / 7 8 0
    GOAL_STATE = (1, 2, 3, 4, 5, 6, 7, 8, 0)

    def __init__(self, start_state, heuristic_type='manhattan'):
        """
        Khởi tạo Solver.
        Input:
          - start_state: Tuple/List chứa 9 số nguyên.
          - heuristic_type: 'manhattan' hoặc 'misplaced'.
        """
        self.start_state = tuple(start_state)
        self.heuristic_type = heuristic_type
        self.nodes_explored = 0

    # ==========================================
    # CÁC PHƯƠNG THỨC HEURISTIC (PRIVATE)
    # ==========================================

    def _get_manhattan_distance(self, state):
        """Tính tổng khoảng cách Manhattan."""
        distance = 0
        for i, value in enumerate(state):
            if value != 0: # Bỏ qua ô trống
                target_index = value - 1
                x1, y1 = i % 3, i // 3
                x2, y2 = target_index % 3, target_index // 3
                distance += abs(x1 - x2) + abs(y1 - y2)
        return distance

    def _get_misplaced_tiles(self, state):
        """Đếm số ô sai vị trí."""
        count = 0
        for i, value in enumerate(state):
            if value != 0 and value != i + 1:
                count += 1
        return count

    def _get_heuristic(self, state):
        """Chọn hàm heuristic dựa trên cấu hình."""
        if self.heuristic_type == 'misplaced':
            return self._get_misplaced_tiles(state)
        return self._get_manhattan_distance(state)

    # ==========================================
    # CÁC PHƯƠNG THỨC BỔ TRỢ (PRIVATE)
    # ==========================================

    def _get_neighbors(self, state):
        """Sinh các trạng thái con."""
        neighbors = []
        zero_idx = state.index(0)
        x, y = zero_idx % 3, zero_idx // 3
        
        # Các hướng di chuyển: Lên, Xuống, Trái, Phải
        moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        
        for dx, dy in moves:
            nx, ny = x + dx, y + dy
            if 0 <= nx < 3 and 0 <= ny < 3:
                new_idx = ny * 3 + nx
                
                # Hoán đổi vị trí
                new_state = list(state)
                new_state[zero_idx], new_state[new_idx] = new_state[new_idx], new_state[zero_idx]
                neighbors.append(tuple(new_state))
                
        return neighbors

    def is_solvable(self):
        """Kiểm tra tính giải được dựa trên số cặp nghịch thế."""
        inversions = 0
        temp = [x for x in self.start_state if x != 0]
        for i in range(len(temp)):
            for j in range(i + 1, len(temp)):
                if temp[i] > temp[j]:
                    inversions += 1
        return inversions % 2 == 0

    # ==========================================
    # PHƯƠNG THỨC GIẢI CHÍNH (PUBLIC)
    # ==========================================

    def solve(self):
        """Thực hiện thuật toán A*."""
        
        # 1. Kiểm tra tính giải được
        if not self.is_solvable():
            return {
                "status": "error", 
                "message": "Trạng thái này KHÔNG THỂ GIẢI ĐƯỢC (Unsolvable)!"
            }

        # 2. Khởi tạo
        open_set = []
        h_start = self._get_heuristic(self.start_state)
        # Priority Queue: (F-score, G-score, Current_State, Path)
        heapq.heappush(open_set, (h_start, 0, self.start_state, [self.start_state]))
        
        visited = {self.start_state}
        self.nodes_explored = 0
        
        # 3. Vòng lặp tìm kiếm
        while open_set:
            _, g, current, path = heapq.heappop(open_set)
            self.nodes_explored += 1
            
            # Giới hạn an toàn
            if self.nodes_explored > 50000:
                 return {
                     "status": "error", 
                     "message": "Thuật toán chạy quá lâu (>50k nodes)! Hãy thử trạng thái khác."
                 }

            # Kiểm tra đích
            if current == self.GOAL_STATE:
                return {
                    "status": "success",
                    "steps": [list(step) for step in path],
                    "step_count": len(path) - 1,
                    "nodes_explored": self.nodes_explored,
                    "message": "Đã tìm thấy lời giải!"
                }
            
            # Duyệt hàng xóm
            for neighbor in self._get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    
                    new_g = g + 1
                    new_h = self._get_heuristic(neighbor)
                    new_f = new_g + new_h
                    new_path = path + [neighbor]
                    
                    heapq.heappush(open_set, (new_f, new_g, neighbor, new_path))
                    
        return {"status": "fail", "message": "Không tìm thấy đường đi!"}

# Hàm wrapper để giữ tương thích với cách gọi cũ 
def solve_puzzle(start_state, heuristic_type='manhattan'):
    solver = EightPuzzleSolver(start_state, heuristic_type)
    return solver.solve()