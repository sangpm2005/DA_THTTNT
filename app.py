import os
from flask import Flask, render_template, request, jsonify

# --- IMPORT CÁC CLASS THUẬT TOÁN (OOP) ---
from algorithms.astar import GraphParser, PathFinder
from algorithms.puzzle import EightPuzzleSolver
from algorithms.tictactoe import TicTacToeAI
from algorithms.coloring import GraphColoringSolver

# Khởi tạo ứng dụng Flask
app = Flask(__name__)

# ==========================================
# ROUTE: TRANG CHỦ
# ==========================================
@app.route('/')
def home():
    """Hiển thị giao diện chính của ứng dụng (index.html)."""
    return render_template('index.html')


# ==========================================
# 1. API: TÌM ĐƯỜNG A* / DIJKSTRA
# ==========================================
@app.route('/solve-astar', methods=['POST'])
def handle_astar():
    """
    Xử lý yêu cầu tìm đường đi ngắn nhất.
    Input: Mode (file/manual), Start, End, Algorithm (astar/dijkstra).
    """
    try:
        # 1. Lấy tham số từ Form gửi lên
        mode = request.form.get('mode')
        start_node = request.form.get('start', '').strip()
        end_node = request.form.get('end', '').strip()
        algorithm = request.form.get('algorithm', 'astar') # Mặc định là A*
        
        graph_content = ""

        # 2. Lấy dữ liệu đồ thị (Từ file upload hoặc Textarea nhập tay)
        if mode == 'file':
            if 'file' not in request.files:
                return jsonify({"status": "error", "message": "Không tìm thấy file!"})
            file = request.files['file']
            graph_content = file.read().decode('utf-8')
        else:
            graph_content = request.form.get('content')

        # 3. GỌI LOGIC OOP
        # Bước 3a: Dùng GraphParser để phân tích văn bản thành dữ liệu đồ thị
        graph, heuristics = GraphParser.parse(graph_content)
        
        # Bước 3b: Khởi tạo đối tượng tìm đường với dữ liệu đã parse
        finder = PathFinder(graph, heuristics)
        
        # Bước 3c: Chạy thuật toán
        result = finder.solve(start_node, end_node, algorithm)
        
        return jsonify(result)

    except Exception as e:
        return jsonify({"status": "error", "message": f"Lỗi hệ thống: {str(e)}"})


# ==========================================
# 2. API: 8-PUZZLE (GIẢI ĐỐ SỐ)
# ==========================================
@app.route('/solve-puzzle', methods=['POST'])
def handle_puzzle():
    """
    Xử lý thuật toán giải 8-Puzzle.
    Input: Mode, State (chuỗi số), Heuristic (manhattan/misplaced).
    """
    try:
        # 1. Lấy tham số
        mode = request.form.get('mode')
        heuristic = request.form.get('heuristic', 'manhattan')
        input_data = ""

        # 2. Đọc dữ liệu đầu vào
        if mode == 'file':
            if 'file' not in request.files:
                return jsonify({"status": "error", "message": "Chưa chọn file!"})
            file = request.files['file']
            input_data = file.read().decode('utf-8')
        else:
            input_data = request.form.get('state')

        if not input_data:
            return jsonify({"status": "error", "message": "Dữ liệu rỗng!"})

        # 3. Xử lý dữ liệu thông minh (Bỏ qua các dòng comment có dấu #)
        state = []
        lines = input_data.splitlines()
        
        for line in lines:
            # Cắt bỏ phần sau dấu # và khoảng trắng thừa
            clean_line = line.split('#')[0].strip()
            if not clean_line: continue
            
            # Tách các con số trong dòng
            parts = clean_line.split()
            for part in parts:
                if part.isdigit():
                    state.append(int(part))
            
            # Nếu đã tìm đủ 9 số thì dừng (tránh đọc nhầm các dòng sau)
            if len(state) >= 9:
                break
        
        # Chỉ lấy đúng 9 số đầu tiên
        state = state[:9]

        # Kiểm tra tính hợp lệ
        if len(state) != 9:
            return jsonify({
                "status": "error", 
                "message": f"Dữ liệu lỗi! Tìm thấy {len(state)} số. Cần đúng 9 số (từ 0-8)."
            })

        # 4. GỌI LOGIC OOP
        # Khởi tạo đối tượng giải đố với trạng thái ban đầu và loại heuristic
        solver = EightPuzzleSolver(state, heuristic)
        result = solver.solve()
        
        return jsonify(result)

    except ValueError:
        return jsonify({"status": "error", "message": "Dữ liệu chứa ký tự không phải số!"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


# ==========================================
# 3. API: TIC TAC TOE (CỜ CARO 3x3 - 5x5)
# ==========================================
@app.route('/solve-tictactoe', methods=['POST'])
def handle_tictactoe():
    """
    Xử lý nước đi của AI bằng Minimax Alpha-Beta.
    Input: Board (mảng), Difficulty, Size.
    """
    try:
        data = request.json
        board = data.get('board')
        difficulty = data.get('difficulty', 'hard')
        size = int(data.get('size', 3)) 
        
        # GỌI LOGIC OOP
        # Khởi tạo AI với trạng thái bàn cờ hiện tại
        ai = TicTacToeAI(board, size, difficulty)
        
        # Yêu cầu AI tính toán nước đi tốt nhất
        result = ai.get_best_move()
        
        return jsonify(result)

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


# ==========================================
# 4. API: TÔ MÀU ĐỒ THỊ (GRAPH COLORING)
# ==========================================
@app.route('/solve-coloring', methods=['POST'])
def handle_coloring():
    """
    Xử lý bài toán tô màu đồ thị.
    Input: Mode, Algorithm (greedy/optimal/check_k), K_colors.
    """
    try:
        # 1. Lấy tham số
        mode = request.form.get('mode')
        algorithm = request.form.get('algorithm', 'greedy')
        k_colors = request.form.get('k_colors')
        
        graph_content = ""

        # 2. Đọc dữ liệu đồ thị
        if mode == 'file':
            if 'file' not in request.files:
                return jsonify({"status": "error", "message": "Chưa chọn file!"})
            file = request.files['file']
            graph_content = file.read().decode('utf-8')
        else:
            graph_content = request.form.get('content')

        # 3. Xử lý tham số K (nếu có)
        k = int(k_colors) if k_colors and k_colors.isdigit() else None

        # 4. GỌI LOGIC OOP
        # Khởi tạo đối tượng giải bài toán tô màu
        solver = GraphColoringSolver(graph_content)
        
        # Gọi hàm giải theo thuật toán đã chọn
        result = solver.solve(algorithm, k)
        
        return jsonify(result)

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


# Chạy Server 
if __name__ == '__main__':
    app.run(debug=True)