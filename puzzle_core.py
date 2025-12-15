import heapq
import math
import random
import time

# --- Configurações do Jogo ---
# Estado objetivo: 1 2 3 / 4 5 6 / 7 8 0
GOAL_STATE = (1, 2, 3, 4, 5, 6, 7, 8, 0)

# Estado padrão (exemplo inicial não trivial e solucionável)
DEFAULT_STATE = (1, 2, 3, 4, 5, 6, 0, 7, 8)


class Node:
    def __init__(self, state, parent=None, action=None, g=0, h=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.g = g
        self.h = h
        self.f = g + h

    def __lt__(self, other):
        return self.f < other.f

    def get_path(self):
        path = []
        current = self
        while current:
            path.append((current.state, current.action))
            current = current.parent
        return path[::-1]


def get_neighbors(state):
    neighbors = []
    zero_idx = state.index(0)
    row, col = divmod(zero_idx, 3)

    moves = [
        (-1, 0, 'Cima'),
        (1, 0, 'Baixo'),
        (0, -1, 'Esquerda'),
        (0, 1, 'Direita')
    ]

    for dr, dc, action in moves:
        new_row, new_col = row + dr, col + dc
        if 0 <= new_row < 3 and 0 <= new_col < 3:
            new_zero_idx = new_row * 3 + new_col
            new_state = list(state)
            new_state[zero_idx], new_state[new_zero_idx] = new_state[new_zero_idx], new_state[zero_idx]
            neighbors.append((tuple(new_state), action))
    return neighbors


def is_solvable(state):
    inversions = 0
    state_no_zero = [n for n in state if n != 0]
    for i in range(len(state_no_zero)):
        for j in range(i + 1, len(state_no_zero)):
            if state_no_zero[i] > state_no_zero[j]:
                inversions += 1
    return (inversions % 2 == 0)


def generate_random_state():
    while True:
        items = list(range(9))
        random.shuffle(items)
        state = tuple(items)
        if is_solvable(state) and state != GOAL_STATE:
            return state


def h_misplaced(state):
    count = 0
    for i in range(9):
        if state[i] != 0 and state[i] != GOAL_STATE[i]:
            count += 1
    return count


def h_manhattan(state):
    distance = 0
    for i in range(9):
        tile = state[i]
        if tile == 0: continue
        current_row, current_col = divmod(i, 3)
        target_idx = GOAL_STATE.index(tile)
        target_row, target_col = divmod(target_idx, 3)
        distance += abs(current_row - target_row) + abs(current_col - target_col)
    return distance


def h_euclidean(state):
    distance = 0
    for i in range(9):
        tile = state[i]
        if tile == 0: continue
        c_row, c_col = divmod(i, 3)
        target_idx = GOAL_STATE.index(tile)
        t_row, t_col = divmod(target_idx, 3)
        distance += math.sqrt((c_row - t_row)**2 + (c_col - t_col)**2)
    return distance


def bfs(start_state):
    start_node = Node(start_state)
    if start_state == GOAL_STATE: return start_node, 1, 1

    frontier = [start_node]
    explored = {start_state}
    nodes_visited = 0

    while frontier:
        node = frontier.pop(0)
        nodes_visited += 1
        if node.state == GOAL_STATE:
            return node, nodes_visited, len(frontier) + len(explored)
        for state, action in get_neighbors(node.state):
            if state not in explored:
                explored.add(state)
                child = Node(state, node, action)
                frontier.append(child)
    return None, nodes_visited, 0


def a_star(start_state, heuristic_func):
    start_node = Node(start_state, g=0, h=heuristic_func(start_state))
    frontier = []
    heapq.heappush(frontier, start_node)
    explored = set()
    nodes_visited = 0
    generated_nodes = 0

    while frontier:
        node = heapq.heappop(frontier)
        nodes_visited += 1
        if node.state == GOAL_STATE:
            return node, nodes_visited, generated_nodes
        if node.state in explored:
            continue
        explored.add(node.state)
        for state, action in get_neighbors(node.state):
            if state not in explored:
                new_g = node.g + 1
                new_h = heuristic_func(state)
                child = Node(state, node, action, new_g, new_h)
                heapq.heappush(frontier, child)
                generated_nodes += 1
    return None, nodes_visited, generated_nodes


def greedy(start_state, heuristic_func):
    start_node = Node(start_state, g=0, h=heuristic_func(start_state))
    start_node.f = start_node.h
    frontier = []
    heapq.heappush(frontier, start_node)
    explored = set()
    nodes_visited = 0
    generated_nodes = 0

    while frontier:
        node = heapq.heappop(frontier)
        nodes_visited += 1
        if node.state == GOAL_STATE:
            return node, nodes_visited, generated_nodes
        if node.state in explored:
            continue
        explored.add(node.state)
        for state, action in get_neighbors(node.state):
            if state not in explored:
                child = Node(state, node, action, g=0, h=heuristic_func(state))
                child.f = child.h
                heapq.heappush(frontier, child)
                generated_nodes += 1
    return None, nodes_visited, generated_nodes


if __name__ == "__main__":
    # Quick smoke test when run directly
    s = generate_random_state()
    print("Random state:", s)
    node, v, g = a_star(s, h_manhattan)
    if node:
        print("Solution depth:", len(node.get_path()) - 1)