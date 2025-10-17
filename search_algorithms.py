# algoritmo de busca por profundidade
def bfs(start, goal, obstacles):
    stack = [start]         # lista utilizada como pilha do algoritmo 
    parents = {}            # dicionario para guardar informacoes dos pais de cada node
    visited = set()         # colecao de valores unicos (para guardar os valores de posicao de cada node)

    while stack:          # enquanto a pilha tem elementos

        current = stack.pop()                   # o elemento atual é o que esta no topo da pilha (ultimo colocado que eh retirado com o pop)
        current_pos = (current.x, current.y)    # guardo os valores de x e y nessa variavel pois o pygame exige uma variavel do tipo Vector2

        if current_pos in visited:
            continue
        else:
            visited.add(current_pos)

    return []