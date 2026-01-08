# Elemental Physics Simulation ⏳💧🪨

A Python-based "falling sand" physics engine built with Pygame. This simulation implements cellular automata logic to create satisfying interactions between different elements like Sand, Water, and Stone.

## 🎮 Features

* **3 Distinct Elements:**
    * **Sand:** Falls, piles up, and slides down slopes.
    * **Water:** Flows horizontally, levels out, and is displaced by heavier materials.
    * **Stone:** Heavy, solid clusters that sink rapidly in water and sand.
* **Physics Logic:**
    * Gravity and collision detection.
    * **Density Checks:** Heavier elements (Stone) sink through lighter ones (Sand/Water).
    * **Displacement:** Sand sinks in water; water flows around obstacles.
* **Interactive UI:**
    * **Material Picker:** Switch between elements easily.
    * **Brush Size Slider:** Paint single pixels or massive clusters.
    * **Resolution Slider:** dynamic grid resizing (High Res vs. Low Res).
    * Real-time FPS counter.

## 🛠️ Installation & Setup

### Prerequisites
You need **Python 3.x** installed on your machine.

### 1. Install Pygame
This project relies on `pygame` for rendering and input handling. Open your terminal or command prompt and run:

```bash
pip install pygame
2. Download the CodeClone this repository or download the .py file directly.Bashgit clone [https://github.com/WhiteSkyTK/Sand-Sumulation.git]https://github.com/WhiteSkyTK/Sand-Sumulation.git)
cd Sand-Sumulation
🚀 How to RunRun the script using Python:Bashpython main.py
(Make sure your script file is named main.py, or replace it with your actual filename)🕹️ ControlsInputActionLeft ClickSpawn particles (Draw)Right ClickErase particlesKey '1'Select SandKey '2'Select WaterKey '3'Select StoneSpacebarPause/Unpause simulationKey 'R'Reset/Clear the screen🧠 How it WorksThe simulation uses a Grid-Based approach (Cellular Automata).The Grid: The world is divided into a 2D array of cells.The Loop: Every frame, the engine iterates through the grid from bottom to top.The Rules:If a pixel is empty below, gravity pulls the particle down.If the pixel below is occupied, the particle tries to slide diagonally (if it's sand/water).Density Check: If a heavy particle (Stone) sits on a light particle (Water), they swap positions, simulating sinking.📝 LicenseThis project is open-source and free to use.Created with Python and Pygame.
