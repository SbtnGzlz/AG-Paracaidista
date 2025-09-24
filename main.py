#Librerias para el fondo, animaciones y cosas aleatorias
import pygame
import random
import math

pygame.init()

#Ponemos el tamaño de la pantalla y fps a los que se moverá t0d0
WIDTH, HEIGHT = 900, 600
FPS = 60

#Aca ponemos la velocidad de caida, caida con paracaidas y velocidad maxima de caida
GRAVITY = 0.45
PARACHUTE_TARGET_V = 2.6    #Se trata de amortiguar hasta que la velocidad sea esa
MAX_FREEFALL_V = 22.0

#Cantidad de viento que afectara al paracaidista y velocidad maxima para aterrizar
WIND_BASE = 2.0
SURVIVAL_V_THRESHOLD = 4.2

#Esa es la cantidad de generaciones que más o menos queremos que sean (iteraciones)
TARGET_GEN = 25

#Porcentajes para que los genes muten
BIG_MUT_BASE = 0.06             #Probabilidad de que un gen mute en un hijo
START_SMALL_MUT_PROB = 0.72     #Prob. Mutaciones en cada inicio y final de periodo
END_SMALL_MUT_PROB = 0.12       #Cada que avanza una generacion se va reduciendo 12%

START_STEP_P = 28
END_STEP_P = 2
START_STEP_V = 5
END_STEP_V = 1
START_STEP_R = 4
END_STEP_R = 1

#Se evalua 5 veces cada candidato para ver si es apto
EVALUATIONS_PER_CANDIDATE = 5
ACCEPT_ONLY_IF_BETTER = True    #Se acepta si es mejor que el padre
VISUAL_SLOW_FACTOR = 0.72       #Para que visualmente caiga mas lento

#Aca definimos el color que tendrá el fondo del programa o jueguito
WHITE = (255,255,255); BLACK = (0,0,0); BLUE = (135,206,235)
GREEN = (34,139,34); RED = (255,0,0); GRAY = (230,230,230)
def clamp(v,a,b): return max(a, min(b, v))

#Aca le damos al paracaidista los genes iniciales, escogidos de forma aleatoria en caso de no pasarle antes ninguno
class Paratrooper:
    def __init__(self, genes=None):
        if genes is None:
            self.genes = {'P': random.randint(0,100),
                          'V': random.randint(1,20),
                          'R': random.randint(1,15),
                          'T': random.randint(0,100)}
        else:
            self.genes = genes.copy()
        self.reset()

    #Cuando queramos reiniciar el programa dandole a Setup, volvera t0d0 al estado inicial del programa
    def reset(self):
        self.x = WIDTH//2 + random.randint(-60,60)
        self.y = 50
        self.vel_y = 4.0 + (self.genes['V'] * 0.5) + random.uniform(0.0, 0.25)
        self.vel_x = random.uniform(-0.6, 0.6)
        self.parachute_opened = False
        self.open_y = None
        self.landed = False
        self.alive = True
        self.fitness = 0.0
        self.ground_y = HEIGHT - 90

    #Aca se abre el paracaidas cuando llegue al frame P, aplica el viento, reduce la velocidad...
    def update(self, ticks):
        if self.landed: return
        height_factor = (self.ground_y - self.y) / (self.ground_y - 50)
        if (not self.parachute_opened) and (height_factor <= (self.genes['P'] / 100.0)):
            self.parachute_opened = True
            self.open_y = self.y
        wind_amp = (15 - self.genes['R']) / 15.0 * WIND_BASE
        wind = math.sin((ticks / 420.0) + (self.x / 60.0)) * wind_amp
        self.vel_x += wind * 0.02
        if self.parachute_opened:
            self.vel_y += (PARACHUTE_TARGET_V - self.vel_y) * 0.12
            res = self.genes['R'] / 15.0
            self.vel_x *= (1 - res * 0.065)
            self.vel_x = clamp(self.vel_x, -6, 6)
        else:
            self.vel_y += GRAVITY
            if self.vel_y > MAX_FREEFALL_V:
                self.vel_y = MAX_FREEFALL_V
        if self.y > self.ground_y - 130:
            tf = self.genes['T'] / 100.0
            if tf > 0.76:
                self.vel_x *= 0.82
                if self.parachute_opened:
                    self.vel_y *= 0.92
        self.x += self.vel_x
        self.y += self.vel_y
        if self.x < 0:
            self.x = 0; self.vel_x *= -0.5
        if self.x > WIDTH:
            self.x = WIDTH; self.vel_x *= -0.5
        if self.y >= self.ground_y - 18:
            self.y = self.ground_y - 18
            self.landed = True
            self.calculate_fitness()

    #Aca miramos que tan bueno fue el aterrizaje
    def calculate_fitness(self):
        v = self.vel_y
        score_vel = 45.0 * (1.0 / (1.0 + math.exp((v - (SURVIVAL_V_THRESHOLD+3.0)) * 0.7)))
        pos_score = max(0.0, 40.0 - abs(self.x - WIDTH//2) / 3.0)
        if self.open_y is not None:
            opening_fraction = (self.ground_y - self.open_y) / (self.ground_y - 50)
            opening_score = 30.0 * opening_fraction
        else:
            opening_score = 0.0
        if self.parachute_opened:
            diff = max(0.0, SURVIVAL_V_THRESHOLD - self.vel_y)
            survival_score = 40.0 * (diff / (SURVIVAL_V_THRESHOLD + 2.0))
            survival_score = clamp(survival_score, 0.0, 40.0)
        else:
            survival_score = 0.0
        self.fitness = score_vel + pos_score + opening_score + survival_score
        self.alive = (self.parachute_opened and (self.vel_y <= SURVIVAL_V_THRESHOLD))

    #Aca es para dibujar al paracaidista en el programa
    def draw(self, screen, visual_factor=1.0):
        draw_y = self.ground_y - (self.ground_y - self.y) * visual_factor
        draw_x = int(self.x)
        if self.landed and not self.alive:
            for i in range(8):
                ang = i * 45
                ex = draw_x + math.cos(math.radians(ang)) * 18
                ey = draw_y + math.sin(math.radians(ang)) * 18
                pygame.draw.line(screen, RED, (int(draw_x), int(draw_y)), (int(ex), int(ey)), 3)
        else:
            color = GREEN if self.parachute_opened else BLACK
            pygame.draw.circle(screen, color, (draw_x, int(draw_y)), 8)
            if self.parachute_opened:
                pygame.draw.arc(screen, RED, (draw_x-22, int(draw_y)-28, 44, 34), 0, math.pi, 3)
                pygame.draw.line(screen, BLACK, (draw_x-16, int(draw_y)-16), (draw_x, int(draw_y)), 2)
                pygame.draw.line(screen, BLACK, (draw_x+16, int(draw_y)-16), (draw_x, int(draw_y)), 2)

#Aca se mira como seran las mutaciones para la generacion
def get_mutation_params_for_gen(gen):
    progress = min(gen / TARGET_GEN, 1.0)
    small_prob = START_SMALL_MUT_PROB * (1.0 - progress) + END_SMALL_MUT_PROB * progress
    step_p = int(START_STEP_P * (1.0 - progress) + END_STEP_P * progress)
    step_v = int(START_STEP_V * (1.0 - progress) + END_STEP_V * progress)
    step_r = int(START_STEP_R * (1.0 - progress) + END_STEP_R * progress)
    return small_prob, step_p, step_v, step_r

#Aca se crea el hijo mutado a partir de los datos del padre
def mutate_genes(parent_genes, generation):
    child = parent_genes.copy()
    small_prob, step_p, step_v, step_r = get_mutation_params_for_gen(generation)
    for g in child:
        if random.random() < BIG_MUT_BASE:
            if g in ('P','T'):
                child[g] = random.randint(0,100)
            elif g == 'V':
                child[g] = random.randint(1,20)
            elif g == 'R':
                child[g] = random.randint(1,15)
        elif random.random() < small_prob:
            if g in ('P','T'):
                child[g] = int(clamp(child[g] + random.randint(-step_p, step_p), 0, 100))
            elif g == 'V':
                child[g] = int(clamp(child[g] + random.randint(-step_v, step_v), 1, 20))
            elif g == 'R':
                child[g] = int(clamp(child[g] + random.randint(-step_r, step_r), 1, 15))
    return child

#Aca creamos el padre inicial para que sea malo de por si
def bad_initial_parent():
    return {
        'P': random.randint(0, 12),
        'V': random.randint(15, 20),
        'R': random.randint(1, 5),
        'T': random.randint(0, 10)
    }

#Solo es una visual para las letras
def pretty(genes):
    return f"P={genes['P']:3d}   V={genes['V']:2d}   R={genes['R']:2d}   T={genes['T']:3d}"

def draw_button(screen, txt, x,y,w,h,col,font):
    pygame.draw.rect(screen, col, (x,y,w,h))
    pygame.draw.rect(screen, BLACK, (x,y,w,h), 2)
    s = font.render(txt, True, BLACK)
    r = s.get_rect(center=(x+w//2, y+h//2))
    screen.blit(s, r)
    return pygame.Rect(x,y,w,h)

def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Algoritmo genetico - Paracaidista")
    clock = pygame.time.Clock()

    font_title = pygame.font.Font(None, 34)
    font_big = pygame.font.Font(None, 26)
    font_med = pygame.font.Font(None, 20)
    font_small = pygame.font.Font(None, 18)

    parent_genes = bad_initial_parent()
    parent_fitness = None
    best_ever_genes = None
    best_ever_fitness = -1.0

    candidate_genes = mutate_genes(parent_genes, 0)
    candidate = Paratrooper(candidate_genes)

    generation = 0
    last_info = None
    landing_events = []

    go_rect = pygame.Rect(30, 30, 100, 48)
    setup_rect = pygame.Rect(150, 30, 180, 48)

    running = True
    running_sim = False
    ticks = 0

    while running:
        dt = clock.tick(FPS)
        ticks += dt

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                m = ev.pos
                if go_rect.collidepoint(m):
                    if not running_sim:
                        candidate.reset()
                        running_sim = True
                if setup_rect.collidepoint(m):
                    parent_genes = bad_initial_parent()
                    parent_fitness = None
                    best_ever_genes = None
                    best_ever_fitness = -1.0
                    candidate_genes = mutate_genes(parent_genes, 0)
                    candidate = Paratrooper(candidate_genes)
                    generation = 0
                    last_info = None
                    landing_events.clear()
                    running_sim = False

        if running_sim:
            candidate.update(ticks)
            if candidate.landed:
                running_sim = False
                fitnesss = [candidate.fitness]
                for _ in range(EVALUATIONS_PER_CANDIDATE - 1):
                    temp = Paratrooper(candidate.genes.copy())
                    temp.reset()
                    ticks_tmp = ticks
                    while not temp.landed:
                        temp.update(ticks_tmp)
                        ticks_tmp += 12
                    fitnesss.append(temp.fitness)
                avg_fitness = sum(fitnesss) / len(fitnesss)
                generation += 1
                last_info = {'genes': candidate.genes.copy(),
                             'fitness': candidate.fitness,
                             'avg_fitness': avg_fitness,
                             'alive': candidate.alive,
                             'vel_y': candidate.vel_y,
                             'x': candidate.x,
                             'y': candidate.y,
                             'open_y': candidate.open_y,
                             'gen': generation}
                landing_events.append({'x': candidate.x, 'y': candidate.y, 'alive': candidate.alive})

                if parent_fitness is None:
                    accept = True
                else:
                    if ACCEPT_ONLY_IF_BETTER:
                        accept = (avg_fitness >= parent_fitness)
                    else:
                        if avg_fitness >= parent_fitness:
                            accept = True
                        else:
                            accept_prob = 0.30 * max(0.0, (1.0 - generation / (TARGET_GEN * 1.5)))
                            accept = (random.random() < accept_prob)

                if accept:
                    parent_genes = candidate.genes.copy()
                    parent_fitness = avg_fitness

                if avg_fitness > best_ever_fitness:
                    best_ever_fitness = avg_fitness
                    best_ever_genes = candidate.genes.copy()

                candidate_genes = mutate_genes(parent_genes, generation)
                candidate = Paratrooper(candidate_genes)

        screen.fill(BLUE)
        pygame.draw.rect(screen, GREEN, (0, HEIGHT-90, WIDTH, 90))

        for ev in landing_events:
            draw_x = int(ev['x'])
            draw_y = int((HEIGHT-90) - ((HEIGHT-90) - ev['y']) * VISUAL_SLOW_FACTOR)
            if ev['alive']:
                pole_h = 18
                pole_x = draw_x
                pole_y = draw_y - pole_h
                pygame.draw.line(screen, BLACK, (pole_x, draw_y), (pole_x, pole_y), 3)
                pygame.draw.polygon(screen, GREEN, [(pole_x, pole_y), (pole_x+18, pole_y+8), (pole_x, pole_y+12)])
                pygame.draw.circle(screen, GREEN, (draw_x, draw_y+6), 4)
            else:
                s = 10
                pygame.draw.line(screen, RED, (draw_x - s, draw_y - s), (draw_x + s, draw_y + s), 3)
                pygame.draw.line(screen, RED, (draw_x + s, draw_y - s), (draw_x - s, draw_y + s), 3)
                pygame.draw.circle(screen, RED, (draw_x, draw_y), 14, 2)

        if candidate:
            candidate.draw(screen, visual_factor=VISUAL_SLOW_FACTOR)

        draw_button(screen, "Caer", go_rect.x, go_rect.y, go_rect.width, go_rect.height, GRAY if running_sim else WHITE, font_big)
        draw_button(screen, "Reiniciar", setup_rect.x, setup_rect.y, setup_rect.width, setup_rect.height, WHITE, font_big)

        right_x = 520
        y0 = 32
        screen.blit(font_title.render(f"Generación: {generation}", True, BLACK), (right_x, y0))
        screen.blit(font_med.render("Padre:", True, BLACK), (right_x, y0+50))
        screen.blit(font_med.render(pretty(parent_genes), True, BLACK), (right_x, y0+74))
        screen.blit(font_small.render(f"Fitness padre: {'N/A' if parent_fitness is None else f'{parent_fitness:.2f}'}", True, BLACK), (right_x, y0+100))
        screen.blit(font_med.render("Paracaidista actual:", True, BLACK), (right_x, y0+132))
        screen.blit(font_med.render(pretty(candidate.genes), True, BLACK), (right_x, y0+156))

        if last_info is not None:
            screen.blit(font_med.render("Última evaluación:", True, BLACK), (right_x, y0+198))
            screen.blit(font_small.render(pretty(last_info['genes']), True, BLACK), (right_x, y0+222))
            screen.blit(font_small.render(f"Fitness (act): {last_info['fitness']:.2f}", True, BLACK), (right_x, y0+246))
            screen.blit(font_small.render(f"Fitness (prom): {last_info['avg_fitness']:.2f}", True, BLACK), (right_x, y0+268))
            alive_txt = "¡Buen aterrizaje! :)" if last_info['alive'] else "Se estrelló"
            alive_col = GREEN if last_info['alive'] else RED
            screen.blit(font_small.render(alive_txt, True, alive_col), (right_x, y0+292))
            screen.blit(font_small.render(f"Vel_y al aterrizar: {last_info['vel_y']:.2f}", True, BLACK), (right_x, y0+340))

            if last_info['open_y'] is not None:
                screen.blit(font_small.render(f"Apertura y: {int(last_info['open_y'])}", True, BLACK), (right_x, y0+364))

        screen.blit(font_small.render(f"Mejor histórico: {best_ever_fitness:.2f}", True, BLACK), (30, HEIGHT-60))
        if best_ever_genes is not None:
            screen.blit(font_small.render("Mejores genes: " + pretty(best_ever_genes), True, BLACK), (30, HEIGHT-36))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
