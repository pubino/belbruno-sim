# Belbruno Transfer Simulator

[Run in your browser](https://pubino.github.io/belbruno-sim/).

The browser includes the three presets from the Java menu and all four
integrator modes. Midpoint preserves the original unsoftened drift-and-kick
update. The Test preset starts with two coincident bodies. Midpoint and
TrapNewt report that singularity, and Runge–Kutta 4 uses the original softened
force. The browser wires Runge–Kutta 4 to its original Java branch.

The Python model runs in a Pyodide worker. The build exports initial conditions
from the Java app, and the tests compare coordinates, velocities and
accelerations with the original integrators.

### Browser development

```sh
docker-compose up --build preview
# Preview at http://localhost:8000
docker-compose run --build --rm js-check
docker-compose run --build --rm test
```

For a local build with JDK 25, uv and Node installed:

```sh
uv sync --locked --python 3.13.12
uv run python scripts/build_site.py
uv run playwright install --only-shell chromium
uv run python -m unittest discover -s tests -v
npm ci
npm run check
```

Part of [Prof. Robert Vanderbei's Java Applications](https://pubino.github.io/vanderbei-apps#belbruno-sim).

A Java-based gravitational N-body simulator by Professor Robert Vanderbei, Princeton University, demonstrating low-energy lunar transfer trajectories using the weak stability boundary (WSB) concept developed by Edward Belbruno.

## Overview

The Belbruno transfer exploits the complex gravitational interactions between the Earth, Moon, and Sun to achieve fuel-efficient spacecraft trajectories. Unlike traditional Hohmann transfers, these trajectories use chaotic dynamics near the Lagrange points to capture into lunar orbit with minimal fuel.

## Running the Application

### Prerequisites

- Java 11 or later (tested with Java 25)

### Quick Start

From the `belbruno-sim` directory:

```bash
# Build and run
make run

# Or build the macOS app and double-click it
make app
open dist/BelbrunoSimulator.app
```

### Usage

1. **Select a simulation** from the "Instance" dropdown menu:
   - L1-L5 M/m=2: Lagrange points with mass ratio 2
   - L1-L5 M/m=40: Lagrange points with mass ratio 40 (Earth-Moon like)
   - Test: Test configuration

2. Click **Start** to begin the animation
3. Use **Pause/Play** to control the simulation
4. Adjust parameters:
   - **FrameRotationRate**: Rotate the reference frame
   - **dt**: Time step for numerical integration
   - **warp**: Speed multiplier (frames computed per display update)
   - **n**: Number of bodies

### Numerical Integrators

- **Midpoint** (default): Symplectic midpoint method
- **RungeKutta4**: Classic 4th-order Runge-Kutta
- **TrapNewt**: Trapezoidal with Newton correction
- **Animate Only**: Display without physics computation

## Development

### Project Structure

```
belbruno-sim/
├── astro/galaxy/
│   ├── Belbruno.java        # Main application (JApplet-based GUI)
│   ├── BelbrunoCanvas.java  # Animation canvas and physics engine
│   ├── Body.java            # Celestial body class
│   └── Data.java            # Initial conditions for simulations
├── myutil/
│   ├── AppletFrame.java     # Frame wrapper for running applets standalone
│   ├── GL.java              # Graphics library for 2D drawing
│   ├── SL.java              # String/number parsing utilities
│   └── Format.java          # Number formatting utilities
├── scripts/
│   ├── build.sh             # Build JAR file
│   ├── create-app-bundle.sh # Create macOS .app bundle
│   ├── setup-notarization.sh # Setup Apple credentials
│   └── sign-and-notarize.sh  # Sign and notarize for distribution
├── Makefile                 # Build automation
├── README.md
└── .gitignore
```

### Building with Make

```bash
make           # Build JAR file
make app       # Build macOS app bundle
make run       # Build and run
make clean     # Clean build artifacts
make distclean # Clean everything
```

## Scientific Background

Edward Belbruno discovered that spacecraft can use the weak stability boundary (WSB) - a region of space where gravitational influences from multiple bodies create complex dynamics - to achieve fuel-efficient transfers between Earth and Moon.

Key concepts:
- **Weak Stability Boundary**: Regions where capture and escape are finely balanced
- **Lagrange Points**: L1-L5 equilibrium points in the three-body problem
- **Low-Energy Transfers**: Trajectories that exploit gravitational chaos

## History

This simulator was originally written as a Java Applet for web browsers. It has been updated to run as a standalone desktop application.

## References

- Belbruno, E. (2004). Capture Dynamics and Chaotic Motions in Celestial Mechanics
- Belbruno, E. & Miller, J. (1993). Sun-perturbed Earth-to-Moon transfers with ballistic capture
- Lagrange points: https://en.wikipedia.org/wiki/Lagrange_point
