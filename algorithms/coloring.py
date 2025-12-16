import random

class GraphColoringSolver:
    """
    Class giải quyết bài toán Tô màu đồ thị (Graph Coloring).
    Hỗ trợ 3 thuật toán:
    1. Greedy (Welsh-Powell)
    2. Check K-Coloring (Backtracking giới hạn K màu)
    3. Optimal (Tìm số màu tối thiểu - Chromatic Number)
    """

    # Bảng màu đẹp (Palette)
    COLORS = [
        '#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8', 
        '#F7DC6F', '#BB8FCE', '#F1948A', '#82E0AA', '#E59866',
        '#2ECC71', '#3498DB', '#9B59B6', '#F1C40F', '#E74C3C',
        '#34495E', '#16A085', '#27AE60', '#2980B9', '#8E44AD'
    ]

    def __init__(self, content):
        """Khởi tạo và parse đồ thị ngay lập tức."""
        self.adj, self.nodes = self._parse_graph(content)

    def _parse_graph(self, content):
        """
        Private method: Đọc dữ liệu text thành danh sách kề.
        Output: (adj, sorted_nodes)
        """
        adj = {}
        nodes = set()
        
        lines = content.strip().split('\n')
        for line in lines:
            parts = line.strip().split()
            
            # Bỏ qua dòng trống, comment (#) hoặc header HEURISTIC
            if not parts or parts[0].startswith('#') or parts[0] == 'HEURISTIC':
                continue
                
            # Format chuẩn: <Node1> <Node2>
            if len(parts) >= 2:
                u, v = parts[0], parts[1]
                nodes.add(u)
                nodes.add(v)
                
                if u not in adj: adj[u] = []
                if v not in adj: adj[v] = []
                
                # Đồ thị vô hướng
                if v not in adj[u]: adj[u].append(v)
                if u not in adj[v]: adj[v].append(u)
                
        return adj, sorted(list(nodes))

    def solve(self, algorithm='greedy', k_colors=None):
        """
        Hàm public chính để gọi giải thuật.
        Input: algorithm ('greedy', 'check_k', 'optimal'), k_colors (int)
        """
        if not self.nodes:
            return {"status": "error", "message": "Dữ liệu đồ thị rỗng hoặc không hợp lệ!"}

        color_map = {}
        num_colors = 0
        msg = ""

        # --- MODE 1: GREEDY ---
        if algorithm == 'greedy':
            color_map, num_colors = self._solve_greedy()
            msg = f"Đã tô xong bằng Greedy (Welsh-Powell). Sử dụng {num_colors} màu."

        # --- MODE 2: CHECK K-COLORING ---
        elif algorithm == 'check_k':
            if not k_colors: k_colors = 3
            if self._solve_backtracking(0, color_map, k_colors):
                num_colors = k_colors
                msg = f"Thành công! Đồ thị CÓ THỂ tô được chỉ với {k_colors} màu."
            else:
                return {
                    "status": "error", 
                    "message": f"Thất bại! Không thể tô đồ thị này với {k_colors} màu (cần nhiều hơn)."
                }

        # --- MODE 3: OPTIMAL ---
        else: # algorithm == 'optimal'
            # Thử k từ 1 tăng dần cho đến khi tìm được k nhỏ nhất thỏa mãn
            for k in range(1, len(self.nodes) + 1):
                color_map = {} # Reset map
                if self._solve_backtracking(0, color_map, k):
                    num_colors = k
                    msg = f"Tối ưu nhất: Đồ thị cần ít nhất {k} màu (Chromatic Number)."
                    break

        # Chuyển đổi kết quả sang mã Hex để hiển thị
        result_hex = {}
        for node, color_idx in color_map.items():
            if color_idx < len(self.COLORS):
                hex_color = self.COLORS[color_idx]
            else:
                hex_color = "#%06x" % random.randint(0, 0xFFFFFF)
            result_hex[node] = hex_color

        return {
            "status": "success",
            "colors": result_hex,
            "total_colors": num_colors,
            "message": msg
        }

    # ==========================================
    # CÁC PHƯƠNG THỨC THUẬT TOÁN (PRIVATE)
    # ==========================================

    def _solve_greedy(self):
        """Thuật toán Greedy (Welsh-Powell)"""
        # Sắp xếp đỉnh theo bậc giảm dần
        sorted_nodes = sorted(self.nodes, key=lambda x: len(self.adj.get(x, [])), reverse=True)
        color_map = {}
        
        for node in sorted_nodes:
            forbidden = {color_map[n] for n in self.adj.get(node, []) if n in color_map}
            color = 0
            while color in forbidden:
                color += 1
            color_map[node] = color
            
        num_colors = max(color_map.values()) + 1 if color_map else 0
        return color_map, num_colors

    def _is_safe(self, node, color, color_map):
        """Kiểm tra tính hợp lệ khi tô màu"""
        for neighbor in self.adj.get(node, []):
            if neighbor in color_map and color_map[neighbor] == color:
                return False
        return True

    def _solve_backtracking(self, node_index, color_map, k):
        """Thuật toán Quay lui (Backtracking)"""
        if node_index == len(self.nodes):
            return True

        node = self.nodes[node_index]
        for color in range(k):
            if self._is_safe(node, color, color_map):
                color_map[node] = color
                if self._solve_backtracking(node_index + 1, color_map, k):
                    return True
                del color_map[node] # Backtrack
        return False