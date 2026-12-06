import pygame
import os, random, math
from os import listdir
from os.path import isfile, join
import time

BG_COLOR = (255, 255, 255)
WIDTH, HEIGHT = 1000, 800
FPS = 60
 
player_vel = 5
player_jump =  1

pygame.init()
pygame.display.set_caption("Potionbound")
window = pygame.display.set_mode((WIDTH, HEIGHT))

def get_bg(color):
    image = pygame.image.load(join("assets", "Background", color))
    x, y, width, height = image.get_rect()
    tiles = []
    for i in range(WIDTH // width + 1):
        for j in range(HEIGHT//height + 1):
            pos = [i*width, j*height]
            tiles.append(pos)
    
    return tiles, image

def flip(sprites):
    return [pygame.transform.flip(sprite, True, False) for sprite in sprites]

def load_sprites(dir1, dir2, w, h, d=False):
    path = join("assets", dir1, dir2)
    images = [f for f in listdir(path) if isfile(join(path,f))]
    # print(images)
    all_sprites = {}
    for img in images:
        spritesheet = pygame.image.load(join(path, img)).convert_alpha()
        sprites = []
        for i in range(spritesheet.get_width()//w):
            surface = pygame.Surface((w, h), pygame.SRCALPHA, 32)
            rect = pygame.Rect(i * w, 0,w, h)
            surface.blit(spritesheet, (0,0), rect)
            sprites.append(pygame.transform.scale2x(surface))
        if d:
            all_sprites[img.replace(".png", "") + "_right"] = sprites
            all_sprites[img.replace(".png", "") + "_left"] = flip(sprites)
        else:
            all_sprites[img.replace(".png", "")] = sprites
    return all_sprites

load_sprites('MainCharacters', 'MaskDude', 10, 10)

class Hearts(pygame.sprite.Sprite):
    SPRITES = load_sprites("Heart", "", 81, 81)
    ANIMATION_DELAY = 5

    def __init__(self, x, y, width, height, player):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.player = player
        self.sprite = self.SPRITES["heart"][0]
        self.sprite = pygame.transform.scale(self.sprite, (30, 30))


    def draw(self, window, offset_x, offset_y):
        # print(self.SPRITES)
        for i in range(0, self.player.health):
            window.blit(self.sprite, (30 + i*32,64))

class Player(pygame.sprite.Sprite):
    COLOR = (255, 0, 0)
    GRAVITY = 1
    SPRITES = load_sprites("MainCharacters", "NinjaFrog", 32, 32, True)
    ANIMATION_DELAY = 1

    def __init__(self, x, y, width, height):
        super().__init__() 
        self.rect = pygame.Rect(x, y, width, height)
        self.x_vel = 0
        self.y_vel = 0
        self.x_acc = 1
        self.mask = None
        self.direction = "left"
        self.animation_count = 0
        self.fall_count = 0
        self.jump_count = 0
        self.jump_intensity = 10
        self.hit = False 
        self.hit_count = 0
        self.speed_potion = 0
        self.y_addon = 1
        self.health = 10
        self.cooldown = 5
        
    def is_hit(self):
        self.hit = True
        self.hit_count = 0

    def jump(self):
        self.y_vel = -self.GRAVITY * self.jump_intensity * self.y_addon
        self.animation_count = 0
        self.jump_count += 1
        if self.jump_count == 1:
            self.fall_count = 0

    def move(self, dx, dy):
        self.rect.x += dx
        self.rect.y += dy

    def move_left(self, vel):
        self.x_vel = -vel * self.x_acc
        if self.direction != "left":
            self.direction = "left"
            self.animation_count = 0

    def move_right(self, vel):
        self.x_vel = vel * self.x_acc
        if self.direction != "right":
            self.direction = "right"
            self.animation_count = 0

    def loop(self, fps):
        # if self.rect.y > 700:
        #     self.y_vel = 0
        # else:
        #     self.y_vel += min(1, (self.fall_count/fps)*self.GRAVITY)
        self.y_vel += min(1, (self.fall_count/fps)*self.GRAVITY)
        self.move(self.x_vel, self.y_vel)
        if self.hit:
            self.hit_count += 1
        if self.hit_count > fps * 2:
            self.hit =  False
            self.hit = 0
        self.fall_count += 1
        self.animate()

    def update(self):
        self.rect = self.sprite.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.sprite)
    
    def draw(self, window, offset_x, offset_y):
        # print(self.SPRITES)
        # self.sprite = self.SPRITES["idle_" + self.direction][0]
        window.blit(self.sprite, (self.rect.x - offset_x, self.rect.y - offset_y))

    def landed(self):
        self.fall_count = 0
        self.y_vel = 0
        self.jump_count = 0
    
    def hit_head(self):
        self.count = 0
        self.y_vel *= -1

    def animate(self):
        spritesheet = "idle"
        if self.hit:
            spritesheet = "hit"
        if self.y_vel < 0:
            if self.jump_count == 1:
                spritesheet = "jump"
            elif self.jump_count == 2:
                spritesheet = "double_jump"
        elif self.y_vel > self.GRAVITY * 2:
            spritesheet = "fall"
        elif self.x_vel != 0:
            spritesheet = "run"
        name = spritesheet + "_" + self.direction
        sprites = self.SPRITES[name]
        sprite_index = (self.animation_count // self.ANIMATION_DELAY) % len(sprites)
        self.sprite = sprites[sprite_index]
        self.animation_count += 1
        self.update()


class Object(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, name=None):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.width = width
        self.height = height
        self.name = name

    def draw(self, window, offset_x, offset_y):
        window.blit(self.image, (self.rect.x - offset_x, self.rect.y - offset_y))

def get_block(size):
    path = join("assets", "Terrain", "Green Terrain.png")
    image = pygame.image.load(path).convert_alpha()
    surface = pygame.Surface((size, size), pygame.SRCALPHA, 32)
    rect = pygame.Rect(272, 64, size, size)
    surface.blit(image, (0,0), rect)
    return pygame.transform.scale2x(surface)

def get_finish():
    h = 1000
    w = 800
    path = join("assets", "Items", "Checkpoints","End","End.png")
    image = pygame.image.load(path).convert_alpha()
    surface = pygame.Surface((64, 64), pygame.SRCALPHA, 32)
    rect = pygame.Rect(0, 0, 64, 64)
    surface.blit(image, (0,0), rect)
    return pygame.transform.scale_by(surface, 1.5)
    # return surface

class Block(Object):
    def __init__(self, x, y, size):
        super().__init__(x, y, size, size, "block")
        self.x = x
        self.y = y
        block = get_block(size)
        self.image.blit(block, (0,0))
        self.mask = pygame.mask.from_surface(self.image)

class Finish(Object):
    def __init__(self, x, y, size):
        super().__init__(x, y, size, size, "finish")
        self.x = x
        self.y = y
        block = get_finish()
        self.image.blit(block, (0,0))
        self.mask = pygame.mask.from_surface(self.image)

# print(load_sprites("Green Traps", "Fire", 64, 32))
class Saw(Object):
    ANIMATION_DELAY = 1
    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height, "saw")
        self.x = x
        self.y = y
        self.saw = load_sprites("Traps", "Saw", width, height)
        self.animation_count = 0
        self.animation_name = "on"
        self.sprites = self.saw[self.animation_name]
        self.image = self.saw["on"][self.animation_count]

    
    def loop(self):
        sprites = self.saw[self.animation_name]
        sprite_index = (self.animation_count // self.ANIMATION_DELAY) % len(sprites)
        self.image = sprites[sprite_index]
        self.animation_count += 1
        if self.animation_count // self.ANIMATION_DELAY > len(sprites):
            self.animation_count = 0
        
class SpeedPotion(Object):
    ANIMATION_DELAY = 1
    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height, "speed_potion")
        self.x = x
        self.y = y
        self.show = True
        self.speed_potion = load_sprites("Potions", "", width, height)
        self.animation_count = 0
        self.animation_name = "green_hexagon"
        self.addon = 0.1
        self.sprites = self.speed_potion[self.animation_name]
        self.image = self.speed_potion[self.animation_name][self.animation_count]
    
    def loop(self):
        sprites = self.speed_potion[self.animation_name]
        sprite_index = (self.animation_count // self.ANIMATION_DELAY) % len(sprites)
        self.image = sprites[sprite_index]
        self.animation_count += 1
        if self.animation_count // self.ANIMATION_DELAY > len(sprites):
            self.animation_count = 0


class JumpPotion(Object):
    ANIMATION_DELAY = 1
    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height, "jump_potion")
        self.x = x
        self.y = y
        self.show = True
        self.jump_potion = load_sprites("Potions", "", width, height)
        self.animation_count = 0
        self.animation_name = "red_hexagon"
        self.addon = 0.1
        self.sprites = self.jump_potion[self.animation_name]
        self.image = self.jump_potion[self.animation_name][self.animation_count]
    
    def loop(self):
        sprites = self.jump_potion[self.animation_name]
        sprite_index = (self.animation_count // self.ANIMATION_DELAY) % len(sprites)
        self.image = sprites[sprite_index]
        self.animation_count += 1
        if self.animation_count // self.ANIMATION_DELAY > len(sprites):
            self.animation_count = 0

class Platform(Object):
    ANIMATION_DELAY = 3
    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height, "platform")
        self.x = x
        self.y = y
        self.platform = load_sprites("Traps", "Platforms", width, height)
        self.image = self.platform["Brown Off"][0]
        self.animation_count = 0
        self.animation_name = "off"

def draw(window, bg_list, img, player, hearts,objects, offset_x, offset_y):
    for tile in bg_list:
        window.blit(img, tuple(tile))
    for obj in objects:
        obj.draw(window, offset_x, offset_y)
    player.draw(window, offset_x, offset_y)
    hearts.draw(window, offset_x, offset_y)
    pygame.display.update()


def collision_vertical(player, objects, dy):
    collided = []
    for obj in objects:
        if pygame.sprite.collide_mask(player, obj):
            if dy > 0:
                player.rect.bottom = obj.rect.top
                player.landed()
            elif dy < 0:
                player.rect.top = obj.rect.bottom
                player.hit_head()
            collided.append(obj)
    return collided

def check_collision(player, objects, dx):
    player.move(dx, 0)
    player.update()
    collided = None
    for obj in objects:
        if pygame.sprite.collide_mask(player, obj):
            collided = obj
            break
    player.move(-dx, 0)
    player.update()
    return collided

def movement(player, objects, fps):
    key = pygame.key.get_pressed()
    player.x_vel = 0
    collide_left = check_collision(player, objects, -player_vel )
    collide_right = check_collision(player, objects, player_vel)
    if key[pygame.K_LEFT] and not collide_left:
        player.move_left(player_vel)
    if key[pygame.K_RIGHT] and not collide_right:
        player.move_right(player_vel)
    collide_vertical = collision_vertical(player, objects, player.y_vel)
    to_check = [collide_left, collide_right, *collide_vertical]
    count = 0
    clock = pygame.time.Clock()
    for obj in to_check:
        # clock.tick(fps)
        if obj and obj.name == "saw":
            if player.cooldown == 5:
                player.x_vel -= 5
                player.jump_intensity = 10
                player.x_acc = 1
                player.y_addon = 1
                player.health -= 1
                player.is_hit()
                player.cooldown = 0
                # print("reset")
            else:
                clock.tick(60)
                player.cooldown += 0.5
            print(player.cooldown)
        if obj and obj.name == "platform":
            if player.y_vel == 0:
                player.jump_intensity = 13
                player.jump()
            elif player.y_vel > 5:
                player.jump_intensity = -10
                player.jump()
        if obj and obj.name == "speed_potion":
            player.x_acc += obj.addon 
            obj.addon = 0 
        if obj and obj.name == "jump_potion":
            player.y_addon += obj.addon
            obj.addon = 0
        if obj and obj.name == "block":
            player.jump_intensity = 10
        if obj and obj.name == "finish":
            print("finish line reached")
        count += 1

def generate_map(floor, block_size, game_size):
    floor_dimension = HEIGHT + 30
    # [*floor, Block(0, floor_dimension - block_size*2, block_size), Block(block_size*3, floor_dimension - block_size*4, block_size), Block(block_size*3, floor_dimension - block_size*5, block_size), Block(block_size*2, floor_dimension - block_size*7, block_size), fire, finish_line]
    
    x = -block_size + 100
    addition = 100
    potion = 0
    x_variation = x+block_size*4
    y = floor_dimension - block_size*2
    map = [*floor, Block(x, y, block_size)]
    half_block = block_size / 2
    for i in range(0, game_size):
        last_x = x
        x = random.randrange(x-block_size*4, x+block_size*4, block_size)
        if random.randint(0, 3) % 2 == 0:
            next_block = Block(x-block_size*2, y, block_size)
            x -= 3*block_size
            map.append(next_block)
        if random.randint(0, 15) % 3 == 0:
            x -= 5*block_size
            next_block = Block(x-block_size*3, y, block_size)
            map.append(next_block)
        if abs(last_x - x) > block_size*2:
            x = last_x + block_size*3
            if random.randint(0,2) % 2 == 0:
                platform = Platform(x-block_size*3, y-half_block*3, 32, 8)
                map.append(platform)
                other = Block(x+block_size, y, block_size)
                last_x -= block_size
                map.append(other)
        if last_x == x:
            x += block_size
            if random.randint(0,2) % 2 == 0:
                platform = Platform(x-block_size*3, y-half_block*3, 32, 8)
                map.append(platform)
                other = Block(x+block_size, y, block_size)
                last_x -= block_size
                map.append(other)
        # y = random.randrange(y-block_size*3, y+block_size*3, block_size)
        y -= block_size*2
        # x *= -1
        if i > 20:
            addition += 20
        map.append(Block(x,y, block_size))
        # if potion == 1:
        #     potion = 0
        #     fire = Fire(x, y, 16, 32)
        #     map.append(fire)
        #     fire.on()
        potion+=0.1

    finish_line = Finish(x-block_size, y-50, block_size)
    map.append(finish_line)
    # fire.loop()
    return map

def gameover(window):
    print("gameover")
    main(window)

def main(window):
    clock = pygame.time.Clock()
    bg, bg_img = get_bg("Brown.png")
    floor_dimension = HEIGHT + 30

    run = True
    offset_x = -150
    offset_y = -80
    block_size = 96

    player = Player(100, floor_dimension - block_size*5, 50, 50)
    hearts = Hearts(100, 100, 81, 81, player)
    # floor_layer2 = [Block(i*block_size, floor_dimension - block_size*2, block_size) for i in range(-WIDTH//block_size, (WIDTH*2)//block_size)]
    # blocks = [Block(0,HEIGHT - block_size, block_size)]
    
    # fire = Fire(500, floor_dimension - block_size - 64, 16, 32)
    # fire.on()
    # finish_line = Finish(400, 300, block_size)
    floor = [Block(i*block_size, floor_dimension - block_size, block_size) for i in range(-WIDTH//block_size*30, (WIDTH*2)//block_size*30)]
    objects = generate_map(floor=floor, block_size=block_size, game_size=32)
    block = 0
    platform = 0
    other = 0
    for i in objects:
        if type(i) == type(Block(block_size, floor_dimension - block_size, block_size)):
            usable_x = objects[objects.index(i) - 1].x
            usable_y = objects[objects.index(i) - 1].y
            # print(i)
            if usable_y < 200:
                if random.randint(0, 9) % 5 == 0:
                    saw = Saw(usable_x - 50, usable_y - 64, 38, 38)
                    saw.loop()
                    objects.append(saw)
                elif random.randint(0, 5) % 2 == 0:
                    speed = SpeedPotion(usable_x + 35, usable_y - 64 + 16, 16, 16)
                    speed.loop()
                    objects.append(speed)
                elif random.randint(0, 7) % 4 == 0:
                    speed = JumpPotion(usable_x + 35, usable_y - 64 + 16, 16, 16)
                    speed.loop()
                    objects.append(speed)
            block += 1
        elif type(i) == type(Platform(block_size, floor_dimension - block_size, 32, 8)):
            platform += 1
        else:
            other += 1
    # print(block, platform, other)
    # objects = [*floor, Block(0, floor_dimension - block_size*2, block_size), Block(block_size*3, floor_dimension - block_size*4, block_size), Block(block_size*3, floor_dimension - block_size*5, block_size), Block(block_size*2, floor_dimension - block_size*7, block_size), fire, finish_line]
    scroll_area_w = 200
    scroll_area_h = 120
    # l = 0
    while run:
        if player.health <= 0:
            run = False
            gameover(window)
        # clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and player.jump_count < 2:
                    player.jump()
        player.loop(FPS)
        # for i in objects:
        #     if type(i) == type(Block(block_size, floor_dimension - block_size, block_size)):
        #         usable_x = objects[objects.index(i) - 1].x
        #         usable_y = objects[objects.index(i) - 1].y
        #         # print(i)
        #         if usable_y < 200:
        #             if random.randint(0, 2) % 2 == 0:
        #                 saw = Saw(usable_x - 50, usable_y - 64, 38, 38)
        #                 objects.append(saw)
        #                 saw.loop()
        #     elif type(i) == type(Platform(block_size, floor_dimension - block_size, 32, 8)):
        #         pass
        #     else:
        #         pass
        saw.loop()
        speed.loop()
        for i in objects:
            if isinstance(i, Saw) or isinstance(i, SpeedPotion) or isinstance(i, JumpPotion):
                i.loop()
            if isinstance(i, SpeedPotion) or isinstance(i, JumpPotion):
                if i.addon == 0:
                    objects.pop(objects.index(i))
                
                # if i.animation_count < len(i.sprites) - 1:
                #     i.animation_count += 1
                #     i.image = i.animation_count
                #     i.image = i.saw["on"][i.animation_count]
                #     # print(i.image)
                # else:
                #     i.animation_count = 0
                #     i.image = i.saw["on"][i.animation_count]
                #     # print("set 0")
        # for i in range(0, player.health):
        #     objects.append(SpeedPotion(-100 - i*20, -100, 16, 16))
        movement(player, objects, FPS)
        # collision_vertical(player, floor, 1)
        draw(window, bg, bg_img, player, hearts, objects, offset_x, offset_y)
        if (player.rect.right - offset_x >= WIDTH - scroll_area_w and player.x_vel > 0) or (player.rect.left - offset_x <= scroll_area_w and player.x_vel < 0):
            offset_x += player.x_vel
        if (player.rect.top - offset_y >= HEIGHT - scroll_area_h and player.y_vel > 0) or (player.rect.bottom - offset_y <= scroll_area_h and player.y_vel < 0):
            offset_y += player.y_vel
    pygame.quit()
    quit()

if __name__ == "__main__":
    main(window)