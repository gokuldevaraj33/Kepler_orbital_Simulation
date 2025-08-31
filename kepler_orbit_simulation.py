# orbit_simulation.py

import pygame
import math
import matplotlib.pyplot as plt
import numpy as np  

# Initialize pygame library
pygame.init()

# Set up the window size for the simulation
WIDTH, HEIGHT = 1400, 900
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Orbit Simulation")

# AU_MAX is the maximum distance in Astronomical Units (AU) to display (Neptune is about 30 AU, so 40 is enough)
AU_MAX = 40
# MAX_RADIUS is the largest possible radius for an orbit on the screen, leaving a 50 pixel margin
MAX_RADIUS = min(WIDTH // 2, HEIGHT // 2) - 50

def scale_au(au):
    """
    Convert a distance in AU to pixels for display.
    Uses a logarithmic scale so that outer planets (with large orbits) still fit on the screen.
    This prevents Neptune's orbit from being too large to display.
    """
    return math.log(1 + au) / math.log(1 + AU_MAX) * MAX_RADIUS

# ------------ Kepler helpers ------------

def solve_kepler(M, e, iters=6):
    """
    Solve Kepler's Equation: M = E - e*sin(E)
    M = Mean anomaly (how far the planet has moved in its orbit, in radians)
    e = eccentricity (how stretched the ellipse is, 0=circle, close to 1=very stretched)
    E = Eccentric anomaly (an angle used to find the planet's position on the ellipse)
    Uses Newton's method to solve for E numerically.
    """
    # Make sure M is between 0 and 2*pi
    M = (M + math.tau) % math.tau
    # Initial guess for E: if e is small, use M; if e is large, use pi
    E = M if e < 0.8 else math.pi
    # Iterate to improve the solution
    for _ in range(iters):
        f = E - e * math.sin(E) - M      # Kepler's equation
        fp = 1 - e * math.cos(E)         # Derivative with respect to E
        E -= f / fp                      # Newton's method update
    return E

class Planet:
    def __init__(self, mass, radius, a, e, color, M0=0.0):
        # mass: planet's mass (not used in simulation, but included for completeness)
        # radius: how big to draw the planet (pixels)
        # a: semi-major axis (average distance from Sun, in AU)
        # e: eccentricity (how stretched the orbit is)
        # color: RGB tuple for drawing
        self.mass = mass
        self.radius = radius
        self.a = a
        self.e = e
        self.color = color

        # Precompute scaled ellipse parameters for drawing
        self.a_scaled = scale_au(self.a)  # semi-major axis in pixels
        self.b_scaled = self.a_scaled * math.sqrt(1 - self.e**2)  # semi-minor axis in pixels
        self.c_scaled = self.a_scaled * self.e  # distance from center to focus (Sun)

        # Kepler's Third Law: T^2 ∝ a^3, so T = a^(3/2)
        # T: orbital period in years
        self.T = self.a ** 1.5
        # n: mean motion (radians per year), how fast the planet moves around the Sun
        self.n = math.tau / self.T

        # M: mean anomaly (current position in orbit, in radians)
        self.M = M0
        # E0: initial eccentric anomaly, solved from Kepler's equation
        E0 = solve_kepler(self.M, self.e)
        # Initial position (x, y) in pixels, relative to the center of the ellipse
        self.x = self.a_scaled * math.cos(E0) - self.c_scaled
        self.y = self.b_scaled * math.sin(E0)

        # Trail: stores previous positions for drawing the path
        self.trail = np.empty((0, 2), dtype=np.float64)

    def update_position(self, trail_surface, sun_position, dt_years):
        """
        Update the planet's position for the next frame.
        dt_years: time step in years (how much time passes per frame)
        """
        # Advance mean anomaly by n * dt_years (how far the planet moves in this time step)
        self.M = (self.M + self.n * dt_years) % math.tau
        # Solve for eccentric anomaly E using Kepler's equation
        E = solve_kepler(self.M, self.e)
        # True anomaly (nu): actual angle from the Sun to the planet
        nu = 2 * math.atan2(math.sqrt(1 + self.e) * math.sin(E / 2),
                            math.sqrt(1 - self.e) * math.cos(E / 2))
        # Distance from Sun to planet at this point in orbit (in pixels)
        r = self.a_scaled * (1 - self.e * math.cos(E))

        # Calculate new (x, y) position in pixels, relative to ellipse center
        self.x = r * math.cos(nu) - self.c_scaled
        self.y = r * math.sin(nu)

        # Add new position to trail for drawing the path
        pos = np.array([[self.x, self.y]])
        self.trail = np.vstack([self.trail, pos])
        # Keep only the last 200 positions for the trail
        if self.trail.shape[0] > 200:
            self.trail = self.trail[-200:]

        # Draw the trail point on the trail_surface (semi-transparent)
        sx, sy = sun_position
        pygame.draw.circle(
            trail_surface,
            (*self.color, 150),  # color with alpha for transparency
            (int(sx + self.x), int(sy + self.y)),
            2
        )

    def draw(self, surface, sun_position):
        """
        Draw the planet as a circle at its current position.
        """
        sx, sy = sun_position
        pygame.draw.circle(
            surface,
            self.color,
            (int(sx + self.x), int(sy + self.y)),
            self.radius
        )

    def get_speed(self, dt_years):
        """
        Calculate the planet's speed (pixels/year) based on its movement between frames.
        Uses the last two positions in the trail.
        """
        if self.trail.shape[0] > 1:
            speed = np.linalg.norm(self.trail[-1] - self.trail[-2]) / dt_years
            return speed
        else:
            return 0.0

class Sun:
    def __init__(self, mass, radius, sun_position, color):
        # mass: Sun's mass (not used in simulation, but included for completeness)
        # radius: how big to draw the Sun (pixels)
        # sun_position: (x, y) coordinates of the Sun on the screen
        # color: RGB tuple for drawing
        self.mass = mass
        self.radius = radius
        self.sun_position = sun_position
        self.color = color

    def draw(self, surface):
        """
        Draw the Sun as a circle at its position.
        """
        pygame.draw.circle(surface, self.color, self.sun_position, self.radius)

# --- bodies ---

# Create the Sun object at the center of the screen
sun = Sun(
    mass=1.989e30,  # Sun's mass in kg (not used in simulation)
    radius=10,      # Sun's radius in pixels
    sun_position=(WIDTH // 2, HEIGHT // 2),  # Center of the screen
    color=(255, 255, 0)  # Yellow
)

# Data for each planet: mass (kg), radius (pixels), semi-major axis (AU), eccentricity, color (RGB)
planet_data = {
    "mercury": {"mass": 3.3011e23, "radius": 3, "a": 0.3871, "e": 0.2056, "color": (180, 180, 180)},
    "venus":   {"mass": 4.867e24,  "radius": 4, "a": 0.72,   "e": 0.007,  "color": (218, 165, 32)},
    "earth":   {"mass": 5.972e24,  "radius": 5, "a": 1.0,    "e": 0.017,  "color": (100, 100, 255)},
    "mars":    {"mass": 6.417e23,  "radius": 6, "a": 1.52,   "e": 0.093,  "color": (188, 39, 50)},
    "jupiter": {"mass": 1.898e27,  "radius": 8, "a": 5.20,   "e": 0.049,  "color": (210, 180, 140)},
    "saturn":  {"mass": 5.683e26,  "radius": 7, "a": 9.58,   "e": 0.056,  "color": (222, 200, 100)},
    "uranus":  {"mass": 8.681e25,  "radius": 6, "a": 19.2,   "e": 0.046,  "color": (173, 216, 230)},
    "neptune": {"mass": 1.024e26,  "radius": 6, "a": 30.1,   "e": 0.010,  "color": (70, 130, 180)}
}

# Create Planet objects for each planet using the data above
planets = {name: Planet(**cfg) for name, cfg in planet_data.items()}

def main():
    # Create a surface for drawing trails (so trails persist between frames)
    trail_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    running = True
    clock = pygame.time.Clock()
    dt_years = 1.0 / 240  # Each frame advances the simulation by 1/240 years

    # Dictionary to store speed values for each planet for plotting later
    planet_speeds = {name: [] for name in planets.keys()}

    while running:
        clock.tick(60)  # Limit to 60 frames per second
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Fill the screen with black
        screen.fill((0, 0, 0))
        # Optionally fade the trail surface (commented out)
        # trail_surface.fill((0, 0, 0, 15), special_flags=pygame.BLEND_RGBA_SUB)

        # Draw the trails first, then the Sun and planets
        screen.blit(trail_surface, (0, 0))
        sun.draw(screen)

        # Update and draw each planet
        for name, p in planets.items():
            p.update_position(trail_surface, sun.sun_position, dt_years)
            speed = p.get_speed(dt_years)  # Calculate speed for this frame
            planet_speeds[name].append(speed)  # Store speed for plotting
            p.draw(screen, sun.sun_position)

        # Update the display
        pygame.display.flip()

    # When the simulation ends, close pygame
    pygame.quit()

    # --- plot planet speeds vs time in years ---
    # Create an array of time values (in years) for the x-axis
    time_years = np.arange(len(next(iter(planet_speeds.values())))) * dt_years
    # Plot the speed of each planet over time
    for name, speeds in planet_speeds.items():
        plt.plot(time_years, speeds, label=name)

    plt.xlabel("Time (years)")
    plt.ylabel("Speed (pixels/year)")
    plt.title("Planet Speeds over Time")
    plt.legend()
    plt.show()

# Run the main function if this file is executed directly
if __name__ == "__main__":
    main()
