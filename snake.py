# importing libraries
import pygame
import time
import random
import json
from groq import Groq

snake_speed = 15

# Window size
window_x = 720
window_y = 480

# Initialize Groq client
client = Groq(api_key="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")

# defining colors
black = pygame.Color(0, 0, 0)
white = pygame.Color(255, 255, 255)
red = pygame.Color(255, 0, 0)
green = pygame.Color(0, 255, 0)
blue = pygame.Color(0, 0, 255)
yellow = pygame.Color(255, 255, 0)
orange = pygame.Color(255, 165, 0)
purple = pygame.Color(128, 0, 128)
cyan = pygame.Color(0, 255, 255)
pink = pygame.Color(255, 20, 147)

# Enhanced colors for better UI
dark_green = pygame.Color(0, 150, 0)
light_green = pygame.Color(144, 238, 144)
dark_blue = pygame.Color(0, 0, 139)
light_blue = pygame.Color(173, 216, 230)
gold = pygame.Color(255, 215, 0)
silver = pygame.Color(192, 192, 192)
dark_gray = pygame.Color(64, 64, 64)
light_gray = pygame.Color(211, 211, 211)

# Initialising pygame
pygame.init()

# Initialise game window
pygame.display.set_caption('Sai Snakes')
game_window = pygame.display.set_mode((window_x, window_y))

# FPS (frames per second) controller
fps = pygame.time.Clock()

# defining snake default position
snake_position = [100, 100]

# defining first 4 blocks of snake body
snake_body = [[100, 100],
              [90, 100],
              [80, 100],
              [70, 100]
              ]

# SQL keywords and their positions (now 6 options)
sql_keywords = []
keyword_positions = []
keyword_colors = [green, red, blue, yellow, orange, purple]
correct_answer = ""

# Game state
current_question = ""
question_number = 0
loading_new_question = False
feedback_message = ""
feedback_timer = 0

# Auto-generation settings
auto_generate_timer = 0
auto_generate_interval = 600  # Generate new question every 600 frames (10 seconds at 60fps)
last_question_time = 0

# Visual effects
particles = []
screen_shake = 0

# setting default snake direction towards
# right
direction = 'RIGHT'
change_to = direction

# initial score
score = 0

# Function to generate SQL question using Groq
def generate_sql_question():
    global current_question, sql_keywords, correct_answer, question_number, loading_new_question, auto_generate_timer
    
    try:
        question_number += 1
        loading_new_question = True
        auto_generate_timer = 0  # Reset timer when generating new question
        
        # Create more varied prompts for unique questions
        difficulty_levels = ["beginner", "intermediate", "advanced"]
        difficulty = difficulty_levels[min(2, (question_number - 1) // 5)]  # Increase difficulty every 5 questions
        
        sql_concepts = [
            "SELECT with FROM", "WHERE clauses", "INNER JOIN operations", "LEFT JOIN operations", 
            "RIGHT JOIN operations", "FULL OUTER JOIN", "CROSS JOIN", "INSERT statements",
            "UPDATE statements", "DELETE statements", "GROUP BY with HAVING", "ORDER BY sorting", 
            "UNION operations", "UNION ALL", "subqueries", "correlated subqueries", "EXISTS subqueries",
            "CREATE TABLE", "ALTER TABLE", "DROP TABLE", "INDEX creation", "VIEW creation",
            "DISTINCT usage", "LIKE patterns", "REGEXP patterns", "IN conditions", "NOT IN conditions",
            "BETWEEN ranges", "IS NULL checks", "CASE statements", "WHEN conditions", 
            "aggregate functions", "window functions", "ROW_NUMBER", "RANK functions", "PARTITION BY",
            "OVER clauses", "stored procedures", "triggers", "transactions", "COMMIT statements",
            "ROLLBACK statements", "SAVEPOINT", "foreign keys", "primary keys", "constraints",
            "CHECK constraints", "UNIQUE constraints", "DEFAULT values", "AUTO_INCREMENT",
            "database normalization", "PIVOT operations", "UNPIVOT operations", "CTE expressions",
            "recursive CTEs", "MERGE statements", "UPSERT operations", "bulk operations",
            "string functions", "date functions", "mathematical functions", "conditional functions",
            "data type conversions", "CAST operations", "CONVERT functions", "schema operations",
            "user management", "GRANT permissions", "REVOKE permissions", "database backup",
            "data migration", "performance optimization", "query execution plans", "indexing strategies"
        ]
        
        chosen_concept = sql_concepts[(question_number - 1) % len(sql_concepts)]
        
        # Create prompt for Groq with more advanced requirements
        prompt = f"""Generate a comprehensive SQL learning question for a game (Question #{question_number}). 
Focus on: {chosen_concept} (Difficulty: {difficulty})

Return ONLY a valid JSON object with this exact format:
{{
    "question": "SQL query with one blank marked with ____",
    "options": ["option1", "option2", "option3", "option4", "option5", "option6"],
    "correct_answer": "the_correct_option"
}}

Requirements:
- Cover ADVANCED SQL topics including: JOINs, subqueries, window functions, CTEs, stored procedures, triggers, transactions, constraints, normalization, optimization, etc.
- Include {chosen_concept} concept with real-world scenarios
- {difficulty} difficulty level with complex database operations
- Use realistic table names and column names (users, orders, products, employees, departments, etc.)
- Include advanced SQL features like PARTITION BY, OVER, ROW_NUMBER, RANK, CASE WHEN, etc.
- Exactly 6 options where only 1 is correct and 5 are wrong but plausible SQL keywords
- Make it different from basic SELECT/FROM questions
- Focus on professional database development scenarios
- Be creative, educational, and challenging

Advanced example formats:
{{
    "question": "SELECT name, ROW_NUMBER() ____ (PARTITION BY department ORDER BY salary DESC) as rank FROM employees",
    "options": ["OVER", "WITH", "BY", "FROM", "WHERE", "HAVING"],
    "correct_answer": "OVER"
}}

{{
    "question": "WITH sales_cte AS (SELECT * FROM sales) SELECT * ____ sales_cte WHERE total > 1000",
    "options": ["FROM", "WITH", "AS", "INTO", "BY", "OVER"],
    "correct_answer": "FROM"
}}"""

        # Call Groq API
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model="llama3-8b-8192",
            temperature=0.7,
            max_tokens=200
        )
        
        # Parse the response
        response_text = chat_completion.choices[0].message.content.strip()
        
        # Find JSON in the response
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx != -1 and end_idx != -1:
            json_text = response_text[start_idx:end_idx]
            question_data = json.loads(json_text)
            
            current_question = question_data["question"]
            sql_keywords = question_data["options"]
            correct_answer = question_data["correct_answer"]
            
            # Ensure we have exactly 6 options
            while len(sql_keywords) < 6:
                sql_keywords.append("OPTION")
            sql_keywords = sql_keywords[:6]
            
            loading_new_question = False
            print(f"Generated Q{question_number}: {current_question}")
            return True
        else:
            raise Exception("No valid JSON found in response")
            
    except Exception as e:
        print(f"Error generating question: {e}")
        loading_new_question = False
        # Advanced fallback questions with complex SQL concepts
        fallback_questions = [
            {
                "question": "SELECT name, ROW_NUMBER() ____ (PARTITION BY department ORDER BY salary DESC) as rank FROM employees",
                "options": ["OVER", "WITH", "BY", "FROM", "WHERE", "HAVING"],
                "correct_answer": "OVER"
            },
            {
                "question": "WITH sales_cte AS (SELECT * FROM sales) SELECT * ____ sales_cte WHERE total > 1000",
                "options": ["FROM", "WITH", "AS", "INTO", "BY", "OVER"],
                "correct_answer": "FROM"
            },
            {
                "question": "SELECT e.name, d.department FROM employees e LEFT ____ departments d ON e.dept_id = d.id",
                "options": ["JOIN", "OUTER", "INNER", "RIGHT", "FULL", "CROSS"],
                "correct_answer": "JOIN"
            },
            {
                "question": "CREATE ____ idx_user_email ON users(email) WHERE email IS NOT NULL",
                "options": ["INDEX", "TABLE", "VIEW", "TRIGGER", "PROCEDURE", "FUNCTION"],
                "correct_answer": "INDEX"
            },
            {
                "question": "SELECT * FROM orders WHERE EXISTS (SELECT 1 FROM customers ____ customers.id = orders.customer_id)",
                "options": ["WHERE", "FROM", "JOIN", "ON", "HAVING", "GROUP"],
                "correct_answer": "WHERE"
            },
            {
                "question": "UPDATE products SET price = price * 1.1 ____ category = 'Electronics'",
                "options": ["WHERE", "SET", "FROM", "JOIN", "HAVING", "GROUP"],
                "correct_answer": "WHERE"
            },
            {
                "question": "SELECT customer_id, SUM(amount) FROM orders GROUP BY customer_id ____ SUM(amount) > 1000",
                "options": ["HAVING", "WHERE", "ORDER", "BY", "LIMIT", "OFFSET"],
                "correct_answer": "HAVING"
            },
            {
                "question": "ALTER TABLE users ____ CONSTRAINT fk_department FOREIGN KEY (dept_id) REFERENCES departments(id)",
                "options": ["ADD", "DROP", "MODIFY", "CHANGE", "RENAME", "CREATE"],
                "correct_answer": "ADD"
            },
            {
                "question": "SELECT CASE ____ age < 18 THEN 'Minor' ELSE 'Adult' END as age_group FROM users",
                "options": ["WHEN", "IF", "WHERE", "THEN", "ELSE", "END"],
                "correct_answer": "WHEN"
            },
            {
                "question": "GRANT SELECT, INSERT ____ users TO 'app_user'@'localhost'",
                "options": ["ON", "TO", "FROM", "IN", "AT", "FOR"],
                "correct_answer": "ON"
            },
            {
                "question": "SELECT * FROM (SELECT * FROM users WHERE active = 1) ____ subquery WHERE age > 25",
                "options": ["AS", "FROM", "WHERE", "JOIN", "ON", "WITH"],
                "correct_answer": "AS"
            },
            {
                "question": "INSERT INTO users (name, email) VALUES ('John', 'john@email.com') ____ DUPLICATE KEY UPDATE name = VALUES(name)",
                "options": ["ON", "WHERE", "IF", "WHEN", "ELSE", "CASE"],
                "correct_answer": "ON"
            },
            {
                "question": "SELECT name, DENSE_RANK() OVER (____ BY salary DESC) as rank FROM employees",
                "options": ["ORDER", "PARTITION", "GROUP", "SORT", "RANK", "ROW"],
                "correct_answer": "ORDER"
            },
            {
                "question": "CREATE TRIGGER update_timestamp ____ UPDATE ON users FOR EACH ROW SET NEW.updated_at = NOW()",
                "options": ["BEFORE", "AFTER", "INSTEAD", "ON", "FOR", "WHEN"],
                "correct_answer": "BEFORE"
            },
            {
                "question": "SELECT * FROM users WHERE id ____ (SELECT customer_id FROM orders GROUP BY customer_id HAVING COUNT(*) > 5)",
                "options": ["IN", "EXISTS", "NOT", "ANY", "ALL", "SOME"],
                "correct_answer": "IN"
            }
        ]
        
        question_data = random.choice(fallback_questions)
        current_question = question_data["question"]
        sql_keywords = question_data["options"]
        correct_answer = question_data["correct_answer"]
        
        return True

# Function to handle automatic question generation
def auto_generate_question():
    global auto_generate_timer, auto_generate_interval
    
    # Only auto-generate if not currently loading and timer is up
    if not loading_new_question and auto_generate_timer >= auto_generate_interval:
        print("Auto-generating new question...")
        generate_sql_question()
        reset_keyword_positions()
        auto_generate_timer = 0
    else:
        auto_generate_timer += 1

# Function to reset keyword positions
def reset_keyword_positions():
    global keyword_positions
    keyword_positions = []
    for i in range(6):  # Now 6 keywords
        # More conservative positioning to avoid boundary issues
        pos = [random.randrange(2, (window_x//10) - 8) * 10,  # Leave more margin
               random.randrange(7, (window_y//10) - 2) * 10]   # Better vertical spacing
        keyword_positions.append(pos)

# Enhanced background drawing function
def draw_background():
    # Create gradient background
    for y in range(window_y):
        # Create a gradient from dark blue to black
        color_ratio = y / window_y
        r = int(0 * (1 - color_ratio) + 0 * color_ratio)
        g = int(0 * (1 - color_ratio) + 0 * color_ratio) 
        b = int(50 * (1 - color_ratio) + 10 * color_ratio)
        color = pygame.Color(r, g, b)
        pygame.draw.line(game_window, color, (0, y), (window_x, y))
    
    # Draw grid pattern
    grid_size = 20
    grid_color = pygame.Color(30, 30, 60)
    for x in range(0, window_x, grid_size):
        pygame.draw.line(game_window, grid_color, (x, 60), (x, window_y))
    for y in range(60, window_y, grid_size):
        pygame.draw.line(game_window, grid_color, (0, y), (window_x, y))

# Particle class for visual effects
class Particle:
    def __init__(self, x, y, color, size=3):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.color = color
        self.size = size
        self.life = 30
        self.max_life = 30
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size = max(1, self.size * (self.life / self.max_life))
    
    def draw(self, surface):
        if self.life > 0:
            alpha = int(255 * (self.life / self.max_life))
            color_with_alpha = (*self.color[:3], alpha)
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))

# Function to create particles
def create_particles(x, y, color, count=8):
    global particles
    for _ in range(count):
        particles.append(Particle(x, y, color))

# Enhanced snake drawing function
def draw_snake():
    for i, pos in enumerate(snake_body):
        if i == 0:  # Snake head
            # Draw head with gradient
            head_rect = pygame.Rect(pos[0], pos[1], 10, 10)
            pygame.draw.rect(game_window, light_green, head_rect)
            pygame.draw.rect(game_window, dark_green, head_rect, 2)
            
            # Draw eyes based on direction
            eye_size = 2
            if direction == 'RIGHT':
                pygame.draw.circle(game_window, white, (pos[0] + 7, pos[1] + 3), eye_size)
                pygame.draw.circle(game_window, white, (pos[0] + 7, pos[1] + 7), eye_size)
                pygame.draw.circle(game_window, black, (pos[0] + 8, pos[1] + 3), 1)
                pygame.draw.circle(game_window, black, (pos[0] + 8, pos[1] + 7), 1)
            elif direction == 'LEFT':
                pygame.draw.circle(game_window, white, (pos[0] + 3, pos[1] + 3), eye_size)
                pygame.draw.circle(game_window, white, (pos[0] + 3, pos[1] + 7), eye_size)
                pygame.draw.circle(game_window, black, (pos[0] + 2, pos[1] + 3), 1)
                pygame.draw.circle(game_window, black, (pos[0] + 2, pos[1] + 7), 1)
            elif direction == 'UP':
                pygame.draw.circle(game_window, white, (pos[0] + 3, pos[1] + 3), eye_size)
                pygame.draw.circle(game_window, white, (pos[0] + 7, pos[1] + 3), eye_size)
                pygame.draw.circle(game_window, black, (pos[0] + 3, pos[1] + 2), 1)
                pygame.draw.circle(game_window, black, (pos[0] + 7, pos[1] + 2), 1)
            elif direction == 'DOWN':
                pygame.draw.circle(game_window, white, (pos[0] + 3, pos[1] + 7), eye_size)
                pygame.draw.circle(game_window, white, (pos[0] + 7, pos[1] + 7), eye_size)
                pygame.draw.circle(game_window, black, (pos[0] + 3, pos[1] + 8), 1)
                pygame.draw.circle(game_window, black, (pos[0] + 7, pos[1] + 8), 1)
        else:  # Snake body
            # Create gradient effect for body segments
            fade_factor = max(0.3, 1 - (i * 0.05))
            body_color = pygame.Color(
                int(green.r * fade_factor),
                int(green.g * fade_factor),
                int(green.b * fade_factor)
            )
            body_rect = pygame.Rect(pos[0], pos[1], 10, 10)
            pygame.draw.rect(game_window, body_color, body_rect)
            pygame.draw.rect(game_window, dark_green, body_rect, 1)

# Enhanced score display function
def show_score(choice, color, font, size):
    # Create score panel background
    panel_rect = pygame.Rect(10, window_y - 50, 200, 40)
    pygame.draw.rect(game_window, dark_gray, panel_rect)
    pygame.draw.rect(game_window, gold, panel_rect, 3)
    
    # Score text with glow effect
    score_font = pygame.font.SysFont(font, size, bold=True)
    score_text = f'Score: {score}'
    
    # Draw glow effect
    for offset in [(1,1), (-1,1), (1,-1), (-1,-1)]:
        glow_surface = score_font.render(score_text, True, dark_gray)
        glow_rect = glow_surface.get_rect()
        glow_rect.center = (panel_rect.centerx + offset[0], panel_rect.centery + offset[1])
        game_window.blit(glow_surface, glow_rect)
    
    # Main score text
    score_surface = score_font.render(score_text, True, gold)
    score_rect = score_surface.get_rect()
    score_rect.center = panel_rect.center
    game_window.blit(score_surface, score_rect)

# Enhanced SQL Question display function
def show_question():
    # Create header panel
    header_rect = pygame.Rect(0, 0, window_x, 60)
    pygame.draw.rect(game_window, dark_blue, header_rect)
    pygame.draw.rect(game_window, light_blue, header_rect, 2)
    
    if loading_new_question:
        loading_font = pygame.font.SysFont('times new roman', 24, bold=True)
        loading_surface = loading_font.render("🔄 Generating new question...", True, gold)
        loading_rect = loading_surface.get_rect()
        loading_rect.center = (window_x/2, 30)
        game_window.blit(loading_surface, loading_rect)
        return
    
    # Question number badge
    badge_rect = pygame.Rect(10, 10, 50, 25)
    pygame.draw.rect(game_window, gold, badge_rect)
    pygame.draw.rect(game_window, white, badge_rect, 2)
    badge_font = pygame.font.SysFont('arial', 16, bold=True)
    badge_surface = badge_font.render(f"Q{question_number}", True, black)
    badge_text_rect = badge_surface.get_rect()
    badge_text_rect.center = badge_rect.center
    game_window.blit(badge_surface, badge_text_rect)
    
    # Main question with shadow effect
    question_font = pygame.font.SysFont('times new roman', 18, bold=True)
    
    # Shadow
    shadow_surface = question_font.render(current_question, True, black)
    shadow_rect = shadow_surface.get_rect()
    shadow_rect.center = (window_x/2 + 2, 22)
    game_window.blit(shadow_surface, shadow_rect)
    
    # Main text
    question_surface = question_font.render(current_question, True, white)
    question_rect = question_surface.get_rect()
    question_rect.center = (window_x/2, 20)
    game_window.blit(question_surface, question_rect)
    
    # Instruction with better styling and auto-generation info
    instruction_font = pygame.font.SysFont('arial', 10)
    instruction_text = "🎯 Eat GREEN for +5 points & snake growth! Advanced SQL questions every 10s!"
    instruction_surface = instruction_font.render(instruction_text, True, light_gray)
    instruction_rect = instruction_surface.get_rect()
    instruction_rect.center = (window_x/2, 42)
    game_window.blit(instruction_surface, instruction_rect)
    
    # Show timer for next question
    timer_text = f"Next Q in: {max(0, (auto_generate_interval - auto_generate_timer) // 15 + 1)}s"
    timer_surface = instruction_font.render(timer_text, True, yellow)
    timer_rect = timer_surface.get_rect()
    timer_rect.center = (window_x/2, 52)
    game_window.blit(timer_surface, timer_rect)

# game over function
def game_over():
    # creating font object my_font
    my_font = pygame.font.SysFont('times new roman', 50)
    
    # creating a text surface on which text 
    # will be drawn
    game_over_surface = my_font.render(
        'Game Over! Your Score: ' + str(score), True, red)
    
    # create a rectangular object for the text 
    # surface object
    game_over_rect = game_over_surface.get_rect()
    
    # setting position of the text
    game_over_rect.midtop = (window_x/2, window_y/3)
    
    # blit will draw the text on screen
    game_window.blit(game_over_surface, game_over_rect)
    
    # Show restart instruction
    restart_font = pygame.font.SysFont('arial', 20)
    restart_surface = restart_font.render('Press SPACE to play again or ESC to quit', True, white)
    restart_rect = restart_surface.get_rect()
    restart_rect.midtop = (window_x/2, window_y/2)
    game_window.blit(restart_surface, restart_rect)
    
    pygame.display.flip()
    
    # Wait for user input
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    restart_game()
                    waiting = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    quit()
            elif event.type == pygame.QUIT:
                pygame.quit()
                quit()

# Function to handle correct answer
def handle_correct_answer():
    global score, feedback_message, feedback_timer, screen_shake, auto_generate_timer, snake_body
    score += 5
    feedback_message = "🎉 Correct! +5 points"
    feedback_timer = 60  # Show feedback for 60 frames (1 second at 60fps)
    screen_shake = 10  # Add screen shake effect
    
    # Make snake grow bigger by adding 2 segments for correct answer
    last_segment = snake_body[-1]
    snake_body.append([last_segment[0], last_segment[1]])
    snake_body.append([last_segment[0], last_segment[1]])
    
    # Create celebration particles
    create_particles(snake_position[0] + 5, snake_position[1] + 5, gold, 12)
    
    # Generate new question immediately and reset auto-timer
    print(f"Correct! Score: {score} - Snake grew bigger!")
    generate_sql_question()
    reset_keyword_positions()
    auto_generate_timer = 0  # Reset auto-generation timer

# Function to handle wrong answer
def handle_wrong_answer():
    global score, feedback_message, feedback_timer, screen_shake
    score = max(0, score - 2)
    feedback_message = "❌ Wrong! -2 points"
    feedback_timer = 60  # Show feedback for 60 frames
    screen_shake = 5  # Add smaller screen shake
    
    # Create red particles for wrong answer
    create_particles(snake_position[0] + 5, snake_position[1] + 5, red, 6)
    
    print(f"Wrong answer! Score: {score}")

# restart game function
def restart_game():
    global snake_position, snake_body, keyword_positions, score, direction, change_to, question_number, loading_new_question, auto_generate_timer, particles, screen_shake
    
    # Reset snake position
    snake_position = [100, 100]
    snake_body = [[100, 100], [90, 100], [80, 100], [70, 100]]
    
    # Reset game state
    score = 0
    direction = 'RIGHT'
    change_to = direction
    question_number = 0
    loading_new_question = False
    auto_generate_timer = 0
    particles = []
    screen_shake = 0
    
    # Generate first question
    generate_sql_question()
    reset_keyword_positions()


# Initialize the game
print("Loading first question...")
generate_sql_question()
reset_keyword_positions()
print("Game ready!")

# Add a small delay to ensure everything is loaded
time.sleep(0.5)

# Main Function
while True:
    
    # handling key events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            quit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                change_to = 'UP'
            if event.key == pygame.K_DOWN:
                change_to = 'DOWN'
            if event.key == pygame.K_LEFT:
                change_to = 'LEFT'
            if event.key == pygame.K_RIGHT:
                change_to = 'RIGHT'

    # If two keys pressed simultaneously
    # we don't want snake to move into two 
    # directions simultaneously
    if change_to == 'UP' and direction != 'DOWN':
        direction = 'UP'
    if change_to == 'DOWN' and direction != 'UP':
        direction = 'DOWN'
    if change_to == 'LEFT' and direction != 'RIGHT':
        direction = 'LEFT'
    if change_to == 'RIGHT' and direction != 'LEFT':
        direction = 'RIGHT'

    # Moving the snake
    if direction == 'UP':
        snake_position[1] -= 10
    if direction == 'DOWN':
        snake_position[1] += 10
    if direction == 'LEFT':
        snake_position[0] -= 10
    if direction == 'RIGHT':
        snake_position[0] += 10

    # Snake body growing mechanism and keyword collision detection
    snake_body.insert(0, list(snake_position))
    
    # Check collision with SQL keywords
    keyword_eaten = False
    if not loading_new_question and len(sql_keywords) > 0 and len(keyword_positions) > 0:
        keyword_font = pygame.font.SysFont('arial', 16, bold=True)  # Same font as display
        for i, keyword_pos in enumerate(keyword_positions):
            if i < len(sql_keywords):
                # Create rectangles for collision detection - match the display dimensions
                snake_rect = pygame.Rect(snake_position[0], snake_position[1], 10, 10)
                keyword_text = sql_keywords[i]
                text_surface = keyword_font.render(keyword_text, True, white)
                text_width = text_surface.get_width()
                text_height = text_surface.get_height()
                
                # Same padding as display
                padding = 12
                keyword_width = text_width + padding * 2
                keyword_height = text_height + padding
                keyword_rect = pygame.Rect(keyword_pos[0], keyword_pos[1], keyword_width, keyword_height)
                
                # Check if snake head overlaps with keyword rectangle
                if snake_rect.colliderect(keyword_rect):
                    print(f"Snake ate: {keyword_text}, Correct answer: {correct_answer}")
                    if sql_keywords[i] == correct_answer:
                        # Correct answer - snake will grow in handle_correct_answer()
                        print("Processing correct answer...")
                        handle_correct_answer()
                        keyword_eaten = True  # Snake grows due to correct answer
                        break
                    else:
                        # Wrong answer - lose points and respawn keyword, no growth
                        print("Processing wrong answer...")
                        handle_wrong_answer()
                        keyword_positions[i] = [random.randrange(2, (window_x//10) - 8) * 10, 
                                              random.randrange(7, (window_y//10) - 2) * 10]
                        keyword_eaten = False  # No growth for wrong answer
                    break
    
    # Only grow snake if keyword was eaten, otherwise remove tail
    if not keyword_eaten:
        snake_body.pop()

    # Auto-generate new questions every second
    auto_generate_question()

    # Draw enhanced background
    draw_background()
    
    # Apply screen shake effect
    shake_offset_x = 0
    shake_offset_y = 0
    if screen_shake > 0:
        shake_offset_x = random.randint(-screen_shake, screen_shake)
        shake_offset_y = random.randint(-screen_shake, screen_shake)
        screen_shake -= 1
    
    # Draw enhanced snake
    draw_snake()
    
    # Draw SQL keywords (now 6 keywords)
    if not loading_new_question and len(sql_keywords) > 0 and len(keyword_positions) > 0:
        keyword_font = pygame.font.SysFont('arial', 16, bold=True)  # Larger, bold font
        for i, keyword_pos in enumerate(keyword_positions):
            if i < len(sql_keywords):
                # Determine keyword width and height based on text length
                keyword_text = sql_keywords[i]
                text_surface = keyword_font.render(keyword_text, True, white)
                text_width = text_surface.get_width()
                text_height = text_surface.get_height()
                
                # Make boxes larger with padding
                padding = 12
                keyword_width = text_width + padding * 2
                keyword_height = text_height + padding
                
                # Enhanced keyword box with 3D effect
                actual_x = keyword_pos[0] + shake_offset_x
                actual_y = keyword_pos[1] + shake_offset_y
                
                if keyword_text == correct_answer:
                    # Correct answer with glowing green effect
                    keyword_color = light_green
                    border_color = gold
                    text_color = black
                    
                    # Draw glow effect
                    glow_rect = pygame.Rect(actual_x - 2, actual_y - 2, keyword_width + 4, keyword_height + 4)
                    pygame.draw.rect(game_window, gold, glow_rect)
                else:
                    # Wrong answers with better styling
                    wrong_colors = [red, blue, purple, pygame.Color(139, 69, 19), pygame.Color(128, 0, 0)]
                    color_index = i % len(wrong_colors)
                    keyword_color = wrong_colors[color_index]
                    border_color = white
                    text_color = white
                
                # Draw 3D effect shadow
                shadow_rect = pygame.Rect(actual_x + 3, actual_y + 3, keyword_width, keyword_height)
                pygame.draw.rect(game_window, dark_gray, shadow_rect)
                
                # Draw main keyword box
                main_rect = pygame.Rect(actual_x, actual_y, keyword_width, keyword_height)
                pygame.draw.rect(game_window, keyword_color, main_rect)
                pygame.draw.rect(game_window, border_color, main_rect, 3)
                
                # Draw inner highlight for 3D effect
                highlight_rect = pygame.Rect(actual_x + 2, actual_y + 2, keyword_width - 4, keyword_height - 4)
                pygame.draw.rect(game_window, light_gray, highlight_rect, 1)
                
                # Draw keyword text with shadow
                # Text shadow
                shadow_surface = keyword_font.render(keyword_text, True, black)
                shadow_rect = shadow_surface.get_rect()
                shadow_rect.center = (actual_x + keyword_width//2 + 1, actual_y + keyword_height//2 + 1)
                game_window.blit(shadow_surface, shadow_rect)
                
                # Main text
                keyword_surface = keyword_font.render(keyword_text, True, text_color)
                text_rect = keyword_surface.get_rect()
                text_rect.center = (actual_x + keyword_width//2, actual_y + keyword_height//2)
                game_window.blit(keyword_surface, text_rect)

    # Game Over conditions - more lenient boundaries
    if snake_position[0] < 0 or snake_position[0] > window_x-10:
        game_over()
    if snake_position[1] < 60 or snake_position[1] > window_y-10:  # More space for question area
        game_over()

    # Touching the snake body
    for block in snake_body[1:]:
        if snake_position[0] == block[0] and snake_position[1] == block[1]:
            game_over()

    # Display question and score
    show_question()
    show_score(1, white, 'times new roman', 20)
    
    # Update and draw particles
    for particle in particles[:]:  # Create a copy to iterate safely
        particle.update()
        if particle.life <= 0:
            particles.remove(particle)
        else:
            particle.draw(game_window)
    
    # Show enhanced feedback message if active
    if feedback_timer > 0:
        feedback_font = pygame.font.SysFont('times new roman', 28, bold=True)
        
        # Create feedback panel
        panel_width = 300
        panel_height = 50
        panel_x = (window_x - panel_width) // 2
        panel_y = window_y - 100
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(game_window, dark_gray, panel_rect)
        
        if "Correct" in feedback_message:
            pygame.draw.rect(game_window, gold, panel_rect, 4)
            feedback_surface = feedback_font.render(feedback_message, True, gold)
        else:
            pygame.draw.rect(game_window, red, panel_rect, 4)
            feedback_surface = feedback_font.render(feedback_message, True, red)
        
        feedback_rect = feedback_surface.get_rect()
        feedback_rect.center = panel_rect.center
        game_window.blit(feedback_surface, feedback_rect)
        feedback_timer -= 1

    # Refresh game screen
    pygame.display.update()

    # Frame Per Second /Refresh Rate
    fps.tick(snake_speed)