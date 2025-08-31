# Kepler_orbital_Simulation
# Kepler Orbit Simulation

This project is a physics-accurate simulation of planetary orbits around the Sun, built using Pygame and Python. It uses the analytical solution of Kepler’s equations to model elliptical orbital paths and faithfully implements Kepler’s First, Second, and Third Laws of planetary motion.

## Features

- **Physics-accurate simulation** using analytical Kepler equations
- **Elliptical orbits** for all eight major planets
- **Kepler’s Laws implemented:**
  - **First Law:** Orbits are ellipses with the Sun at one focus
  - **Second Law:** Planets sweep out equal areas in equal times (motion is faster near perihelion, slower near aphelion)
  - **Third Law:** Orbital periods scale with the semi-major axis (T² ∝ a³)
- **Realistic speed variation:** Planets move faster near perihelion and slower near aphelion
- **Animated orbital trails** showing recent paths
- **Speed verification:** Planet speeds are plotted over time using matplotlib for visual analysis
- **Logarithmic scaling** so all orbits fit on screen

## Requirements

- Python 3.x
- Pygame
- NumPy
- Matplotlib

Install dependencies with:

```bash
pip install pygame numpy matplotlib
```

## How to Run

1. Clone this repository or download the code.
2. Install the required dependencies.
3. Run the simulation:

```bash
python orbit_simulation.py
```

## Project Structure

- `orbit_simulation.py`: Main simulation code
- `README.md`: Project description and instructions

## Screenshots
<img width="1397" height="890" alt="Screenshot 2025-08-31 at 11 52 42" src="https://github.com/user-attachments/assets/4caf8215-8d48-4fb0-bfe2-39fa86f7e552" />

<img width="1675" height="1006" alt="Screenshot 2025-08-31 at 11 55 09" src="https://github.com/user-attachments/assets/a316fb73-6c63-42f8-9f3f-92e2521e347e" />


## Credits

- Orbital data from NASA and Wikipedia
- Simulation based on analytical solutions to Kepler’s equations

## License

This project is open source and available under the MIT License.
