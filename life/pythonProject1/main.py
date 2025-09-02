"main.py"

import pygame
from food import Bush
from arvoonian import Arvoonian
from food import Fruit
import random
from water import Water
import math
# Pygame setup
pygame.init()
# laptop
# WIDTH, HEIGHT = 1275, 700
# monitor
WIDTH, HEIGHT = 2560, 1300
POPULATION_FONT = pygame.font.SysFont('comic sans', 40)
# TV
# WIDTH, HEIGHT = 1920, 1030
# SMALL SQUARE TEST
# WIDTH, HEIGHT = 900, 450
screen = pygame.display.set_mode((WIDTH, HEIGHT))
Arvoonian.load_species_images()
clock = pygame.time.Clock()
pygame.display.set_caption("Arvoonia")
time = 0
not_dead = None

def check_all(arvoonians):
    global not_dead
    for x in arvoonians:
        if x.alive:
            not_dead = True
            break
        else:
            not_dead = False
    if not_dead:
        return True
    else:
        return False



starter_species_id = Arvoonian.next_species_id()
arvoonians = [Arvoonian(WIDTH, HEIGHT, species_id=starter_species_id) for _ in range(10)]

bushes = []
water = [Water(WIDTH, HEIGHT, "water.png") for x in range(3)]
for _ in range(3):
    bush = Bush(WIDTH, HEIGHT, "bush.png")

    # Choose 1–3 random fruit spots from the bush's preset list
    fruit_spots = random.sample(bush.fruit_spots, random.randint(1, 3))
    fruits = [Fruit("fruit.png", bush, spot) for spot in fruit_spots]

    bushes.append((bush, fruits))

mutated_guys = 0
num = 1/60
# Main loop
running = True

while running:
    dt = clock.tick(60) / 1000
    dt = min(dt, 1 / 30)  # Clamp to avoid lag spikes breaking timers
    screen.fill((0, 0, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    for w in water:
        w.draw(screen)
    for b, f in bushes:
        b.draw(screen)

    fruits = []
    for x, a in bushes:
        for _ in a:
            fruits.append(_)


    processed = set()
    if check_all(arvoonians=arvoonians):
        time += 1
    else:
        print(time / 60)
        break
    if check_all(arvoonians):
        time += 1
    elif not check_all(arvoonians):
        print(time/60)
        break
    for a in arvoonians:

        a.update(WIDTH, HEIGHT, fruits, water, dt, arvoonians)


        if a.age >= 40:
            a.alive = False
            print("dead from age")
        a.speed = a.speed - 0.001
        a.mating_state(arvoonians)



        for bush, fruit_list in bushes:
            for fruit in fruit_list:
                fruit.update(dt)

                if not fruit.eaten:
                    fruit.draw(screen)

                # Collision logic\
                if a.diet == "herbivore":
                    offset = (int(fruit.rect.x - a.rect.x), int(fruit.rect.y - a.rect.y))
                    if a.alive and not fruit.eaten and not a.eating:
                        if a.mask.overlap(fruit.mask, offset):
                            fruit.get_eaten()
                            a.eat()
                            a.eating_timer = 30
                            a.eating = True

        # give hunger back

        for w in water:
            if a.water <= 300:
                offset = (int(w.rect.x - a.rect.x), int(w.rect.y - a.rect.y))
                if a.alive:
                    if a.mask.overlap(w.mask, offset):
                        a.water += 120

        if a.hunger <= 0:
            a.alive = False

        if a.alive:
            if a.diet == "herbivore":
                a.hunger -= 0.4
                a.water -= 0.4
            elif a.diet == "carnivore":
                a.water -= 0.8
                a.hunger -= 0.8

            if a.state == "mate" and a.partner:
                partner = a.partner
                if not partner.alive:
                    a.partner = None
                    continue

                # Move towards each other
                midpoint_x = (a.x + partner.x) / 2
                midpoint_y = (a.y + partner.y) / 2
                a.move_toward_point(midpoint_x, midpoint_y)
                partner.move_toward_point(midpoint_x, midpoint_y)

                if a.rect.colliderect(partner.rect):
                    a.create_offspring(partner, arvoonians, WIDTH, HEIGHT)
                    # Reset mating states & cooldowns
                    for parent in [a, partner]:
                        parent.mate = False
                        parent.partner = None
                        parent.mating_cooldown = 5







            else:
                pass

            a.draw(screen)

        else:
            a.draw(screen)

    # ... right before pygame.display.flip()

    alive_count = sum(1 for x in arvoonians if x.alive)
    dead_count = sum(1 for x in arvoonians if not x.alive)
    alive_text = POPULATION_FONT.render(f"Alive: {alive_count}", True, (255, 255, 255))
    dead_text = POPULATION_FONT.render(f"Dead: {dead_count}", True, (255, 255, 255))
    mutated_guys_text = POPULATION_FONT.render(f"All the species: {Arvoonian.species_counter}", True, (255, 255, 255))
    screen.blit(alive_text, (20, 20))
    screen.blit(dead_text, (200, 20))
    screen.blit(mutated_guys_text, (400, 20))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
