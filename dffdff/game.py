import time 
import random
import pygame

# === Инициализация pygame для звуков ===
pygame.init()
pygame.mixer.init()

# === Звуки ===
text_sound = pygame.mixer.Sound("just-sans-talking.mp3")
death_sound = pygame.mixer.Sound("mus_gameover.mp3")
ambient_music = pygame.mixer.Sound("undertale_031_Waterfall.mp3")
censor_sound = pygame.mixer.Sound("censor_warning.mp3")

ambient_music.set_volume(0.2)
text_sound.set_volume(0.15)
death_sound.set_volume(0.7)
censor_sound.set_volume(0.7)

ambient_music.play(loops=-1)

profanity_list = ["блять", "пиздец", "погане слово"]

def check_profanity(text):
    lower_text = text.lower()
    for bad_word in profanity_list:
        if bad_word in lower_text:
            if not censor_sound.get_num_channels():
                censor_sound.play()
            print("\nОбережно! Використання нецензурної лексики заборонене!")
            return True
    return False

def input_with_censorship(prompt):
    while True:
        user_input = input(prompt)
        if check_profanity(user_input):
            continue
        else:
            return user_input

def slow_print(text, delay=0.03, sound_interval=3):
    count = 0
    for char in text:
        print(char, end='', flush=True)
        count += 1
        if count % sound_interval == 0:
            if not text_sound.get_num_channels():
                text_sound.play()
        time.sleep(delay)
    print()

def fast_print(text):
    print(text)

player_hp = 10
player_max_hp = 10
mercy_counter = 0
total_monsters = 6

# === Конфигурация мини-боя ===
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 600

class UT_Player:
    def __init__(self):
        self.rect = pygame.Rect(275, 500, 50, 50)
        self.speed = 5

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.rect.left > 0: self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH: self.rect.x += self.speed
        if keys[pygame.K_UP] and self.rect.top > 0: self.rect.y -= self.speed
        if keys[pygame.K_DOWN] and self.rect.bottom < SCREEN_HEIGHT: self.rect.y += self.speed

class UT_Bullet:
    def __init__(self, x, y, w, h, speed):
        self.rect = pygame.Rect(x, y, w, h)
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.rect.y = random.randint(-300,0)
            self.rect.x = random.randint(0, SCREEN_WIDTH-30)

def undertale_mini_battle():
    """Мини-игра: игрок уворачивается от кубиков, возвращает кол-во попаданий"""
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Undertale Mini-Battle")
    clock = pygame.time.Clock()

    player = UT_Player()
    bullets = [UT_Bullet(random.randint(0,SCREEN_WIDTH-30), random.randint(-300,0), 30,30, random.randint(3,6)) for _ in range(8)]
    
    hits_taken = 0
    start_time = time.time()
    running = True

    while running:
        screen.fill((0,0,0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        keys = pygame.key.get_pressed()
        player.move(keys)
        pygame.draw.rect(screen, (0,255,0), player.rect)

        for b in bullets:
            b.update()
            pygame.draw.rect(screen, (255,0,0), b.rect)
            if player.rect.colliderect(b.rect):
                hits_taken += 1
                print("ХИТ!!!")
                b.rect.y = random.randint(-300,0)
                b.rect.x = random.randint(0, SCREEN_WIDTH-30)

        pygame.display.flip()
        clock.tick(60)

        if time.time() - start_time >= 10:
            running = False

    pygame.display.quit()
    return hits_taken

# === Исправленная функция боя с мини-игрой ===
def battle(enemy_name, enemy_hp, enemy_type):
    global player_hp, mercy_counter
    slow_print(f"\nТи вступаєш у бій з {enemy_name} ({enemy_hp} HP)", 0.05)
    
    while enemy_hp > 0 and player_hp > 0:
        # === Мини-игра в начале хода ===
        slow_print("Міні-гра почалася! Уворачивайся від атак!", 0.03)
        hits_taken = undertale_mini_battle()
        if hits_taken > 0:
            player_hp -= hits_taken
            fast_print(f"Ти отримав {hits_taken} урону від атак! Твоє HP: {player_hp}")
            if player_hp <= 0:
                slow_print("Ти загинув... Гра закінчена.", 0.05)
                if not death_sound.get_num_channels():
                    death_sound.play()
                time.sleep(3)
                exit()

        # === Выбор действия игрока ===
        slow_print("\nЩо ти хочеш зробити? (1 - Атакувати, 2 - Захист) ", 0.03)
        choice = input_with_censorship(">")
        if choice == "1":
            is_critical = random.random() < 0.25
            damage = 7 if is_critical else 4
            damage = min(damage, enemy_hp)
            enemy_hp -= damage
            fast_print(f"Ти наніс {damage} урону {enemy_name}!")
        elif choice == "2":
            fast_print("Ти став на захист. Наступна міні-гра почнеться...")
        else:
            fast_print("Невірна команда. Наступна міні-гра почнеться...")

        # === Милосердие без повторной мини-игры ===
        if 0 < enemy_hp <= 3:
            slow_print("Монстр ослаблений. Хочеш його помилувати? (1 - Так, 2 - Ні)", 0.03)
            mercy = input_with_censorship("<")
            if mercy == "1":
                mercy_counter += 1
                player_hp = player_max_hp
                fast_print(f"Ти помилував {enemy_name}!")
                return
            else:
                fast_print("Бій продовжується!")

    if player_hp > 0:
        fast_print(f"Ти переміг {enemy_name}!")
        if mercy_counter == 0:
            fast_print("Ти не проявив милосердя.")
        player_hp = player_max_hp

# === Сюжет и остальная игра ===
def intro():
    slow_print("10 років тому почалася ядерна війна. Ти — останній, хто вижив (чи ні...). Через радіацію багато тварин мутували у напівлюдей...", 0.06)
    slow_print("Ти з'являєшся у лісі. В тебе лише ніж. Ти оглядаєшся та бачиш щось за деревом. Ти йдеш туди...", 0.05)

def final_decision():
    global mercy_counter
    if mercy_counter == total_monsters:
        slow_print("Після всіх битв ти показав милосердя кожному монстру...", 0.05)
        slow_print("Головний бос дивиться на тебе та бачить в тобі надію.", 0.05)
        slow_print("З'являється ще одна людина, яка веде тебе у підвал, де багато людей.", 0.05)
        slow_print("Між людьми та монстрами настає мир. Гра починається знову...", 0.06)
    else:
        slow_print("Ти вбиваєш головного боса. Другий герой сміється: \"Тепер я заберу цей світ собі!\"", 0.05)
        slow_print("Ти помираєш. Гра закінчена.", 0.05)
        if not death_sound.get_num_channels():
            death_sound.play()
        time.sleep(3)
        exit()

def plot_event(text):
    slow_print("\n" + text, 0.05)
    input("Натисни Enter, щоб продовжити...")

# === Запуск игры ===
intro()
plot_event("Ти йдеш далі вглиб лісу. Повітря стає густішим. Ти чуєш хрускіт гілок позаду себе...")
battle("Мутант з лісу", 10, 1)
plot_event("Ти виходиш на покинуту дорогу. На горизонті бачиш щось, що рухається просто на тебе...")
battle("Монстр на дорозі", 10, 1)
plot_event("Коли ти прийшов додому ти читаєш записку (можливо для тебе) і розумієш що твої батьки загубили тебе і пішли в бункер ти вирушаешь на пошуку бункеру але ззаду виходять 2 монстра")
battle("Двоє монстрів у будинку", 20, 1)
plot_event("В центрі міста ти знаходиш покинутий будинок а там людину вона ще начебто жива і вона каже що ти повинен знищити монстрів і проникнути на військову базу до панелі керування ракет")
battle("Перетворений друг", 15, 2)
plot_event("біля бункера ти бачиш монстра сторожа але він не такйи як інші монстри він схожий... на людину?")
battle("Монстр у бункері", 15, 2)
plot_event("У самому серці бункера ти знаходиш головного монстра. Це не просто ворог... Це той, хто знає, що сталося.")
battle("Головний бос", 20, 3)
final_decision()




