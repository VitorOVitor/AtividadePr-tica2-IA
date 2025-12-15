import time
from puzzle_core import (
    DEFAULT_STATE,
    generate_random_state,
    h_misplaced,
    h_manhattan,
    h_euclidean,
    bfs,
    a_star,
    greedy,
)

# --- Interface e Execução ---

def print_board(state):
    print(f"{state[0]} {state[1]} {state[2]}")
    print(f"{state[3]} {state[4]} {state[5]}")
    print(f"{state[6]} {state[7]} {state[8]}")
    print("-" * 5)

def solve_puzzle(start_state):
    """Aplica o algoritmo escolhido ao estado fornecido e mostra resultados."""
    print("\nSelecione o Algoritmo:")
    print("1. A* (Manhattan) - RECOMENDADO")
    print("2. A* (Peças fora do lugar)")
    print("3. A* (Euclidiana)")
    print("4. Busca Gulosa (Manhattan)")
    print("5. Busca em Largura (BFS) - CUIDADO: Pode demorar muito")

    choice = input("Opção: ")

    start_time = time.time()
    result_node = None
    visited = 0
    generated = 0

    print("\nCalculando... (Pressione Ctrl+C para cancelar se demorar)")

    try:
        if choice == '1':
            result_node, visited, generated = a_star(start_state, h_manhattan)
        elif choice == '2':
            result_node, visited, generated = a_star(start_state, h_misplaced)
        elif choice == '3':
            result_node, visited, generated = a_star(start_state, h_euclidean)
        elif choice == '4':
            result_node, visited, generated = greedy(start_state, h_manhattan)
        elif choice == '5':
            result_node, visited, generated = bfs(start_state)
        else:
            print("Opção inválida.")
            return

        end_time = time.time()
        elapsed_time = end_time - start_time

        if result_node:
            path = result_node.get_path()
            print(f"\nSolução encontrada!")
            print(f"Tempo: {elapsed_time:.4f} segundos")
            print(f"Nós visitados (Explorados): {visited}")
            print(f"Nós gerados (Memória): {generated}")
            print(f"Profundidade (Passos): {len(path) - 1}")

            show_path = input("\nDeseja ver o passo a passo? (s/n): ").lower()
            if show_path == 's':
                print("\n--- CAMINHO DA SOLUÇÃO ---")
                for i, (state, action) in enumerate(path):
                    if action: print(f"Passo {i}: {action}")
                    else: print("Início")
                    print_board(state)
        else:
            print("Não foi possível encontrar solução (o que é estranho, pois validamos a entrada).")

    except KeyboardInterrupt:
        print("\nExecução interrompida pelo usuário.")

def main():
    print("=== RESOLVEDOR 8-PUZZLE (Interativo) ===")

    while True:
        print("\nMenu:")
        print("1. Começar com valores padrão")
        print("2. Embaralhar (gerar aleatório)")
        print("3. Sair")

        choice = input("Opção: ")

        if choice == '1':
            start_state = DEFAULT_STATE
        elif choice == '2':
            print("Gerando estado inicial aleatório válido...")
            start_state = generate_random_state()
        elif choice == '3':
            print("Saindo... Até logo!")
            break
        else:
            print("Opção inválida.")
            continue

        print("\nEstado Inicial:")
        print_board(start_state)
        print(f"Código do estado (para cópia): {start_state}")

        solve_puzzle(start_state)

if __name__ == "__main__":
    main()