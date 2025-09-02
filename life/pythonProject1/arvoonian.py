import random
import pygame
import math

pygame.display.set_mode((0, 0))

pygame.init()
species_images = {
    # Species 1
    (1, "carnivore"): pygame.image.load("carnivore.png").convert_alpha(),
    (1, "herbivore", "male"): pygame.image.load("OG.png").convert_alpha(),
    (1, "herbivore", "female"): pygame.image.load("girl.png").convert_alpha(),

    # Species 2
    (2, "carnivore"): pygame.image.load("carnivore.png").convert_alpha(),
    (2, "herbivore"): pygame.image.load("red_guy.png").convert_alpha(),

    # Species 3
    (3, "carnivore"): pygame.image.load("carnivore.png").convert_alpha(),
    (3, "herbivore"): pygame.image.load("green_guy.png").convert_alpha()
}

default_carnivore_image = pygame.image.load("carnivore.png").convert_alpha()
default_herbivore_image = pygame.image.load("yellow_guy.png").convert_alpha()


class Arvoonian:
    species_counter = 0
    species_registry = {}
    species_images= {}

    @classmethod
    def load_species_images(cls):
        cls.species_images = {
            1: pygame.image.load("red_guy.png").convert_alpha(),
            2: pygame.image.load("green_guy.png").convert_alpha(),
            3: pygame.image.load("yellow_guy.png").convert_alpha()
        }

    def __init__(self, WIDTH, HEIGHT, sense_radius=500, speed=10, size=32, alive_image=None, diet="herbivore",
                 parent=None, species_id=None):

        # Images
        male = pygame.image.load("OG.png").convert_alpha()
        female = pygame.image.load("girl.png").convert_alpha()
        dead_image = pygame.image.load("dead.png").convert_alpha()
        self.carnivore_image = pygame.image.load("carnivore.png").convert_alpha()

        # Gender
        gender = random.randint(0, 1)
        self.gender = "male" if gender == 0 else "female"
        self.attracted_to = "female" if self.gender == "male" else "male"

        # Traits
        if parent:
            self.genome = parent.genome.copy()
            for trait in self.genome:
                self.genome[trait] = self.mutate_gene(self.genome[trait])
            self.species_id = parent.species_id
        elif species_id is not None:
            self.genome = {
                "speed": speed,
                "size": size,
                "sense_radius": sense_radius,
                "diet": diet
            }
            self.species_id = species_id
            Arvoonian.species_registry.setdefault(self.species_id, []).append(self.genome.copy())
        else:
            # Only create a new species if nothing else provided
            self.genome = {
                "speed": speed,
                "size": size,
                "sense_radius": sense_radius,
                "diet": diet
            }
            self.species_id = Arvoonian.next_species_id()
            Arvoonian.species_registry[self.species_id] = [self.genome.copy()]

        # Appearance
        self.alive_image = alive_image or (male if self.gender == "male" else female)
        self.arvoonian = pygame.transform.scale(self.alive_image, (int(self.genome["size"]), int(self.genome["size"])))
        self.dead_arvoonian = pygame.transform.scale(dead_image, (int(self.genome["size"]), int(self.genome["size"])))

        # Position and movement
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.angle = random.uniform(0, 2 * math.pi)
        self.turn_velocity = 0
        self.speed = self.genome["speed"]
        self.radius = self.genome["sense_radius"] / 10

        # Status
        self.age = 0
        self.hunger = 600
        self.water = 600
        self.mating_cooldown = 0
        self.partner = None
        self.state = "normal"
        self.alive = True
        self.mate = False
        self.diet = self.genome["diet"]
        self.WIDTH = WIDTH
        self.HEIGHT = HEIGHT
        self.alive_image = alive_image or \
                           species_images.get((self.species_id, self.diet)) or \
                           (male if self.gender == "male" else female)
        # Pygame collision
        self.image = pygame.Surface((32, 32), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (255, 255, 255), (16, 16), int(self.radius))
        self.rect = self.image.get_rect(center=(self.x, self.y))
        self.mask = pygame.mask.from_surface(self.image)
        # Eating state
        self.eating = False
        self.eating_timer = 0


    @staticmethod
    def next_species_id():
        Arvoonian.species_counter += 1
        print(Arvoonian.species_counter)
        return Arvoonian.species_counter

    def mating_state(self, arvoonians):
        if self.mating_cooldown <= 0 and self.hunger > 420 and self.water > 420:
            nearest = self.find_nearest_mate(arvoonians)
            if nearest:
                self.mate = True
                self.partner = nearest
                self.state = "mate"
        else:
            self.state = "normal"
            self.mate = False
            self.partner = None

    def mutate_gene(self, value, mutation_rate=0.02, mutation_amount=0.1):
        if random.random() < mutation_rate:
            return value * (1 + random.uniform(-mutation_amount, mutation_amount))
        return value

    def trait_tax(self):
        # Example: bigger size costs more energy, faster speed costs more
        return self.genome["size"] * 0.01 + self.genome["speed"] * 0.02

    def draw(self, screen):
        if not self.alive:
            img = self.dead_arvoonian
        else:
            img = Arvoonian.species_images.get(
                (self.species_id, self.diet),
                self.alive_image if self.alive_image else (
                    default_carnivore_image if self.diet == "carnivore" else default_herbivore_image)
            )
        # scale image to current size
        scaled_img = pygame.transform.scale(img, (int(self.genome["size"]), int(self.genome["size"])))

        # no rotation
        rect = scaled_img.get_rect(center=(self.x, self.y))
        screen.blit(scaled_img, rect.topleft)

    def is_in_sensing_range(self, obj):
        dx = obj.rect.centerx - self.x
        dy = obj.rect.centery - self.y
        dist = math.hypot(dx, dy)
        edge_dist = dist - (self.radius + obj.rect.width / 2)
        return edge_dist <= self.genome["sense_radius"]

    def eat(self):
        self.hunger += 60
        self.eating = True
        self.eating_timer = 30
    def move_toward(self, target, stop_distance=10):
        dx = target.rect.centerx - self.x
        dy = target.rect.centery - self.y
        dist = math.hypot(dx, dy)
        if dist < stop_distance: return
        angle_to_target = math.atan2(dy, dx)
        diff = (angle_to_target - self.angle + math.pi) % (2 * math.pi) - math.pi
        self.angle += diff * 0.2
        speed = self.speed * min(1, dist / 50)
        self.x += math.cos(self.angle) * speed
        self.y += math.sin(self.angle) * speed

    def wander(self):
        self.turn_velocity += random.uniform(-0.00000001, 0.00000001)
        self.turn_velocity *= 0.9
        self.turn_velocity = max(min(self.turn_velocity, 0.00000001), -0.00000001)
        if random.random() < 0.02:
            self.turn_velocity = random.uniform(-0.00000001, 0.00000001)
        self.angle += self.turn_velocity
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed

    def find_nearest_mate(self, arvoonians):
        closest = None
        min_dist = float('inf')
        for other in arvoonians:
            if other is self or not other.alive:
                continue
            if other.gender != self.attracted_to or other.mating_cooldown > 0:
                continue
            dist = math.hypot(self.x - other.x, self.y - other.y)
            if dist < min_dist:
                min_dist = dist
                closest = other
        return closest

    def create_offspring(self, partner, arvoonians, WIDTH, HEIGHT):
        offspring_genome = {}
        for trait in ["speed", "size", "sense_radius"]:
            val = random.choice([self.genome[trait], partner.genome[trait]])
            offspring_genome[trait] = self.mutate_gene(val)

        # Diet inheritance with mutation chance
        if random.random() < 0.02:
            offspring_genome["diet"] = "carnivore" if self.genome["diet"] == "herbivore" else "herbivore"
        else:
            offspring_genome["diet"] = random.choice([self.genome["diet"], partner.genome["diet"]])

        # Macro-evolution check
        species_genomes = Arvoonian.species_registry.get(self.species_id, [self.genome])
        avg_genome = {trait: sum(g[trait] for g in species_genomes) / len(species_genomes) for trait in ["speed", "size", "sense_radius"]}
        deviation = sum(abs(avg_genome[t] - offspring_genome[t]) for t in avg_genome)
        threshold = 5
        if deviation > threshold:
            offspring_species_id = Arvoonian.next_species_id()
        else:
            offspring_species_id = self.species_id
            Arvoonian.species_registry.setdefault(offspring_species_id, []).append(offspring_genome.copy())

        # Pick species image
        species_img = Arvoonian.species_images.get((offspring_species_id, offspring_genome["diet"]))

        # Create offspring with fixed species_id
        child = Arvoonian(
            WIDTH, HEIGHT,
            sense_radius=offspring_genome["sense_radius"],
            speed=offspring_genome["speed"],
            size=offspring_genome["size"],
            diet=offspring_genome["diet"],
            alive_image=species_img,
            parent=None,
            species_id=offspring_species_id  # <-- pass species_id here
        )
        child.x = (self.x + partner.x) / 2 + random.uniform(-10, 10)
        child.y = (self.y + partner.y) / 2 + random.uniform(-10, 10)
        arvoonians.append(child)
    def move_toward_point(self, x, y, stop_distance=5):
        dx = x - self.x
        dy = y - self.y
        dist = math.hypot(dx, dy)
        if dist < stop_distance:
            return
        angle_to_target = math.atan2(dy, dx)
        diff = (angle_to_target - self.angle + math.pi) % (2 * math.pi) - math.pi
        self.angle += diff * 0.2
        speed = self.speed * min(1, dist / 50)
        self.x += math.cos(self.angle) * speed
        self.y += math.sin(self.angle) * speed
        self.rect.center = (self.x, self.y)


    def update(self, WIDTH, HEIGHT, fruits, waters, dt, arvoonians):
        if not self.alive:
            return
        self.age += dt

        # --- Predator avoidance for herbivores ---
        if self.diet != "carnivore" and self.state != "mate":
            nearest_predator = None
            nearest_predator_dist = float('inf')

            for other in arvoonians:
                if other is self or not other.alive:
                    continue
                if other.diet == "carnivore":
                    dist = math.hypot(other.x - self.x, other.y - self.y)
                    if dist < nearest_predator_dist and dist <= self.genome["sense_radius"]:
                        nearest_predator = other
                        nearest_predator_dist = dist

            if nearest_predator:
                # Flee logic
                dx = nearest_predator.x - self.x
                dy = nearest_predator.y - self.y
                flee_angle = (math.atan2(dy, dx) + math.pi) % (2 * math.pi)
                diff = (flee_angle - self.angle + math.pi) % (2 * math.pi) - math.pi
                self.angle += diff * 0.2
                self.x += math.cos(self.angle) * self.speed
                self.y += math.sin(self.angle) * self.speed
                self.x = max(0, min(WIDTH, self.x))
                self.y = max(0, min(HEIGHT, self.y))
                self.rect.center = (self.x, self.y)
                return  # Skip rest of update while fleeing

        # --- Eating timer ---
        if self.eating:
            self.eating_timer -= 1
            if self.eating_timer <= 0:
                self.eating = False
            self.rect.center = (self.x, self.y)
            return

        # --- Herbivore: find nearest fruit ---
        nearest_fruit = None
        if self.diet == "herbivore":
            nearest_fruit_dist = float('inf')
            for fruit in fruits:
                if fruit.eaten:
                    continue
                if self.is_in_sensing_range(fruit):
                    dx = fruit.rect.centerx - self.x
                    dy = fruit.rect.centery - self.y
                    dist = math.hypot(dx, dy)
                    if dist < nearest_fruit_dist:
                        nearest_fruit = fruit
                        nearest_fruit_dist = dist

        # --- Carnivore: find nearest prey ---
        nearest_prey = None
        if self.diet == "carnivore":
            nearest_prey_dist = float('inf')
            for other in arvoonians:
                if other is self or not other.alive:
                    continue
                dx = other.x - self.x
                dy = other.y - self.y
                dist = math.hypot(dx, dy)
                if dist < nearest_prey_dist and dist <= self.genome["sense_radius"]:
                    nearest_prey = other
                    nearest_prey_dist = dist

            if nearest_prey:
                self.move_toward(nearest_prey, stop_distance=10)
                if self.rect.colliderect(nearest_prey.rect):
                    nearest_prey.alive = False
                    nearest_prey.eating = False
                    self.eat()
                    print(
                        f"Carnivore at ({int(self.x)}, {int(self.y)}) ate prey at ({int(nearest_prey.x)}, {int(nearest_prey.y)})")
            else:
                self.wander()

        # --- Water sensing ---
        nearest_water = None
        nearest_water_dist = float('inf')
        for water in waters:
            if self.is_in_sensing_range(water):
                dx = water.rect.centerx - self.x
                dy = water.rect.centery - self.y
                dist = math.hypot(dx, dy)
                if dist < nearest_water_dist:
                    nearest_water = water
                    nearest_water_dist = dist

        # --- Mating logic ---
        self.mating_state(arvoonians)

        # --- Hunger / thirst behavior ---
        if self.hunger < 300 or self.water < 300:
            if self.water < 300:
                if nearest_water:
                    self.move_toward(nearest_water, stop_distance=10)
                else:
                    self.wander()
            elif self.hunger < 300:
                if self.diet == "herbivore" and nearest_fruit:
                    self.move_toward(nearest_fruit, stop_distance=10)
                else:
                    self.wander()
        else:
            self.wander()

        # --- Position wrapping ---
        self.x %= WIDTH
        self.y %= HEIGHT
        self.rect.center = (self.x, self.y)

        # --- Mating cooldown ---
        if self.mating_cooldown > 0:
            self.mating_cooldown -= dt
            if self.mating_cooldown < 0:
                self.mating_cooldown = 0

        # --- Trait cost ---
        cost = self.trait_tax() * dt * 60
        self.hunger -= cost

        if self.mating_cooldown <= 0 and self.age > 5:  # example age threshold
            nearest = self.find_nearest_mate(arvoonians)
            if nearest:
                self.mate = True
                self.partner = nearest
                self.state = "mate"

            if self.state == "mate" and self.partner:
                partner = self.partner
                if not partner.alive:
                    self.partner = None
                    self.mate = False
                    self.state = "normal"
                else:
                    # Move toward each other
                    midpoint_x = (self.x + partner.x) / 2
                    midpoint_y = (self.y + partner.y) / 2
                    self.move_toward_point(midpoint_x, midpoint_y)
                    partner.move_toward_point(midpoint_x, midpoint_y)

                    # Collide and create offspring
                    if self.rect.colliderect(partner.rect):
                        print("POP — mating success!")
                        self.create_offspring(partner, arvoonians, self.WIDTH, self.HEIGHT)
                        # Reset mating cooldowns
                        for p in [self, partner]:
                            p.mating_cooldown = 5
                            p.mate = False
                            p.partner = None
                            p.state = "normal"


