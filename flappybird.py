import pygame
import random
from sys import exit

#Initialize Variables
GAME_WIDTH= 360
GAME_HEIGHT= 640
FPS= 60

#Initialize Pygame
pygame.init()
pygame.mixer.init()
pygame.mixer.music.load("assets/backgroundmusic.mp3")
pygame.mixer.music.play(-1)  # Play background music in a loop once the game starts
pygame.mixer.music.set_volume(0.4)  # Set volume to 40% 
#Loading sound effects
jump_sound = pygame.mixer.Sound("assets/jump.wav")
jump_sound.set_volume(0.5)  # Set jump sound volume to 50%
point_sound = pygame.mixer.Sound("assets/point.wav")
point_sound.set_volume(0.5)  # Set point sound volume to 50%
die_sound = pygame.mixer.Sound("assets/die.wav")
die_sound.set_volume(0.5)  # Set die sound volume to 50%
window = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()
sprite_sheet = pygame.image.load("assets/flyingbird.png").convert_alpha()

#bird properties
bird_x=GAME_WIDTH/8
bird_y=GAME_HEIGHT/2
bird_width=34
bird_height=24

# Load bird frames from sprite sheet
sheet_width = sprite_sheet.get_width()   # 224
sheet_height = sprite_sheet.get_height() # 32
frame_width = sheet_width // 7           # 32 frames wide each
# Create a list to hold the bird frames
bird_frames = []
for i in range(7):
    frame_rect = pygame.Rect(i * frame_width, 0, frame_width, sheet_height)
    frame_image = sprite_sheet.subsurface(frame_rect)
    frame_image = pygame.transform.scale(frame_image, (bird_width, bird_height))
    bird_frames.append(frame_image)

#Class for Bird
class Bird(pygame.Rect):
    def __init__(self, frames, x, y, width, height):
        pygame.Rect.__init__(self, x, y, width, height)
        self.frames = frames
        self.frame_index = 0
        self.image = self.frames[self.frame_index]
        self.base_animation_speed = 0.15  # Base flap speed
        self.frame_counter = 0

    def update_animation(self, velocity_y):
        # Calculate animation speed modifier based on vertical velocity
        speed_multiplier = max(0.05, 1 - (velocity_y / 10))
        animation_speed = self.base_animation_speed * speed_multiplier

        self.frame_counter += animation_speed
        if self.frame_counter >= len(self.frames):
            self.frame_counter = 0
        self.frame_index = int(self.frame_counter)
        self.image = self.frames[self.frame_index]

#Pipe properties
pipe_x= GAME_WIDTH
pipe_y= 0
pipe_width=64
pipe_height= 512

#Class for Pipe
class Pipe(pygame.Rect):
    def __init__(self, img):
        pygame.Rect.__init__(self, pipe_x, pipe_y, pipe_width, pipe_height)
        self.image = img
        self.passed= False  # Flag to check if the pipe has been passed

#Game Images
background_image = pygame.image.load("assets/flappybirdbg.png")
bird_image = pygame.image.load("assets/flappybird.png")
# Resize bird image
bird_image = pygame.transform.scale(bird_image, (bird_width, bird_height))  
top_pipe_image = pygame.image.load("assets/toppipe.png")
# Resize top pipe image
top_pipe_image = pygame.transform.scale(top_pipe_image, (pipe_width, pipe_height))
bottom_pipe_image = pygame.image.load("assets/bottompipe.png")
# Resize bottom pipe image
bottom_pipe_image = pygame.transform.scale(bottom_pipe_image, (pipe_width, pipe_height))  

#game logic
bird = Bird(bird_frames, bird_x, bird_y, bird_width, bird_height)
pipes= []
velocity_x= -2 # Pipe movement speed to the left
velocity_y= 0 # Bird's vertical velocity
gravity= 0.4 # Gravity affecting the bird
last_speedup_score = 0  # Last score at which speed was increased
score= 0
pipe_spawn_interval = 1500  # Time interval for pipe creation in milliseconds
target_pipe_gap = 180  # pixels between pipes
game_over= False

#Function to draw game elements
def draw():
    window.blit(background_image, (0, 0))
    window.blit(bird.image, bird)
    for pipe in pipes:
        window.blit(pipe.image, pipe)
    #Setting up the score display    
    text_str= str(int(score))
    if game_over:
        text_str= "Game Over: "+text_str  
        
    text_font= pygame.font.SysFont("Arial", 40)
    text_render= text_font.render(text_str, True, "white") 
    window.blit(text_render, (5,0))
     

#Function to create pipes
def create_pipe():
    random_pipe_y= pipe_y - pipe_height/4 - random.random() * (pipe_height/2)
    opening_space= GAME_HEIGHT/4

    top_pipe= Pipe(top_pipe_image)
    top_pipe.y = random_pipe_y
    pipes.append(top_pipe)

    bottom_pipe= Pipe(bottom_pipe_image)
    bottom_pipe.y = top_pipe.height + top_pipe.y + opening_space
    pipes.append(bottom_pipe)

def move():
    global velocity_x, velocity_y, score, game_over, last_speedup_score, pipe_spawn_interval
    velocity_y += gravity
    bird.y += velocity_y
    bird.y= max(bird.y, 0)  # Prevent bird from going above the screen
    
    if bird.y >= GAME_HEIGHT :
        die_sound.play()
        game_over = True

    for pipe in pipes:
        pipe.x += velocity_x  # Move the pipe left

        if not pipe.passed and bird.x > pipe.x + pipe.width:
            score += 0.5  # Increment score when bird passes a pair of pipes
            point_sound.play()
            pipe.passed = True  # Mark this pipe as passed

            if score % 15 == 0 and score != last_speedup_score and score < 150: 
                velocity_x -= 1  # Increase difficulty by speeding up pipes every 15 points until score reaches 150
                last_speedup_score = score
                #Increase pipe spawn speed every 15 points and keeping the gap between pipes constant
                pipe_spawn_interval = int((target_pipe_gap / abs(velocity_x)) * (1000 / FPS))
                pygame.time.set_timer(create_pipes_timer, pipe_spawn_interval)
        #Game Over condition
        if bird.colliderect(pipe):
            die_sound.play()
            game_over = True
            pygame.mixer.music.stop()
            return
            
    while len(pipes) > 0 and pipes[0].x < -pipe_width:
        pipes.pop(0) #Remove off-screen pipes

create_pipes_timer= pygame.USEREVENT + 0
# Create pipes every 1.5 seconds
pygame.time.set_timer(create_pipes_timer, pipe_spawn_interval) 

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        if event.type == create_pipes_timer and not game_over:
            create_pipe()

        if event.type == pygame.KEYDOWN:
            if event.key in {pygame.K_SPACE, pygame.K_UP, pygame.K_w}:
                velocity_y = -6  # Move bird up on space key, up arrow or w key press
                jump_sound.play()

                #reset game if over
                if game_over:
                    bird.x = bird_x
                    bird.y = bird_y
                    velocity_x=-2
                    pipes.clear()
                    #Reset score and speed
                    score = 0
                    last_speedup_score = 0
                    #Reset pipe spawn interval
                    pipe_spawn_interval= 1500
                    pygame.time.set_timer(create_pipes_timer, pipe_spawn_interval)
                    pygame.mixer.music.play(-1) # Restart background music
                    pygame.mixer.music.set_volume(0.4)  
                    game_over = False
                    
   
    if not game_over:
        # Update bird animation based on vertical velocity
        bird.update_animation(velocity_y)
        move()  # Move the game elements
        draw()  # Draw the game elements
        pygame.display.update()  # Update the display
        clock.tick(FPS) # Limit the frame rate to FPS
    