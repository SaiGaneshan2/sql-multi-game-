import pygame, random, sys

pygame.init()
WIDTH, HEIGHT = 500, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
FONT = pygame.font.SysFont("consolas", 24)
BIG = pygame.font.SysFont("consolas", 30)

# Example query set
QUERIES = [
    ("SELECT name ____ employees", "FROM", ["FROM","WHERE","JOIN","UPDATE","INSERT","DELETE"]),
    ("SELECT * FROM employees WHERE age ____ 30", ">", [">","<","=","<=",">=","<>"]),
    ("SELECT COUNT(*) ____ employees", "FROM", ["FROM","ON","GROUP","VALUES","UPDATE","DELETE"])
]

LANES = 3
LANE_WIDTH = WIDTH // LANES

class Car:
    def __init__(self):
        self.lane = LANES//2
        self.rect = pygame.Rect(self.lane*LANE_WIDTH+LANE_WIDTH//4, HEIGHT-100, LANE_WIDTH//2, 60)
        self.color = (80,200,120)
        self.speed = 5
    def move_left(self):
        if self.lane > 0:
            self.lane -= 1
            self.rect.x = self.lane*LANE_WIDTH+LANE_WIDTH//4
    def move_right(self):
        if self.lane < LANES-1:
            self.lane += 1
            self.rect.x = self.lane*LANE_WIDTH+LANE_WIDTH//4
    def draw(self, surf):
        pygame.draw.rect(surf, self.color, self.rect)

class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 10
        self.rect = pygame.Rect(x-3, y, 6, 15)
        
    def update(self):
        self.y -= self.speed
        self.rect.y = self.y
        
    def draw(self, surf):
        pygame.draw.rect(surf, (255, 255, 0), self.rect)  # Yellow bullets

class Gate:
    def __init__(self, lane, text, correct):
        self.lane = lane
        self.text = text
        self.correct = correct
        self.y = -60
        self.rect = pygame.Rect(lane*LANE_WIDTH, self.y, LANE_WIDTH, 60)
    def update(self, speed):
        self.y += speed
        self.rect.y = self.y
    def draw(self, surf):
        pygame.draw.rect(surf, (40,40,80), self.rect)
        pygame.draw.rect(surf, (255,255,255), self.rect,2)
        txt = FONT.render(self.text, True, (255,255,0))
        surf.blit(txt, txt.get_rect(center=self.rect.center))

def new_question():
    q, ans, choices = random.choice(QUERIES)
    return q, ans, choices

def main():
    car = Car()
    question, answer, choices = new_question()
    gates = []
    bullets = []
    score = 0
    spawn_timer, spawn_interval = 0, 4000  # ms - slower spawning (4 seconds instead of 2)
    game_speed = 2  # slower movement speed
    msg = ""

    running = True
    while running:
        dt = clock.tick(60)
        spawn_timer += dt

        for e in pygame.event.get():
            if e.type == pygame.QUIT: running = False
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_LEFT: car.move_left()
                if e.key == pygame.K_RIGHT: car.move_right()
                if e.key == pygame.K_SPACE:  # Spacebar to shoot
                    # Shoot bullet from center of car
                    bullet_x = car.rect.centerx
                    bullet_y = car.rect.top
                    bullets.append(Bullet(bullet_x, bullet_y))

        # spawn new gates for current question
        if spawn_timer > spawn_interval:
            spawn_timer = 0
            # Select 3 choices: ensure correct answer is included
            available_choices = choices.copy()
            selected_choices = [answer]  # Always include correct answer
            available_choices.remove(answer)  # Remove it from available pool
            # Add 2 random wrong choices
            selected_choices.extend(random.sample(available_choices, 2))
            random.shuffle(selected_choices)  # Randomize positions
            gates.clear()
            for i, choice in enumerate(selected_choices):
                gates.append(Gate(i, choice, choice==answer))

        # update gates
        for g in gates[:]:
            g.update(game_speed)
            if g.y > HEIGHT:
                gates.remove(g)
                
        # update bullets
        for bullet in bullets[:]:
            bullet.update()
            if bullet.y < 0:
                bullets.remove(bullet)

        # bullet-gate collision
        for bullet in bullets[:]:
            for g in gates[:]:
                if bullet.rect.colliderect(g.rect):
                    bullets.remove(bullet)
                    if g.correct:
                        score += 5
                        msg = "Correct! Nice shot!"
                        game_speed += 0.5
                    else:
                        score -= 2
                        msg = "Wrong answer!"
                        game_speed = max(1, game_speed-0.5)
                    # next question
                    question, answer, choices = new_question()
                    gates.clear()
                    break

        # draw
        screen.fill((10,10,30))

        # lanes
        for i in range(1, LANES):
            pygame.draw.line(screen, (100,100,100), (i*LANE_WIDTH,0),(i*LANE_WIDTH,HEIGHT),2)

        # car
        car.draw(screen)

        # gates
        for g in gates:
            g.draw(screen)
            
        # bullets
        for bullet in bullets:
            bullet.draw(screen)

        # UI - Question with text wrapping
        font_size = 28  # smaller font for better fit
        question_font = pygame.font.Font(None, font_size)
        
        # Split long questions into multiple lines
        words = question.split()
        lines = []
        current_line = ""
        line_width = WIDTH - 40  # padding from edges
        
        for word in words:
            test_line = current_line + word + " "
            test_surface = question_font.render(test_line, True, (230,230,230))
            if test_surface.get_width() > line_width and current_line:
                lines.append(current_line.strip())
                current_line = word + " "
            else:
                current_line = test_line
        
        if current_line:
            lines.append(current_line.strip())
        
        # Draw each line
        y_offset = 20
        for i, line in enumerate(lines):
            line_surface = question_font.render(line, True, (230,230,230))
            screen.blit(line_surface, (20, y_offset + i * 30))
        srf = FONT.render(f"Score: {score}", True, (255,255,0))
        screen.blit(srf, (20,80))
        ms = FONT.render(msg, True, (200,200,200))
        screen.blit(ms, (20,110))
        
        # Instructions
        inst = pygame.font.Font(None, 20).render("Use LEFT/RIGHT arrows to move, SPACEBAR to shoot", True, (150,150,150))
        screen.blit(inst, (20, HEIGHT-30))

        pygame.display.flip()

    pygame.quit(); sys.exit()

if __name__ == "__main__":
    main()
