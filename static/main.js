// ==========================================
// 1. GLOBAL VARIABLES & NAVIGATION
// ==========================================

// Biến cho A* & Coloring (Vis.js)
var astarNetwork = null;
var astarData = { nodes: null, edges: null };
var colorNetwork = null;

// Biến cho Puzzle
let puzzleSolution = [];
let currentStepIndex = 0;
let playInterval = null;

// Biến cho TicTacToe
let tttBoard = [];
let boardSize = 3;
let gameActive = true;


// --- Chuyển đổi Tab (Menu) ---
function showSection(sectionId) {
    // Ẩn tất cả section
    document.querySelectorAll('.app-section').forEach(el => el.classList.remove('active'));
    // Hiện section được chọn
    document.getElementById(sectionId).classList.add('active');

    // Khởi tạo dữ liệu mẫu nếu cần
    if (sectionId === 'astar-section') initGraphDemo();
    if (sectionId === 'puzzle-section') renderPuzzle([2, 8, 3, 1, 6, 4, 7, 0, 5]);
    if (sectionId === 'tictactoe-section') resetTicTacToe();
}

function goHome() {
    showSection('home-section');
}


// ==========================================
// 2. LOGIC TÌM ĐƯỜNG (A* / DIJKSTRA)
// ==========================================

// Vẽ đồ thị mẫu ban đầu
function initGraphDemo() {
    const content = `A B 4\nA C 2\nB E 3\nC D 2\nC F 4\nD E 3\nD F 1\nE F 1\nHEURISTIC\nH A 6`;
    parseAndDrawAStarGraph(content);
}

// Hàm vẽ đồ thị từ Text (Dùng chung cho Preview và Run)
function parseAndDrawAStarGraph(content) {
    const lines = content.split('\n');
    const nodesSet = new Set();
    const edgesArr = [];
    const heuristics = {};
    let isHeuristic = false;

    lines.forEach(line => {
        line = line.trim();
        if (!line || line.startsWith('#')) return;
        
        if (line === 'HEURISTIC') {
            isHeuristic = true;
            return;
        }

        const parts = line.split(/\s+/);
        if (isHeuristic) {
            if (parts.length >= 3) heuristics[parts[1]] = parts[2];
        } else {
            if (parts.length >= 3) {
                const u = parts[0], v = parts[1], w = parts[2];
                nodesSet.add(u); nodesSet.add(v);
                edgesArr.push({ 
                    from: u, to: v, label: w, 
                    id: `${u}-${v}`, color: { color: '#848484' }, arrows: 'to' 
                });
            }
        }
    });

    const nodesArr = Array.from(nodesSet).map(id => ({
        id: id,
        label: `${id}\n(h=${heuristics[id] || 0})`,
        color: { background: '#D2E5FF', border: '#2B7CE9' },
        font: { size: 16 }
    }));

    const container = document.getElementById('mynetwork');
    astarData.nodes = new vis.DataSet(nodesArr);
    astarData.edges = new vis.DataSet(edgesArr);
    const options = {
        physics: { enabled: true, stabilization: false, barnesHut: { springLength: 200 } },
        edges: { font: { align: 'top' } }
    };
    astarNetwork = new vis.Network(container, astarData, options);
}

function previewGraph() {
    const content = document.getElementById('manualGraphInput').value;
    parseAndDrawAStarGraph(content);
}

async function runAStar(mode) {
    const log = document.getElementById('astar-log');
    const start = document.getElementById('startNode').value.trim().toUpperCase();
    const end = document.getElementById('endNode').value.trim().toUpperCase();
    const algorithm = document.getElementById('astarAlgorithm').value;

    if (!start || !end) { alert("Vui lòng nhập điểm Bắt đầu và Kết thúc!"); return; }

    const formData = new FormData();
    formData.append('mode', mode);
    formData.append('start', start);
    formData.append('end', end);
    formData.append('algorithm', algorithm);

    let content = "";
    if (mode === 'manual') {
        content = document.getElementById('manualGraphInput').value;
        formData.append('content', content);
    } else {
        const fileInput = document.getElementById('graphFile');
        if (fileInput.files.length === 0) { alert("Chưa chọn file!"); return; }
        const file = fileInput.files[0];
        content = await file.text();
        formData.append('file', file);
    }

    parseAndDrawAStarGraph(content); // Reset graph
    log.innerText = `Đang chạy thuật toán ${algorithm.toUpperCase()}...\n`;

    try {
        const response = await fetch('/solve-astar', { method: 'POST', body: formData });
        const data = await response.json();

        if (data.status === 'success') {
            log.innerText = `=> KẾT QUẢ:\n`;
            log.innerText += `   Đường đi: ${data.path.join(" -> ")}\n`;
            log.innerText += `   Chi phí: ${data.cost}\n`;
            log.innerText += `   Số node đã duyệt: ${data.nodes_visited}\n`;
            highlightPath(data.path);
        } else {
            log.innerText += `\nLỖI: ${data.message}`;
        }
    } catch (err) {
        log.innerText += "\nLỗi hệ thống: " + err;
    }
}

function highlightPath(path) {
    const updateNodes = path.map(id => ({
        id: id, color: { background: '#FF5733', border: '#C70039' }, font: { color: 'white' }
    }));
    astarData.nodes.update(updateNodes);

    const updateEdges = [];
    for (let i = 0; i < path.length - 1; i++) {
        const u = path[i], v = path[i+1];
        const edgeIds = astarData.edges.getIds();
        edgeIds.forEach(eid => {
            const edge = astarData.edges.get(eid);
            if (edge.from === u && edge.to === v) {
                updateEdges.push({ id: eid, color: { color: 'red', width: 3 } });
            }
        });
    }
    astarData.edges.update(updateEdges);
}


// ==========================================
// 3. LOGIC 8-PUZZLE (TEXT MODE ONLY)
// ==========================================

function renderPuzzle(state) {
    const board = document.getElementById('puzzle-board');
    board.innerHTML = '';
    
    state.forEach(num => {
        const tile = document.createElement('div');
        tile.className = num === 0 ? 'puzzle-tile empty' : 'puzzle-tile';
        // Chỉ hiển thị số, không có logic ảnh
        tile.innerText = num === 0 ? '' : num;
        board.appendChild(tile);
    });
}

function randomPuzzle() {
    const easyStates = ["1 2 3 4 5 6 7 0 8", "1 2 3 4 0 6 7 5 8", "0 1 3 4 2 5 7 8 6"];
    const randomState = easyStates[Math.floor(Math.random() * easyStates.length)];
    document.getElementById('puzzleInput').value = randomState;
    renderPuzzle(randomState.split(' ').map(Number));
    
    // Reset
    document.getElementById('puzzle-controls').style.display = 'none';
    document.getElementById('puzzle-msg').innerText = "";
}

async function runPuzzleSolve(mode) {
    const msg = document.getElementById('puzzle-msg');
    const controls = document.getElementById('puzzle-controls');
    const heuristic = document.getElementById('heuristicSelect').value;

    msg.innerText = "Đang suy nghĩ...";
    controls.style.display = 'none';
    clearInterval(playInterval);

    const formData = new FormData();
    formData.append('mode', mode);
    formData.append('heuristic', heuristic);

    if (mode === 'manual') {
        // Lấy dữ liệu từ ô nhập text
        formData.append('state', document.getElementById('puzzleInput').value);
    } else {
        // Lấy file TXT
        const fileInput = document.getElementById('puzzleFile');
        if (fileInput.files.length === 0) { 
            msg.innerText = "Vui lòng chọn file!"; 
            return; 
        }
        formData.append('file', fileInput.files[0]);
    }

    try {
        const response = await fetch('/solve-puzzle', { method: 'POST', body: formData });
        const data = await response.json();

        if (data.status === 'success') {
            msg.innerText = "";
            puzzleSolution = data.steps;
            currentStepIndex = 0;
            
            // Hiển thị thống kê
            document.getElementById('total-steps').innerText = data.step_count;
            const nodesEl = document.getElementById('nodes-explored');
            if(nodesEl) nodesEl.innerText = data.nodes_explored.toLocaleString();
            
            controls.style.display = 'block';
            updateStepDisplay();
        } else {
            msg.innerText = "Lỗi: " + data.message;
        }
    } catch (err) {
        msg.innerText = "Lỗi hệ thống: " + err;
    }
}

function updateStepDisplay() {
    document.getElementById('step-display').innerText = currentStepIndex;
    renderPuzzle(puzzleSolution[currentStepIndex]);
}

function nextStep() {
    if (currentStepIndex < puzzleSolution.length - 1) { currentStepIndex++; updateStepDisplay(); }
}
function prevStep() {
    if (currentStepIndex > 0) { currentStepIndex--; updateStepDisplay(); }
}
function togglePlay() {
    const btn = document.getElementById('btn-play');
    if (playInterval) {
        clearInterval(playInterval); playInterval = null;
        btn.innerHTML = '<i class="fas fa-play"></i>';
    } else {
        btn.innerHTML = '<i class="fas fa-pause"></i>';
        playInterval = setInterval(() => {
            if (currentStepIndex < puzzleSolution.length - 1) { currentStepIndex++; updateStepDisplay(); }
            else { clearInterval(playInterval); playInterval = null; btn.innerHTML = '<i class="fas fa-play"></i>'; }
        }, 500);
    }
}


// ==========================================
// 4. LOGIC TIC TAC TOE
// ==========================================

function resetTicTacToe() {
    boardSize = parseInt(document.getElementById('boardSizeSelect').value);
    tttBoard = Array(boardSize * boardSize).fill(0);
    gameActive = true;
    
    document.getElementById('ttt-result').innerText = "";
    renderTicTacToe();
    clearHeatmapStyles();

    const starter = document.getElementById('starterSelect').value;
    if (starter === 'ai') {
        document.getElementById('ttt-result').innerText = "AI đang suy nghĩ...";
        makeAIMove();
    } else {
        document.getElementById('ttt-result').innerText = "Lượt của bạn (X)...";
    }
}

function renderTicTacToe() {
    const boardEl = document.getElementById('ttt-board');
    boardEl.innerHTML = '';
    const cellSize = boardSize === 3 ? 90 : (boardSize === 4 ? 75 : 60);
    boardEl.style.gridTemplateColumns = `repeat(${boardSize}, ${cellSize}px)`;
    boardEl.style.gridTemplateRows = `repeat(${boardSize}, ${cellSize}px)`;
    
    tttBoard.forEach((cell, index) => {
        const div = document.createElement('div');
        div.className = 'ttt-cell';
        if (cell === 1) { div.innerHTML = '<i class="fas fa-times"></i>'; div.classList.add('x'); }
        else if (cell === -1) { div.innerHTML = '<i class="fas fa-circle"></i>'; div.classList.add('o'); }
        div.onclick = () => onHumanMove(index);
        boardEl.appendChild(div);
    });
}

async function onHumanMove(index) {
    if (tttBoard[index] !== 0 || !gameActive) return;
    clearHeatmapStyles();

    const xCount = tttBoard.filter(x => x === 1).length;
    const oCount = tttBoard.filter(x => x === -1).length;
    const playerVal = (xCount === oCount) ? 1 : -1;

    tttBoard[index] = playerVal;
    renderTicTacToe();

    document.getElementById('ttt-result').innerText = "AI đang suy nghĩ...";
    await makeAIMove();
}

async function makeAIMove() {
    gameActive = false;
    const difficulty = document.getElementById('difficultySelect').value;
    const isHeatmapOn = document.getElementById('heatmapToggle').checked;

    try {
        const response = await fetch('/solve-tictactoe', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ board: tttBoard, difficulty: difficulty, size: boardSize })
        });
        const data = await response.json();
        if (data.status === 'error') { alert(data.message); return; }

        if (isHeatmapOn && data.heatmap) showHeatmap(data.heatmap);
        const delay = isHeatmapOn ? 1500 : 500;

        setTimeout(() => {
            if (data.move !== null) {
                const xCount = tttBoard.filter(x => x === 1).length;
                const oCount = tttBoard.filter(x => x === -1).length;
                const aiVal = (xCount === oCount) ? 1 : -1;
                tttBoard[data.move] = aiVal;
            }
            renderTicTacToe();
            if (isHeatmapOn && data.heatmap) showHeatmap(data.heatmap);

            const resDiv = document.getElementById('ttt-result');
            if (data.status === 'lose') resDiv.innerHTML = '<span class="text-danger">AI thắng rồi! 🤖</span>';
            else if (data.status === 'draw') resDiv.innerHTML = '<span class="text-warning">Hòa! 🤝</span>';
            else if (data.status === 'win') resDiv.innerHTML = '<span class="text-success">Bạn thắng! 🎉</span>';
            else { resDiv.innerText = "Đến lượt bạn..."; gameActive = true; }
        }, delay);
    } catch (err) { console.error(err); }
}

function showHeatmap(heatmap) {
    const cells = document.querySelectorAll('.ttt-cell');
    for (const [idxStr, score] of Object.entries(heatmap)) {
        const idx = parseInt(idxStr);
        if (tttBoard[idx] === 0) {
            const cell = cells[idx];
            const badge = document.createElement('span');
            badge.className = 'score-badge';
            let text = score;
            if (score > 1000) text = "+Win"; else if (score < -1000) text = "-Loss";
            badge.innerText = text;
            cell.appendChild(badge);

            if (score > 50) cell.classList.add('heat-win');
            else if (score < -50) cell.classList.add('heat-lose');
            else cell.classList.add('heat-draw');
        }
    }
}

function clearHeatmapStyles() {
    const cells = document.querySelectorAll('.ttt-cell');
    cells.forEach(cell => {
        cell.classList.remove('heat-win', 'heat-lose', 'heat-draw');
        const badge = cell.querySelector('.score-badge');
        if (badge) badge.remove();
    });
}


// ==========================================
// 5. LOGIC TÔ MÀU ĐỒ THỊ
// ==========================================

function toggleColorInput() {
    const algo = document.getElementById('colorAlgorithm').value;
    document.getElementById('kColorInputDiv').style.display = (algo === 'check_k') ? 'block' : 'none';
}

async function runGraphColoring(mode) {
    const msgBox = document.getElementById('color-result-box');
    const msgText = document.getElementById('color-msg');
    msgBox.style.display = 'none';
    msgBox.className = "alert alert-info";

    const algo = document.getElementById('colorAlgorithm').value;
    const kColors = document.getElementById('kColors').value;
    const formData = new FormData();
    formData.append('mode', mode);
    formData.append('algorithm', algo);
    if (algo === 'check_k') formData.append('k_colors', kColors);

    let content = "";
    if (mode === 'manual') {
        content = document.getElementById('colorGraphInput').value;
        formData.append('content', content);
    } else {
        const fileInput = document.getElementById('colorFile');
        if (fileInput.files.length === 0) { alert("Vui lòng chọn file!"); return; }
        const file = fileInput.files[0];
        content = await file.text();
        formData.append('file', file);
    }

    drawGraphFromText(content, null);
    msgBox.style.display = 'block';
    msgText.innerText = "Đang tính toán màu tối ưu...";

    try {
        const response = await fetch('/solve-coloring', { method: 'POST', body: formData });
        const data = await response.json();

        if (data.status === 'success') {
            msgText.innerText = data.message;
            msgBox.className = "alert alert-success";
            drawGraphFromText(content, data.colors);
        } else {
            msgText.innerText = data.message;
            msgBox.className = "alert alert-danger";
        }
    } catch (err) {
        msgText.innerText = "Lỗi hệ thống: " + err;
        msgBox.className = "alert alert-danger";
    }
}

function drawGraphFromText(content, colorMap) {
    const lines = content.split('\n');
    const nodesSet = new Set();
    const edgesArr = [];
    lines.forEach(line => {
        const parts = line.trim().split(/\s+/);
        if (parts.length >= 2 && !line.trim().startsWith('#') && line.trim() !== 'HEURISTIC') {
            const u = parts[0], v = parts[1];
            nodesSet.add(u); nodesSet.add(v);
            edgesArr.push({ from: u, to: v });
        }
    });

    const nodesArr = Array.from(nodesSet).map(nodeId => {
        const color = (colorMap && colorMap[nodeId]) ? colorMap[nodeId] : '#D2E5FF';
        const fontColor = (colorMap && colorMap[nodeId]) ? '#fff' : '#000';
        return { 
            id: nodeId, label: nodeId, 
            color: { background: color, border: '#2B7CE9' },
            font: { size: 20, color: fontColor } 
        };
    });

    const container = document.getElementById('coloring-network');
    const data = { nodes: new vis.DataSet(nodesArr), edges: new vis.DataSet(edgesArr) };
    const options = { physics: { stabilization: false, barnesHut: { springLength: 150 } } };
    colorNetwork = new vis.Network(container, data, options);
}