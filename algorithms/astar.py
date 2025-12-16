import heapq

class GraphParser:
    """
    Class chịu trách nhiệm phân tích dữ liệu đầu vào (chuỗi text)
    thành cấu trúc dữ liệu Đồ thị và Heuristic.
    """
    
    @staticmethod
    def parse(content):
        """
        Đọc dữ liệu từ chuỗi text.
        Output:
          - graph: Dictionary {node: [(neighbor, weight)]}
          - heuristics: Dictionary {node: estimated_cost_to_goal}
        """
        graph = {}
        heuristics = {}
        is_heuristic_section = False

        lines = content.strip().split('\n')
        for line in lines:
            # Cắt bỏ comment (phần sau dấu #) và khoảng trắng thừa
            clean_line = line.split('#')[0].strip()
            
            if not clean_line: 
                continue
            
            # Kiểm tra header chuyển phần
            if clean_line == 'HEURISTIC':
                is_heuristic_section = True
                continue

            parts = clean_line.split()
            
            if is_heuristic_section:
                # Format: H <Node> <Value>
                if len(parts) >= 3 and parts[0] == 'H':
                    node, h_val = parts[1], float(parts[2])
                    heuristics[node] = h_val
            else:
                # Format: <Start> <End> <Weight>
                if len(parts) >= 3:
                    u, v, w = parts[0], parts[1], float(parts[2])
                    
                    # Khởi tạo danh sách kề
                    if u not in graph: graph[u] = []
                    graph[u].append((v, w))
                    
                    # Đảm bảo các đỉnh đều có key trong heuristics (tránh lỗi KeyError)
                    if u not in heuristics: heuristics[u] = 0
                    if v not in heuristics: heuristics[v] = 0

        return graph, heuristics


class PathFinder:
    """
    Class thực hiện thuật toán tìm đường (A* hoặc Dijkstra).
    """
    
    def __init__(self, graph, heuristics):
        self.graph = graph
        self.heuristics = heuristics
        self.nodes_visited = 0
        self.visited_order = [] # Lưu thứ tự duyệt để visualize

    def solve(self, start, end, algorithm='astar'):
        """
        Chạy thuật toán tìm đường.
        Input:
          - start: Điểm bắt đầu
          - end: Điểm kết thúc
          - algorithm: 'astar' hoặc 'dijkstra'
        """
        # Validate điểm đầu/cuối
        if start not in self.graph and start not in self.heuristics:
            return {"status": "error", "message": f"Điểm bắt đầu '{start}' không tồn tại!"}
        if end not in self.heuristics:
            return {"status": "error", "message": f"Điểm kết thúc '{end}' không tồn tại!"}

        # Khởi tạo cấu trúc dữ liệu
        open_set = []
        
        # Xác định Heuristic ban đầu (Dijkstra = 0)
        start_h = self.heuristics.get(start, 0) if algorithm == 'astar' else 0
        
        # Priority Queue: (F-score, G-score, Node)
        heapq.heappush(open_set, (start_h, 0, start))
        
        came_from = {}
        g_score = {node: float('inf') for node in self.heuristics}
        g_score[start] = 0
        
        path_found = False
        self.nodes_visited = 0
        self.visited_order = []

        # Vòng lặp chính
        while open_set:
            _, _, current = heapq.heappop(open_set)
            
            self.nodes_visited += 1
            self.visited_order.append(current)

            # Nếu đến đích
            if current == end:
                path_found = True
                break
                
            # Duyệt hàng xóm
            if current in self.graph:
                for neighbor, weight in self.graph[current]:
                    tentative_g = g_score[current] + weight
                    
                    # Nếu tìm thấy đường tốt hơn
                    if tentative_g < g_score.get(neighbor, float('inf')):
                        came_from[neighbor] = current
                        g_score[neighbor] = tentative_g
                        
                        # Tính H tùy theo thuật toán
                        h = self.heuristics.get(neighbor, 0) if algorithm == 'astar' else 0
                        
                        # Push vào hàng đợi
                        heapq.heappush(open_set, (tentative_g + h, tentative_g, neighbor))

        if path_found:
            return self._reconstruct_path(came_from, start, end, g_score[end], algorithm)
        else:
            return {"status": "fail", "message": "Không tìm thấy đường đi!"}

    def _reconstruct_path(self, came_from, start, end, total_cost, algorithm):
        """Hàm private để truy vết đường đi từ đích về nguồn"""
        path = []
        curr = end
        while curr in came_from:
            path.append(curr)
            curr = came_from[curr]
        path.append(start)
        
        return {
            "status": "success",
            "path": path[::-1], # Đảo ngược list
            "cost": total_cost,
            "nodes_visited": len(self.visited_order),
            "visited_order": self.visited_order,
            "message": f"Tìm thấy đường đi tối ưu ({algorithm.upper()})!"
        }

# Hàm wrapper để giữ tương thích với cách gọi cũ 
def solve_astar(start, end, graph_content, algorithm='astar'):
    graph, heuristics = GraphParser.parse(graph_content)
    finder = PathFinder(graph, heuristics)
    return finder.solve(start, end, algorithm)