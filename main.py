import pygame, sys, random, json, heapq
from pygame.math import Vector2
from collections import deque
from itertools import count

SNAKE_SPEED = 25
HIGH_SCORE_FILE = 'highscore.json'

# Funcao para carregar o High Score do arquivo JSON

def load_high_score():
    """Carrega o high score do arquivo JSON. Retorna 0 se o arquivo não existir."""
    try:
        with open(HIGH_SCORE_FILE, 'r') as file:
            data = json.load(file)
            return data.get('high_score', 0)
    except FileNotFoundError:
        # Cria o arquivo se ele não existir e retorna 0
        save_high_score(0)
        return 0
    except json.JSONDecodeError:
        # Se o arquivo estiver corrompido, retorna 0
        return 0

def save_high_score(score):
    """Salva o novo high score no arquivo JSON."""
    with open(HIGH_SCORE_FILE, 'w') as file:
        json.dump({'high_score': score}, file)
 
# Game Definitions ------------
pygame.init() #inicia a pygame

#colors
light_grass = (181,229,80)
dark_wall = (96,124,60)
fruit_color = (127,32,58)
snake_color = (0,51,102)
path_color = (50, 150, 255)

#grid
cell_size = 30      #tamanho de cada celula
number_cells = 30   #numero de celulas
offset = 50

class Food:
    def __init__(self, snake_body):
        self.position = self.generate_random_pos(snake_body) #aplica randomicamente a posicao da fruta

    def draw(self):
        food_rect = pygame.Rect(offset + self.position.x * cell_size, offset + self.position.y * cell_size, cell_size, cell_size) #formato da comida (baseado nos tamanhos de celula e posicoes x,y)
        pygame.draw.rect(screen, fruit_color, food_rect, 0, 15)     #desenha o formato na tela com a cor selecionada e utilizando arredondamento de borda
        #screen.blit(food_texture, food_rect)

    def generate_position(self):                    #gera os valores para a posicao da fruta
        x = random.randint(0, number_cells - 1)     #gera valor pra x
        y = random.randint(0, number_cells - 1)     #gera valor pra y
        return Vector2(x,y)                         #retorna um vetor com os valores gerados de x e y

    def generate_random_pos(self, snake_body):
        position = self.generate_position()         #recebe o retorno da funcao de gerar posicoes
        while(position in snake_body):              #enquanto a posicao gerada para a fruta colidir com a posicao de alguma parte do corpo da cobra
            position = self.generate_position()     #gera novamente posicao para a fruta

        return position                             #retorna a posicao

class Snake:
    def __init__(self):
        self.body = [Vector2(7,9),Vector2(6,9),Vector2(5,9)]    #define as posicoes do corpo da cobra no plano cartesiano
        self.direction = Vector2(1, 0)                          #define as direcoes da cobra em x e y
        self.add_segment = False                                #define se um novo segmento na cobra deve ser adicionado
        self.eat_sound = pygame.mixer.Sound("sounds/eat.mp3")
        self.wall_sound = pygame.mixer.Sound("sounds/wall.mp3")
        self.direction_changed_this_tick = False
        self.auto_path = []  # Caminho calculado pelos algoritmos (modo automatico)

    def draw(self):
        for segment in self.body:   #percorre todos os segmentos do corpo da cobra
            segment_rect = (offset + segment.x * cell_size, offset + segment.y * cell_size, cell_size, cell_size)     #define a posicao e tamanho de cada segmento (mesma logica do rect da fruta)
            pygame.draw.rect(screen, snake_color, segment_rect, 0, 9)                               #desenha individualmente cada segmento da cobra
    
    def update(self):   #move a cobra retirando e adicionando segmentos
        self.body.insert(0,self.body[0] + self.direction) #adiciona um novo segmento na frente da cabeca da cobra
        
        if self.add_segment:  #se add_segment for true entao o novo segmento nao eh removido e a cobra aumenta
            self.add_segment = False
        else:                 #senao o segmento da cauda da cobra eh removido para causar impressao de movimento
            self.body = self.body[:-1]

        self.direction_changed_this_tick = False

    def reset(self):        #reinicia a cobra quando o jogo recomecar
        self.body = [Vector2(7,9),Vector2(6,9),Vector2(5,9)]    #define as posicoes da cobra
        self.direction = Vector2(1, 0)                          #define a direcao da cobra
        self.direction_changed_this_tick = False
        self.auto_path = []

class HUD:
    def __init__(self):
        self.score = 0
        self.high_score = load_high_score()
        self.font = pygame.font.Font(None, 50)
    
    def draw(self):
        self.draw_score()
        self.draw_high_score()

    def draw_score(self):
        score_surface = self.font.render(str(self.score), True, (255, 0, 0))
        
        x_pos = ((cell_size * number_cells) / 2) + offset
        y_pos = 10
        screen.blit(score_surface, (x_pos,y_pos))

    def draw_high_score(self):
        high_score_surface = self.font.render("H: " + str(self.high_score), True, (0,0,0))
        x_pos = ((cell_size * number_cells)+ offset) - 80
        y_pos = ((cell_size * number_cells)+ offset) + 10
        screen.blit(high_score_surface, (x_pos,y_pos))

    def update_score(self):
        self.score += 1

    def reset(self):
        self.score = 0

class Game:
    def __init__(self):
        self.snake = Snake()                #cria variavel de controle para a cobra
        self.food = Food(self.snake.body)   #cria a variavel de controle para a fruta
        self.hud = HUD()
        self.gameOver = False               #define game over como falso (o jogo acabou de comecar)
        self.state = "STOP"                 #estado inicial do jogo eh parado (para o player poder comecar sozinho a movimentar)
        self.mode = "PLAYER"                # Define o modo inicial como manual

    def draw(self): 
        if self.mode in ("DFS", "BFS", "DIJKSTRA", "ASTAR", "SPECIALASTAR","HAMILTONIANO") and self.snake.auto_path: #desenha o caminho que a cobra vai percorrer (se existir)
            for pos in self.snake.auto_path:
                path_rect = pygame.Rect(offset + pos.x * cell_size, offset + pos.y * cell_size, cell_size, cell_size)
                pygame.draw.rect(screen, path_color, path_rect, 0, 6)  # azul claro e com cantos arredondados
       
        self.food.draw()        #desenha a comida
        self.snake.draw()       #desenha a cobra
        self.hud.draw()         #desenha a hud do jogo

    def update(self):
        if self.state == "RUN":             #se o estado atual for RUN atualiza as regras do jogo
            
            if self.mode in ("DFS", "BFS", "DIJKSTRA", "ASTAR", "SPECIALASTAR","HAMILTONIANO"): # adiciona a auto mode quando um dos algoritmos eh selecionado
                self.run_auto_mode()

            self.snake.update()             #atualiza a cobra
            self.check_food_collision()     
            self.check_edge_collision()
            self.check_tail_collision()  

    def check_food_collision(self):                     #detecta colisoes da cobra com a comida
        if self.snake.body[0] == self.food.position:    #se a cabeca da cobra estiver na mesma posicao da comida
            self.snake.add_segment = True               # add_segment vira true para adicionar um novo segmento e aumentar a cobra
            self.food.position = self.food.generate_random_pos(self.snake.body) # muda a posicao atual da fruta ao inves de gerar uma fruta nova
            self.hud.update_score()
            self.snake.eat_sound.play()

    def check_edge_collision(self):
        if ((self.snake.body[0].x == number_cells or self.snake.body[0].x == -1) or     #se a cabeca da cobra passar do limite x positivo ou negativo 
            (self.snake.body[0].y == number_cells or self.snake.body[0].y == -1)):     #se a cabeca da cobra passar do limite y positivo ou negativo
            self.end_game()        #ativa a funcao de game over

    def check_tail_collision(self):
        body_without_head = self.snake.body[1:]
        if(self.snake.body[0] in body_without_head):
            self.end_game()

    def end_game(self):        #configura o game over do jogo
        self.gameOver = True                           #seta game over como true
        print("Game Over!")                            #printa game over
        self.state = "STOP"                            #declara o estado do jogo como parado
        self.snake.wall_sound.play()

        if self.hud.score > self.hud.high_score:
            self.hud.high_score = self.hud.score
            save_high_score(self.hud.high_score)

    def reset_game(self):       #configura o reset do jogo
        self.gameOver = False             #seta game over como false
        self.snake.reset()                #ativa o reinicio da cobra
        self.hud.reset()                  #ativa o reinicio da hud        
        self.food.position = self.food.generate_random_pos(game.snake.body)     #gera uma nova posicao para a fruta (reutiliza a mesma comida!)
        self.state = "STOP"                     #seta o estado como STOP para que a cobra reincie parada

    def pause_game(self):
        if self.state == "RUN":         #se a cobra estiver correndo
            self.state = "PAUSE"        #crio o estado PAUSE para diferenciar do estado STOP e impedir que entre em conflito no if
        elif self.state == "PAUSE":     #senao se estiver pausado
            self.state = "RUN"          #cobra vai para o estado correndo (despausa)

    def run_auto_mode(self):
        if not self.snake.auto_path:
            if self.mode == "DFS":
                path = dfs_search(self.snake.body[0], self.food.position, self.snake.body[1:])
            elif self.mode == "BFS":
                path = bfs_search(self.snake.body[0], self.food.position, self.snake.body[1:])
            elif self.mode == "DIJKSTRA":
                path = dijkstra_search(self.snake.body[0], self.food.position, self.snake.body[1:])
            elif self.mode == "ASTAR":
                path = a_star_search(self.snake.body[0], self.food.position, self.snake.body[1:])
            else:
                return

            self.snake.auto_path = path

        if self.snake.auto_path:
            next_pos = self.snake.auto_path.pop(0)
            dir_vec = next_pos - self.snake.body[0]
            self.snake.direction = dir_vec

# algoritmo de busca por profundidade (usa uma pilha)
def dfs_search(start, goal, obstacles): # start eh o ponto inicial, goal eh o objetivo e obstacles sao os obstaculos
    stack = [start]                     # pilha onde é guardada a posicao inicial e as proximas visitadas a medida q vai aprofundando no tabuleiro
    visited = set()                     # guarda os valores (x,y) para evitar passar por celulas ja visitadas e evitar ciclos
    parent = {}                         # mapeia as posicoes visitadas com o caminho do seu pai para fazer o processo de "volta"
    # obstacles h self.snake.body[1:] que representa todo o corpo da cobra depois da cabeca (que eh o primeiro segmento dela)

    while stack:                                # continua enquanto ainda tem posicoes para explorar na pilha
        current = stack.pop()                   # pega o ultimo elemento da pilha (no caso aquele que esta no topo) como posicao atual
        current_key = (current.x, current.y)    # forma a chave atual com base nos valores x e y da posicao atual

        if current_key in visited:          # se a posicao atual ja foi visitada
            continue                        # faz um "break parcial" pois para essa iteracao do codigo e vai para a proxima
        
        visited.add(current_key)            # se a iteracao nao foi interrompida significa que a posicao esta sendfo visitada agora e adicionada na lista de visitados

        if current == goal:                                 # se a posicao atual for igual a posicao alvo
            path = []                                       # cria o vetor de caminho
            while (current.x, current.y) in parent:         # reconstroi o caminho subindo pelos pais dos nos
                path.append(current)                        # adiciona esses nos alcancados no caminho
                current = parent[(current.x, current.y)]    # o valor do no atual passa a ser o valor do seu pai para continuar a reconstrucao do caminho 
            path.reverse()                                  # reverse organiza a ordem que a cobra deve seguir
            return path                                     # retorna o caminho criado
        # se ainda nao chegou no objetivo entao:
        for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:               # gera os vizinhos que podem ser alcancados
            neighbor = Vector2(current.x + dx, current.y + dy)      # cria o vetor de vizinhos
            neighbor_key = (neighbor.x, neighbor.y)                 # cria a chave com os valores (x,y) do vizinho

            if (0 <= neighbor.x < number_cells and 0 <= neighbor.y < number_cells and neighbor not in obstacles):   # verifica se o vizinho nao esta fora da grid e nem ocupado pelo corpo da cobra
                if neighbor_key not in visited:                                                                     # se o vizinho nao foi visitado
                    parent[neighbor_key] = current                                                                  # registra current como pai do vizinho
                    stack.append(neighbor)                                                                          # empilha o vizinho para explorar futuramente

    return []       # se a pilha estiver vazia nao tem caminho encontrado entao retorna lista vazia

# algoritmo de busca por largura (usa uma fila)
def bfs_search(start, goal, obstacles): # start eh o ponto inicial, goal eh o objetivo e obstacles sao os obstaculos
    queue = deque([start])              # inicializa a fila
    visited = set()                     # lista de visitados
    parent = {}                         # lista de pais dos nos

    while queue:                              # enquanto a fila tem elementos
        current = queue.popleft()             # pega o primeiro elemento da fila
        current_key = (current.x, current.y)  # guarda os valores x y desse elemento

        if current_key in visited:  # se current ja foi visitado passa para a proxima iteracao
            continue

        visited.add(current_key)    # senao adiciona o elemento para a lista de visitados e continua a iteracao

        if current == goal:         # reconstrucao do caminho igual ao DFS se o no atual eh o no de objetivo
            path = []
            while (current.x, current.y) in parent:     # volta seguindo os pais
                path.append(current)
                current = parent[(current.x, current.y)]
            path.reverse()
            return path
        # se ainda nao chegou no objetivo entao gera os vizinhos (expansao)
        for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:
            neighbor = Vector2(current.x + dx, current.y + dy)
            neighbor_key = (neighbor.x, neighbor.y)
            # se o vizinho esta dentro da area e nao eh obstaculo:
            if (0 <= neighbor.x < number_cells and 0 <= neighbor.y < number_cells and neighbor not in obstacles):
                if neighbor_key not in visited:
                    parent[neighbor_key] = current  # registra de onde veio
                    queue.append(neighbor)          # enfileira pra explorar depois

    return []

# algoritmo de Dijkstra (usa fila de prioridade)
def dijkstra_search(start, goal, obstacles):
    pri_queue = []                                    # fila de prioridade (min-heap)
    cont = count()                                    # gerador de contadores para cada vetor ter seu valor unico
    heapq.heappush(pri_queue, (0,next(cont), start))  # (custo acumulado, posição atual)
    visited = set()                                   # lista de visitados
    parent = {}                                       # lista nos pais
    distance = { (start.x, start.y): 0 }              # custo minimo conhecido ate cada no

    while pri_queue:                                           # enquanto a fila de prioridades ainda tem elementos
        current_cost, _, current = heapq.heappop(pri_queue)    # retorna o elemento com menor custo da fila
        current_key = (current.x, current.y)                   # guarda os valores x y do no atual

        if current_key in visited:            # se a posicao atual ja foi visitada
            continue                          # pula para a proxima iteracao
        
        visited.add(current_key)              # senao continua o algoritmo

        if current == goal:     # reconstrói o caminho igual ao BFS/DFS quando alcança o objetivo
            
            path = []
            while (current.x, current.y) in parent:
                path.append(current)
                current = parent[(current.x, current.y)]
            path.reverse()
            return path

        # gera vizinhos
        for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:
            neighbor = Vector2(current.x + dx, current.y + dy)
            neighbor_key = (neighbor.x, neighbor.y)

            # ignora vizinhos fora da grade
            if not (0 <= neighbor.x < number_cells and 0 <= neighbor.y < number_cells):
                continue
            # define o custo de movimento da cobra
            if neighbor in obstacles:   # se o vizinho esta no corpo da cobra
                move_cost = 1000        # o custo eh um valor alto
            else:
                move_cost = 1           # senao eh 1

            new_cost = current_cost + move_cost
            old_cost = distance.get(neighbor_key, float('inf'))

            if new_cost < old_cost:
                distance[neighbor_key] = new_cost
                parent[neighbor_key] = current
                heapq.heappush(pri_queue, (new_cost, next(cont), neighbor))

    return []  # se não encontrou caminho

# algoritmo A* (usa fila de prioridade + heurística de Manhattan)
def a_star_search(start, goal, obstacles):
    def manhattan(a, b):
        return abs(a.x - b.x) + abs(a.y - b.y)

    pri_queue = []
    cont = count()
    heapq.heappush(pri_queue, (0, next(cont), start))  # (f = g + h, id único, posição)
    visited = set()
    parent = {}
    g_cost = { (start.x, start.y): 0 }  # custo real acumulado (como no Dijkstra)

    while pri_queue:
        _f_cost, _, current = heapq.heappop(pri_queue)
        current_key = (current.x, current.y)

        if current_key in visited:
            continue
        visited.add(current_key)

        # condição de parada
        if current == goal:
            path = []
            while (current.x, current.y) in parent:
                path.append(current)
                current = parent[(current.x, current.y)]
            path.reverse()
            return path

        # vizinhos (4 direções)
        for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:
            neighbor = Vector2(current.x + dx, current.y + dy)
            neighbor_key = (neighbor.x, neighbor.y)

            # ignora fora da grade
            if not (0 <= neighbor.x < number_cells and 0 <= neighbor.y < number_cells):
                continue

            # define custo de movimento
            if neighbor in obstacles:
                move_cost = 1000
            else:
                move_cost = 1

            new_g = g_cost[current_key] + move_cost
            old_g = g_cost.get(neighbor_key, float('inf'))

            if new_g < old_g:
                g_cost[neighbor_key] = new_g
                parent[neighbor_key] = current
                h = manhattan(neighbor, goal)  # heurística de Manhattan
                f = new_g + h
                heapq.heappush(pri_queue, (f, next(cont), neighbor))

    return []

def key_event(event):
    if event.key == pygame.K_d:
        game.mode = "DFS"
    elif event.key == pygame.K_b:
        game.mode = "BFS"
    elif event.key == pygame.K_j:
        game.mode = "DIJKSTRA"
    elif event.key == pygame.K_a:
        game.mode = "ASTAR"
    elif event.key == pygame.K_s:
        game.mode = "SPECIALASTAR"
    elif event.key == pygame.K_h:
        game.mode = "HAMILTONIANO"
    else:
        game.mode = "PLAYER"
    print(f"Modo alterado para: {game.mode}")
    if game.mode == "PLAYER":
        # evita múltiplas entradas no mesmo tick
        if game.snake.direction_changed_this_tick:
            return
        player_input(event)

    # permite iniciar o jogo em qualquer modo quando ele está parado
    if game.state == "STOP" and not game.gameOver and event.key != pygame.K_SPACE:
        game.state = "RUN"


def player_input(event):
    if event.key == pygame.K_UP and game.snake.direction != Vector2(0,1):
        game.snake.direction = Vector2(0,-1)
    elif event.key == pygame.K_DOWN and game.snake.direction != Vector2(0,-1):
        game.snake.direction = Vector2(0,1)
    elif event.key == pygame.K_LEFT and game.snake.direction != Vector2(1,0):
        game.snake.direction = Vector2(-1,0)
    elif event.key == pygame.K_RIGHT and game.snake.direction != Vector2(-1,0):
        game.snake.direction = Vector2(1,0)
        
    game.snake.direction_changed_this_tick = True

screen = pygame.display.set_mode((2 * offset + cell_size * number_cells,2 * offset + cell_size * number_cells))      #define o tamanho da tela baseado no numero de celulas * tamanho de celulas
pygame.display.set_caption("Snake Game")                            #define o nome da janela
clock = pygame.time.Clock()                                         #cria uma variavel responsavel pelo clock do jogo

game = Game()       #cria variavel de controle para a classe game

food_texture = pygame.image.load("images/fruit.png")    #define a textura alternativa da fruta (nao utilizada)

snake_update = pygame.USEREVENT             #cria variavel responsavel pelo update da cobra dentro do jogo
pygame.time.set_timer(snake_update,SNAKE_SPEED)     #seta o valor inicial de movimento da cobra

# Game Loop ------------
while True:
    for event in pygame.event.get():            #para cada evento que ocorrer no jogo
        if event.type == snake_update:          #se o evento for update da cobra chama o update do game
            game.update()

        if event.type == pygame.QUIT:           #se o evento for sair do jogo
            pygame.quit()                       #fecha a janela do pygame
            sys.exit()                          #encerra o funcionamento do programa

        elif event.type == pygame.KEYDOWN:  
            
            if event.key == pygame.K_r:             #se a tecla R foi clicada e game over eh true
                game.reset_game()                   #reseta o game
            elif event.key == pygame.K_SPACE:
                game.pause_game()
            else:
                key_event(event)

    screen.fill(light_grass)            #preenche o fundo da tela com verde
    pygame.draw.rect(screen, dark_wall, 
                     (offset-5,offset-5, cell_size*number_cells+10, cell_size*number_cells+10),
                     5)
    game.draw()                         #desenha o jogo

    if game.gameOver: #(as telas de PAUSE e GAME OVER devem ficar aqui pois elas precisam ficar sendo impressas a todo momento na tela (ou seja, dentro do while))

        # Desenha a tela de Game Over por cima do jogo
        screen_width = 2 * offset + cell_size * number_cells
        screen_height = 2 * offset + cell_size * number_cells
        
        # Camada semi-transparente
        overlay = pygame.Surface((screen_width, screen_height))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # Mensagens de Game Over
        font_big = pygame.font.Font(None, 70)
        font_small = pygame.font.Font(None, 50)
        
        msg = "GAME OVER!"
        text_surface = font_big.render(msg, True, fruit_color)
        text_rect = text_surface.get_rect(center=(screen_width // 2, screen_height // 3))
        screen.blit(text_surface, text_rect)

        score_final = f"Score Final: {game.hud.score}"
        score_surface = font_small.render(score_final, True, light_grass)
        score_rect = score_surface.get_rect(center=(screen_width // 2, screen_height // 3 + 70))
        screen.blit(score_surface, score_rect)
        
        restart_msg = "Pressione R para Recomeçar"
        restart_surface = font_small.render(restart_msg, True, light_grass)
        restart_rect = restart_surface.get_rect(center=(screen_width // 2, screen_height // 3 + 150))
        screen.blit(restart_surface, restart_rect)
        
    elif game.state == "PAUSE":
        # Desenha a mensagem de PAUSE
        screen_width = 2 * offset + cell_size * number_cells
        screen_height = 2 * offset + cell_size * number_cells
        
        # Camada semi-transparente
        overlay = pygame.Surface((screen_width, screen_height))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        font_big = pygame.font.Font(None, 70)
        pause_surface = font_big.render("PAUSADO", True, light_grass)
        pause_rect = pause_surface.get_rect(center=(screen_width // 2, screen_height // 2))
        screen.blit(pause_surface, pause_rect)

    pygame.display.update()             #atualiza o display
    clock.tick(60)                      #define o valor de tick para 60