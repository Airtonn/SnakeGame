import pygame
import sys
import random
from collections import deque 
import heapq # Adicionado para a fila de prioridade do Dijkstra

# --- 1. CONFIGURAÇÕES GLOBAIS ---
pygame.init()

# Cores
PRETO = (0, 0, 0)
AZUL_ESCURO = (50, 50, 255)
AMARELO = (255, 255, 0)
VERMELHO = (255, 0, 0)
BRANCO = (255, 255, 255)
ROSA = (255, 192, 203) # Cor do Pinky
AZUL_CLARO = (0, 255, 255) # Cor do Inky
LARANJA = (255, 165, 0) # Cor do Clyde

# Tamanho da célula e da tela (o mapa é 24x20)
CELL_SIZE = 30
GRID_WIDTH = 24
GRID_HEIGHT = 20
SCREEN_WIDTH = GRID_WIDTH * CELL_SIZE
SCREEN_HEIGHT = GRID_HEIGHT * CELL_SIZE

TELA = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pac-Man")
CLOCK = pygame.time.Clock()
FONT = pygame.font.Font(None, 36)

# --- 2. MAPA DO LABIRINTO (1=Parede, 0=Caminho/Ponto, 2=Caminho Livre/Start) ---
# O mapa é uma matriz de 20 linhas por 24 colunas.
MAZE = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1],
    [1, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1],
    [1, 1, 1, 1, 0, 0, 0, 0, 1, 2, 2, 2, 2, 2, 2, 1, 0, 0, 0, 0, 1, 1, 1, 1], # Área de respawn dos fantasmas (2)
    [1, 1, 1, 1, 0, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 0, 1, 1, 1, 1], 
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 2, 2, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 1], # Pac-Man Start: (1, 1)
    [1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1],
    [1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
]

# Lista para armazenar as coordenadas dos pontos
PELLET_LIST = []
for r in range(GRID_HEIGHT):
    for c in range(GRID_WIDTH):
        if MAZE[r][c] == 0:
            PELLET_LIST.append((c * CELL_SIZE + CELL_SIZE // 2, r * CELL_SIZE + CELL_SIZE // 2))

# --- 3. FUNÇÕES DE PATHFINDING ---

def dfs_find_path(start_col, start_row, target_pos, maze):
    # Busca em Profundidade (DFS): Explora profundamente. Usado para o Blinky (Vermelho)
    target_col, target_row = target_pos 
    rows = len(maze)
    cols = len(maze[0])
    stack = [(start_col, start_row)]
    visited = set([(start_col, start_row)])
    parent = {} 
    directions = [(0, 1), (0, -1), (1, 0), (-1, 0)] # Baixo, Cima, Direita, Esquerda

    while stack:
        (c, r) = stack.pop()

        if c == target_col and r == target_row:
            # Reconstroi o caminho
            path = []
            curr_c, curr_r = target_col, target_row
            while (curr_c, curr_r) != (start_col, start_row):
                path.append((curr_c, curr_r))
                if (curr_c, curr_r) in parent:
                    curr_c, curr_r = parent[(curr_c, curr_r)]
                else:
                    break 
            path.reverse() 
            return path

        for dc, dr in directions:
            next_c, next_r = c + dc, r + dr

            if 0 <= next_r < rows and 0 <= next_c < cols:
                if maze[next_r][next_c] != 1 and (next_c, next_r) not in visited:
                    visited.add((next_c, next_r))
                    stack.append((next_c, next_r))
                    parent[(next_c, next_r)] = (c, r)
    
    return [] 

def bfs_find_path(start_col, start_row, target_pos, maze):
    """
    Busca em Largura (BFS): Garante o caminho mais curto. Usado para o Pinky (Rosa).
    """
    target_col, target_row = target_pos # CORREÇÃO: Desempacota a tupla target_pos
    rows = len(maze)
    cols = len(maze[0])
    queue = deque([(start_col, start_row)]) # Usa deque para eficiência de fila
    visited = set([(start_col, start_row)])
    parent = {} 

    directions = [(0, 1), (0, -1), (1, 0), (-1, 0)] 

    while queue:
        (c, r) = queue.popleft()

        if c == target_col and r == target_row:
            # Reconstroi o caminho (idêntico ao DFS)
            path = []
            curr_c, curr_r = target_col, target_row
            while (curr_c, curr_r) != (start_col, start_row):
                path.append((curr_c, curr_r))
                if (curr_c, curr_r) in parent:
                    curr_c, curr_r = parent[(curr_c, curr_r)]
                else:
                    break 
            path.reverse() 
            return path

        for dc, dr in directions:
            next_c, next_r = c + dc, r + dr

            if 0 <= next_r < rows and 0 <= next_c < cols:
                # 0 e 2 são células navegáveis
                if maze[next_r][next_c] != 1 and (next_c, next_r) not in visited:
                    visited.add((next_c, next_r))
                    queue.append((next_c, next_r))
                    parent[(next_c, next_r)] = (c, r)
    
    return [] # Nenhum caminho encontrado

def dijkstra_find_path(start_col, start_row, target_pos, maze):
    """
    Algoritmo de Dijkstra: Encontra o caminho mais curto. Usado para o Inky (Azul Claro).
    """
    target_col, target_row = target_pos # CORREÇÃO: Desempacota a tupla target_pos
    rows = len(maze)
    cols = len(maze[0])
    
    # Fila de prioridade: (distancia, coluna, linha)
    priority_queue = [(0, start_col, start_row)]
    distances = {(start_col, start_row): 0}
    parent = {} 

    directions = [(0, 1), (0, -1), (1, 0), (-1, 0)] # Baixo, Cima, Direita, Esquerda
    
    while priority_queue:
        (dist, c, r) = heapq.heappop(priority_queue)

        if dist > distances.get((c, r), float('inf')):
            continue

        if c == target_col and r == target_row:
            # Reconstroi o caminho
            path = []
            curr_c, curr_r = target_col, target_row
            while (curr_c, curr_r) != (start_col, start_row):
                path.append((curr_c, curr_r))
                if (curr_c, curr_r) in parent:
                    curr_c, curr_r = parent[(curr_c, curr_r)]
                else:
                    break 
            path.reverse() 
            return path

        # Explora vizinhos
        for dc, dr in directions:
            next_c, next_r = c + dc, r + dr

            if 0 <= next_r < rows and 0 <= next_c < cols:
                # 0 e 2 são células navegáveis
                if maze[next_r][next_c] != 1:
                    new_dist = dist + 1 # Custo uniforme de 1
                    
                    if new_dist < distances.get((next_c, next_r), float('inf')):
                        distances[(next_c, next_r)] = new_dist
                        parent[(next_c, next_r)] = (c, r)
                        heapq.heappush(priority_queue, (new_dist, next_c, next_r))
    
    return [] # Nenhum caminho encontrado

# --- 4. CLASSE BASE PARA PERSONAGENS (MODIFICADA) ---
class Character(pygame.sprite.Sprite):
    def __init__(self, start_x, start_y, color, radius):
        super().__init__()
        self.color = color
        self.radius = radius
        # Posição central em coordenadas de pixels
        self.x = start_x * CELL_SIZE + CELL_SIZE // 2
        self.y = start_y * CELL_SIZE + CELL_SIZE // 2
        # Cria um retângulo (hitbox) para colisão
        self.image = pygame.Surface([radius * 2, radius * 2], pygame.SRCALPHA)
        self.image.fill((0, 0, 0, 0)) # Transparente
        self.rect = self.image.get_rect(center=(self.x, self.y))
        
        self.speed = 3
        self.dx, self.dy = 0, 0 # Direção atual (pixel)

    def draw(self, surface):
        # MANTÉM draw padrão como círculo (será sobrescrito pelo Ghost)
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        # Atualiza a posição do hitbox
        self.rect.center = (int(self.x), int(self.y))

    def get_grid_pos(self):
        # Retorna a posição na matriz (coluna, linha)
        col = int(self.x // CELL_SIZE)
        row = int(self.y // CELL_SIZE)
        return col, row

    def check_wall_collision(self, next_x, next_y):
        """Verifica se a próxima posição colidirá com uma parede."""
        col = int(next_x // CELL_SIZE)
        row = int(next_y // CELL_SIZE)
        
        if 0 <= row < GRID_HEIGHT and 0 <= col < GRID_WIDTH:
            if MAZE[row][col] == 1:
                return True
        return False

# --- 5. CLASSE PACMAN (INALTERADA) ---
class Pacman(Character):
    # Pacman herda o draw() da Character, que desenha um círculo.
    def __init__(self, start_x, start_y):
        super().__init__(start_x, start_y, AMARELO, CELL_SIZE // 2 - 2)
        self.score = 0
        self.next_dx, self.next_dy = 0, 0 

    def handle_input(self, key):
        """Define a próxima direção desejada."""
        if key == pygame.K_LEFT:
            self.next_dx = -self.speed
            self.next_dy = 0
        elif key == pygame.K_RIGHT:
            self.next_dx = self.speed
            self.next_dy = 0
        elif key == pygame.K_UP:
            self.next_dy = -self.speed
            self.next_dx = 0
        elif key == pygame.K_DOWN:
            self.next_dy = self.speed
            self.next_dx = 0
    
    def can_move(self, dx, dy):
        return not self.check_wall_collision(self.x + dx, self.y + dy)

    def update(self):
        if self.can_move(self.next_dx, self.next_dy):
            self.dx, self.dy = self.next_dx, self.next_dy
        
        next_x = self.x + self.dx
        next_y = self.y + self.dy
        
        if not self.check_wall_collision(next_x, next_y):
            self.x = next_x
            self.y = next_y
        else:
            self.dx, self.dy = 0, 0
            self.next_dx, self.next_dy = 0, 0

    def eat_pellets(self, pellet_list):
        for pellet_x, pellet_y in pellet_list[:]:
            distance = ((self.x - pellet_x)**2 + (self.y - pellet_y)**2)**0.5
            if distance < self.radius + 5: 
                pellet_list.remove((pellet_x, pellet_y))
                self.score += 10
                return True
        return False

# --- 6. FUNÇÃO DE TARGETING DO CLYDE (INALTERADA) ---
def clyde_targeting(ghost_col, ghost_row, pacman_pos, maze):
    """
    Lógica de IA do Clyde (o Tímido):
    - Se a distância ao Pac-Man for maior que 8 células, persegue Pac-Man (target_col, target_row).
    - Caso contrário (se estiver perto), foge para seu canto de dispersão (scatter target, canto inferior esquerdo).
    """
    target_col, target_row = pacman_pos
    clyde_scatter_target = (1, GRID_HEIGHT - 2) # Canto inferior esquerdo (col 1, row 18)
    
    # Usa a distância euclidiana (ao quadrado) no grid
    distance_sq = (ghost_col - target_col)**2 + (ghost_row - target_row)**2
    
    # 8 células * 8 células = 64. Se a distância for > 64, persegue.
    if distance_sq > (8 * 8): 
        final_target_col, final_target_row = pacman_pos
    else:
        # Foge para o canto
        final_target_col, final_target_row = clyde_scatter_target
        
    # Usa o BFS para encontrar o caminho mais curto para o alvo determinado
    return bfs_find_path(ghost_col, ghost_row, (final_target_col, final_target_row), maze) # Chamada BFS corrigida

# --- 7. CLASSE FANTASMA (MODIFICADA: SOBRESCRITA DO DRAW) ---
class Ghost(Character):
    def __init__(self, start_x, start_y, color, pathfinding_func): 
        super().__init__(start_x, start_y, color, CELL_SIZE // 2 - 2)
        self.path = []
        self.path_index = 0
        self.speed = 2 
        self.pathfinding_func = pathfinding_func # Armazena a função (DFS, BFS, Dijkstra, ou a IA de Clyde)

    # SOBRESCRITA: Desenha o Fantasma como um QUADRADO
    def draw(self, surface):
        """Desenha o fantasma como um quadrado arredondado."""
        half_size = self.radius 
        rect_x = int(self.x - half_size)
        rect_y = int(self.y - half_size)
        rect_size = half_size * 2
        
        # Cria um retângulo (quadrado) com o tamanho do Pac-Man
        rect = pygame.Rect(rect_x, rect_y, rect_size, rect_size)
        
        # Desenha o quadrado com bordas arredondadas (radius=5)
        pygame.draw.rect(surface, self.color, rect, 0, border_radius=5)
        
        # Atualiza a posição do hitbox
        self.rect.center = (int(self.x), int(self.y))
        
    def update(self, pacman_pos):
        current_col, current_row = self.get_grid_pos()
        target_col, target_row = pacman_pos

        # Verifica se o fantasma está no centro da célula
        is_centered_x = abs(self.x - (current_col * CELL_SIZE + CELL_SIZE // 2)) < 1
        is_centered_y = abs(self.y - (current_row * CELL_SIZE + CELL_SIZE // 2)) < 1
        is_centered = is_centered_x and is_centered_y

        if is_centered:
            # Garante que a posição é perfeita
            self.x = current_col * CELL_SIZE + CELL_SIZE // 2
            self.y = current_row * CELL_SIZE + CELL_SIZE // 2
            self.dx, self.dy = 0, 0 

            # A. Se o caminho acabou ou não existe, calcula um novo
            if self.path_index >= len(self.path):
                # A função pathfinding_func é chamada com 4 argumentos
                self.path = self.pathfinding_func(current_col, current_row, pacman_pos, MAZE)
                self.path_index = 0
            
            # B. Prepara o movimento para o próximo passo no caminho
            if self.path and self.path_index < len(self.path):
                next_c, next_r = self.path[self.path_index]
                
                # Define a direção (pixel)
                self.dx = next_c - current_col
                self.dy = next_r - current_row
                
                self.dx *= self.speed
                self.dy *= self.speed
                
                self.path_index += 1
            else:
                self.dx, self.dy = 0, 0
                
        # C. Executa o movimento (pixel a pixel)
        self.x += self.dx
        self.y += self.dy

# --- 8. FUNÇÕES DE DESENHO DO JOGO (INALTERADAS) ---

def draw_maze(surface, maze):
    """Desenha as paredes do labirinto."""
    for r in range(GRID_HEIGHT):
        for c in range(GRID_WIDTH):
            if maze[r][c] == 1:
                # Desenha o bloco de parede
                rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(surface, AZUL_ESCURO, rect, 0, 5) # Bordas arredondadas (5)

def draw_pellets(surface, pellet_list):
    """Desenha os pontos comestíveis."""
    for x, y in pellet_list:
        pygame.draw.circle(surface, BRANCO, (x, y), 5) # Raio de 5

def display_message(surface, message, color=BRANCO):
    """Exibe uma mensagem centralizada na tela."""
    text_surface = FONT.render(message, True, color)
    text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
    surface.blit(text_surface, text_rect)

# --- 9. LOOP PRINCIPAL DO JOGO (INALTERADA) ---

def main():
    global PELLET_LIST, MAZE
    
    # Cria os personagens
    pacman = Pacman(1, 1) 
    
    # Blinky (Vermelho): DFS (Explorador)
    blinky = Ghost(12, 9, VERMELHO, dfs_find_path) 
    # Pinky (Rosa): BFS (Caminho mais curto)
    pinky = Ghost(11, 9, ROSA, bfs_find_path) 
    # Inky (Azul Claro): Dijkstra (Caminho mais curto)
    inky = Ghost(13, 9, AZUL_CLARO, dijkstra_find_path)
    # Clyde (Laranja): Lógica de "Tímido" (persegue se longe, foge se perto)
    clyde = Ghost(14, 9, LARANJA, clyde_targeting)

    all_ghosts = [blinky, pinky, inky, clyde] # Lista de fantasmas

    game_state = "RUNNING" # Estados: "RUNNING", "GAME_OVER", "WIN"

    running = True
    while running:
        # A. TRATAMENTO DE EVENTOS
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if game_state == "RUNNING":
                if event.type == pygame.KEYDOWN:
                    pacman.handle_input(event.key)
            
            if game_state in ["GAME_OVER", "WIN"]:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    # Reinicia o jogo
                    global PELLET_LIST
                    PELLET_LIST = []
                    for r in range(GRID_HEIGHT):
                        for c in range(GRID_WIDTH):
                            if MAZE[r][c] == 0:
                                PELLET_LIST.append((c * CELL_SIZE + CELL_SIZE // 2, r * CELL_SIZE + CELL_SIZE // 2))
                    pacman = Pacman(1, 1)
                    blinky = Ghost(12, 9, VERMELHO, dfs_find_path) 
                    pinky = Ghost(11, 9, ROSA, bfs_find_path)
                    inky = Ghost(13, 9, AZUL_CLARO, dijkstra_find_path)
                    clyde = Ghost(14, 9, LARANJA, clyde_targeting)
                    all_ghosts = [blinky, pinky, inky, clyde]
                    game_state = "RUNNING"

        # B. LÓGICA DO JOGO (UPDATE)
        if game_state == "RUNNING":
            pacman.update()
            
            pacman_grid_pos = pacman.get_grid_pos() 
            
            # Atualiza todos os fantasmas
            for ghost in all_ghosts:
                # O clyde_targeting precisa da posição do Pac-Man para sua lógica de distância.
                ghost.update(pacman_grid_pos) 

            # Lógica para comer pontos
            pacman.eat_pellets(PELLET_LIST)

            # Checa vitória
            if not PELLET_LIST:
                game_state = "WIN"

            # Checa colisão Pac-Man vs Fantasmas
            for ghost in all_ghosts:
                if pygame.sprite.collide_rect(pacman, ghost):
                    game_state = "GAME_OVER"
                    break

        # C. DESENHO / RENDERIZAÇÃO
        TELA.fill(PRETO)
        
        draw_maze(TELA, MAZE)
        draw_pellets(TELA, PELLET_LIST)
        
        pacman.draw(TELA)
        
        # Desenha todos os fantasmas
        for ghost in all_ghosts:
            ghost.draw(TELA)

        # Desenha a pontuação
        score_text = FONT.render(f"Pontos: {pacman.score}", True, BRANCO)
        TELA.blit(score_text, (10, SCREEN_HEIGHT - 30))

        # Exibe mensagens de estado
        if game_state == "GAME_OVER":
            display_message(TELA, "GAME OVER! Pressione ESPAÇO para Recomeçar.")
        elif game_state == "WIN":
            display_message(TELA, "VITÓRIA! Pressione ESPAÇO para Recomeçar.")
        
        # D. ATUALIZA A TELA E DEFINE FPS
        pygame.display.flip()
        CLOCK.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()