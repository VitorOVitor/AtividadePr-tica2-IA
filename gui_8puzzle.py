import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

from puzzle_core import (
    DEFAULT_STATE,
    generate_random_state,
    h_manhattan,
    h_misplaced,
    h_euclidean,
    a_star,
    greedy,
    bfs,
)


class PuzzleGUI:
    def __init__(self, root):
        self.root = root
        root.title("8-Puzzle - Visualizador Didático")

        self.board_frame = ttk.Frame(root, padding=10)
        self.board_frame.grid(row=0, column=0, rowspan=3)

        self.cells = []
        for r in range(3):
            row = []
            for c in range(3):
                lbl = ttk.Label(self.board_frame, text="", anchor="center", width=4, font=("Consolas", 24), relief="ridge")
                lbl.grid(row=r, column=c, padx=5, pady=5)
                row.append(lbl)
            self.cells.append(row)

        self.ctrl_frame = ttk.Frame(root, padding=10)
        self.ctrl_frame.grid(row=0, column=1, sticky="nw")

        # Start state options
        ttk.Label(self.ctrl_frame, text="Estado inicial:").grid(row=0, column=0, sticky="w")
        self.start_var = tk.StringVar(value="default")
        ttk.Radiobutton(self.ctrl_frame, text="Padrão", variable=self.start_var, value="default").grid(row=1, column=0, sticky="w")
        ttk.Radiobutton(self.ctrl_frame, text="Aleatório", variable=self.start_var, value="random").grid(row=2, column=0, sticky="w")

        # Algorithm selection
        ttk.Label(self.ctrl_frame, text="Algoritmo:").grid(row=3, column=0, sticky="w", pady=(10, 0))
        self.algo_var = tk.StringVar(value="A* (Manhattan)")
        algo_menu = ttk.Combobox(self.ctrl_frame, textvariable=self.algo_var, state="readonly", width=20)
        algo_menu['values'] = ["A* (Manhattan)", "A* (Peças fora do lugar)", "A* (Euclidiana)", "Gulosa (Manhattan)", "BFS"]
        algo_menu.grid(row=4, column=0, sticky="w")

        # Control buttons
        self.start_btn = ttk.Button(self.ctrl_frame, text="Iniciar", command=self.start)
        self.start_btn.grid(row=5, column=0, pady=(10, 0), sticky="we")

        self.playing = False
        self.play_btn = ttk.Button(self.ctrl_frame, text="Play", command=self.toggle_play, state="disabled")
        self.play_btn.grid(row=6, column=0, sticky="we", pady=(5, 0))

        nav_frame = ttk.Frame(self.ctrl_frame)
        nav_frame.grid(row=7, column=0, pady=(5, 0), sticky="we")
        self.prev_btn = ttk.Button(nav_frame, text="<<", command=self.prev_step, state="disabled")
        self.prev_btn.pack(side="left", expand=True, fill="x")
        self.next_btn = ttk.Button(nav_frame, text=">>", command=self.next_step, state="disabled")
        self.next_btn.pack(side="left", expand=True, fill="x")

        self.reset_btn = ttk.Button(self.ctrl_frame, text="Reiniciar/Parar", command=self.reset, state="disabled")
        self.reset_btn.grid(row=8, column=0, sticky="we", pady=(5, 0))

        # Stats
        self.stats_frame = ttk.Frame(root, padding=10)
        self.stats_frame.grid(row=1, column=1, sticky="nw")
        self.time_label = ttk.Label(self.stats_frame, text="Tempo: -")
        self.time_label.grid(row=0, column=0, sticky="w")
        self.visited_label = ttk.Label(self.stats_frame, text="Nós visitados: -")
        self.visited_label.grid(row=1, column=0, sticky="w")
        self.generated_label = ttk.Label(self.stats_frame, text="Nós gerados: -")
        self.generated_label.grid(row=2, column=0, sticky="w")
        self.depth_label = ttk.Label(self.stats_frame, text="Profundidade: -")
        self.depth_label.grid(row=3, column=0, sticky="w")

        self.info_label = ttk.Label(root, text="Status: pronto")
        self.info_label.grid(row=2, column=1, sticky="w", padx=10)

        # Internal
        self.path = []
        self.current = 0
        self.interval_ms = 700
        self.worker = None

        self.update_board(DEFAULT_STATE)

    def update_board(self, state):
        for i in range(9):
            r, c = divmod(i, 3)
            val = state[i]
            text = " " if val == 0 else str(val)
            self.cells[r][c]['text'] = text

    def start(self):
        # disable controls while computing
        self.start_btn['state'] = 'disabled'
        self.info_label['text'] = 'Executando algoritmo...'
        start_state = DEFAULT_STATE if self.start_var.get() == 'default' else generate_random_state()

        algo = self.algo_var.get()

        def worker():
            start_time = time.time()
            if algo == 'A* (Manhattan)':
                node, visited, generated = a_star(start_state, h_manhattan)
            elif algo == 'A* (Peças fora do lugar)':
                node, visited, generated = a_star(start_state, h_misplaced)
            elif algo == 'A* (Euclidiana)':
                node, visited, generated = a_star(start_state, h_euclidean)
            elif algo == 'Gulosa (Manhattan)':
                node, visited, generated = greedy(start_state, h_manhattan)
            elif algo == 'BFS':
                node, visited, generated = bfs(start_state)
            else:
                node = None; visited = generated = 0
            elapsed = time.time() - start_time

            def on_done():
                self.start_btn['state'] = 'normal'
                if node:
                    self.path = node.get_path()
                    self.current = 0
                    self.update_board(self.path[0][0])
                    self.time_label['text'] = f"Tempo: {elapsed:.4f}s"
                    self.visited_label['text'] = f"Nós visitados: {visited}"
                    self.generated_label['text'] = f"Nós gerados: {generated}"
                    self.depth_label['text'] = f"Profundidade: {len(self.path)-1}"
                    self.play_btn['state'] = 'normal'
                    self.prev_btn['state'] = 'normal'
                    self.next_btn['state'] = 'normal'
                    self.reset_btn['state'] = 'normal'
                    self.info_label['text'] = 'Solução encontrada. Use Play/Step para ver.'
                else:
                    self.info_label['text'] = 'Não encontrou solução.'
                    messagebox.showinfo('Resultado', 'Não foi possível encontrar solução.')

            self.root.after(0, on_done)

        t = threading.Thread(target=worker, daemon=True)
        t.start()
        self.worker = t

    def show_index(self, idx):
        if not self.path: return
        idx = max(0, min(idx, len(self.path)-1))
        self.current = idx
        self.update_board(self.path[self.current][0])

    def next_step(self):
        if not self.path: return
        if self.current < len(self.path)-1:
            self.current += 1
            self.update_board(self.path[self.current][0])

    def prev_step(self):
        if not self.path: return
        if self.current > 0:
            self.current -= 1
            self.update_board(self.path[self.current][0])

    def toggle_play(self):
        if not self.path: return
        self.playing = not self.playing
        self.play_btn['text'] = 'Pause' if self.playing else 'Play'
        if self.playing:
            self._play_loop()

    def _play_loop(self):
        if not self.playing: return
        if self.current < len(self.path)-1:
            self.current += 1
            self.update_board(self.path[self.current][0])
            self.root.after(self.interval_ms, self._play_loop)
        else:
            self.playing = False
            self.play_btn['text'] = 'Play'

    def reset(self):
        self.playing = False
        self.play_btn['text'] = 'Play'
        self.path = []
        self.current = 0
        self.update_board(DEFAULT_STATE)
        self.play_btn['state'] = 'disabled'
        self.prev_btn['state'] = 'disabled'
        self.next_btn['state'] = 'disabled'
        self.reset_btn['state'] = 'disabled'
        self.info_label['text'] = 'Pronto.'


def main():
    root = tk.Tk()
    app = PuzzleGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
