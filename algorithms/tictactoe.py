import math
import random

class TicTacToeAI:
    """
    Class xử lý logic game Tic Tac Toe với thuật toán Minimax Alpha-Beta Pruning.
    Hỗ trợ Heatmap và đa dạng kích thước bàn cờ (3x3, 4x4, 5x5).
    """

    # Hằng số
    X_PIECE = 1
    O_PIECE = -1
    EMPTY = 0
    WIN_SCORE = 10000
    LOSE_SCORE = -10000

    def __init__(self, board, size, difficulty):
        """
        Khởi tạo AI.
        Input:
          - board: List 1 chiều chứa trạng thái bàn cờ.
          - size: Kích thước cạnh (3, 4, 5).
          - difficulty: 'easy', 'medium', 'hard'.
        """
        self.board = board
        self.size = size
        self.difficulty = difficulty
        
        # Cấu hình độ sâu tối đa để tránh treo máy ở size lớn
        # 3x3: Full tree (9). 4x4: 4 lớp. 5x5: 3 lớp.
        self.max_depth = 9 if size == 3 else (4 if size == 4 else 3)
        
        # Xác định phe của AI dựa trên số lượng quân hiện tại
        x_count = board.count(self.X_PIECE)
        o_count = board.count(self.O_PIECE)
        # Nếu số X == số O -> Đang là lượt X đi -> AI cầm X (1)
        # Nếu số X > số O  -> Đang là lượt O đi -> AI cầm O (-1)
        self.ai_role = self.X_PIECE if x_count == o_count else self.O_PIECE

    # ==========================================
    # CÁC PHƯƠNG THỨC BỔ TRỢ (PRIVATE)
    # ==========================================

    def _get_lines(self):
        """Lấy danh sách các hàng, cột, đường chéo."""
        s = self.size
        rows = [self.board[i*s : (i+1)*s] for i in range(s)]
        cols = [self.board[i::s] for i in range(s)]
        diag1 = [self.board[i*s + i] for i in range(s)]
        diag2 = [self.board[(i+1)*s - (i+1)] for i in range(s)]
        return rows + cols + [diag1, diag2]

    def _check_winner(self):
        """Kiểm tra người thắng."""
        for line in self._get_lines():
            if all(x == self.X_PIECE for x in line): return self.X_PIECE
            if all(x == self.O_PIECE for x in line): return self.O_PIECE
        
        if self.EMPTY not in self.board: 
            return 0 # Hòa
        
        return None # Chưa kết thúc

    def _evaluate(self):
        """Hàm Heuristic chấm điểm thế cờ (cho bàn cờ lớn)."""
        score = 0
        player_role = -self.ai_role
        
        for line in self._get_lines():
            # Tấn công
            if player_role not in line:
                if line.count(self.ai_role) > 0: 
                    score += 10 ** line.count(self.ai_role)
            # Phòng thủ
            if self.ai_role not in line:
                if line.count(player_role) > 0: 
                    score -= 10 ** line.count(player_role)
        return score

    # ==========================================
    # THUẬT TOÁN MINIMAX (PRIVATE)
    # ==========================================

    def _minimax(self, depth, alpha, beta, is_maximizing):
        winner = self._check_winner()
        
        # Base cases
        if winner == self.ai_role: return self.WIN_SCORE + depth
        if winner == -self.ai_role: return self.LOSE_SCORE - depth
        if winner == 0: return 0
        
        # Depth limit check
        if depth >= self.max_depth: 
            return self._evaluate()

        # Lấy danh sách nước đi và sắp xếp ưu tiên từ tâm
        moves = [i for i, x in enumerate(self.board) if x == self.EMPTY]
        center = (self.size**2) // 2
        moves.sort(key=lambda x: abs(x - center))
        
        turn = self.ai_role if is_maximizing else -self.ai_role

        if is_maximizing:
            max_eval = -math.inf
            for move in moves:
                self.board[move] = turn
                eval_score = self._minimax(depth+1, alpha, beta, False)
                self.board[move] = self.EMPTY # Backtrack
                
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha: break
            return max_eval
        else:
            min_eval = math.inf
            for move in moves:
                self.board[move] = turn
                eval_score = self._minimax(depth+1, alpha, beta, True)
                self.board[move] = self.EMPTY # Backtrack
                
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha: break
            return min_eval

    # ==========================================
    # PHƯƠNG THỨC CHÍNH (PUBLIC)
    # ==========================================

    def get_best_move(self):
        """
        Tìm nước đi tốt nhất cho AI.
        Trả về: Dict {status, move, board, heatmap}
        """
        moves = [i for i, x in enumerate(self.board) if x == self.EMPTY]
        
        if not moves: 
            return {"status": "draw", "move": None, "heatmap": {}}

        # 1. Tính toán Heatmap (Luôn tính để hiển thị)
        heatmap = {}
        for move in moves:
            self.board[move] = self.ai_role
            # Tính điểm thế cờ sau đó
            heatmap[move] = self._minimax(0, -math.inf, math.inf, False)
            self.board[move] = self.EMPTY

        # 2. Chọn nước đi dựa trên độ khó
        final_move = -1
        
        if self.difficulty == 'easy':
            final_move = random.choice(moves)
            
        elif self.difficulty == 'medium':
            # 40% Random, 60% Best move
            if random.random() < 0.4:
                final_move = random.choice(moves)
            else:
                final_move = max(heatmap, key=heatmap.get)
                
        else: # Hard
            # Nếu là nước đi đầu tiên của bàn cờ trống -> Đánh giữa luôn
            if len(moves) == self.size**2:
                final_move = (self.size**2) // 2
            else:
                final_move = max(heatmap, key=heatmap.get)

        # 3. Kiểm tra kết quả
        self.board[final_move] = self.ai_role
        res = self._check_winner()
        
        status = "continue"
        if res == self.ai_role: status = "lose"
        elif res == -self.ai_role: status = "win"
        elif res == 0: status = "draw"

        return {
            "status": status, 
            "move": final_move, 
            "board": self.board, 
            "heatmap": heatmap
        }

# Hàm wrapper để tương thích ngược
def solve_tictactoe(board, difficulty, size=3):
    ai = TicTacToeAI(board, size, difficulty)
    return ai.get_best_move()