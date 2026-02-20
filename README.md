# ඞ Among Us - First Order Logic Solver

## 📖 Overview
This project implements a logic-based solver for the popular game *Among Us*, using **First Order Logic (FOL)** to deduce the identity of the Impostor. 

Based on the project requirements, the application allows users to input testimonies from crewmates (Alice, Bob, Charlie, Dave) regarding their locations and observations. The system then uses the **Mace4** model finder to search for a logical model that satisfies the game rules and player statements, identifying the Impostor who is lying.

## ✨ Features
-   🖥️ **Interactive GUI**: built with **Pygame** featuring player sprites, interactive dialogs, and animations.
-   ⚙️ **Logic Engine**: detailed FOL ruleset defining properties of Crewmates (truth-tellers) and Impostors (liars).
-   🤖 **Automated Deduction**: integrates with **Mace4** to automatically solve the puzzle based on user input.
-   💬 **Dynamic Testimony**: simplistic interface to assign locations and "saw" statements to each player.
-   🎨 **Visual Feedback**:
    -   Starfield background animation.
    -   Processing phase with scanning animations.
    -   Clear visual indication of the result (Ejection screen).

## 🛠️ Technologies Used
-   🐍 **Python 3.8+**
-   🎮 **Pygame**: For the graphical user interface.
-   🧠 **Mace4 (Prover9/Mace4)**: For finding models in First Order Logic.

## 📋 Prerequisites
1.  **Operating System**: Linux or **WSL** (Windows Subsystem for Linux) is required.
    -   This project uses `mace4`, which must be executable in your environment.
2.  **Python 3.8+**
3.  **Pygame**: `pip install pygame`
4.  **Mace4**: You must have `mace4` installed and added to your system's `PATH`.
    -   Download from: [Prover9/Mace4 Website](https://www.cs.unm.edu/~mccune/mace4/)
    -   Ensure running `mace4` in a terminal works before launching the app.

## ⚙️ Installation
1.  Clone this repository.
2.  Install the required Python packages:
    ```bash
    pip install pygame
    ```
3.  Ensure `mace4` is installed and accessible in your command line.

## 🚀 Usage

### Graphical Interface (Recommended)
Run the main application:
```bash
python main.py
```
1.  **Input Phase**: Click on each crewmate (Alice, Bob, Charlie, Dave) to open their testimony dialog.
2.  **Set Testimony**: Select the room the player claims to be in, and optionally, who they saw in a specific room.
3.  **Solve**: Once all players have given their testimony, click the "SOLVE" button.
4.  **Result**: The application will display whether an Impostor was found based on the logical contradictions.

### Console Interface
For a text-based experience or debugging:
```bash
python amongus_console.py
```
Follow the on-screen prompts to select statements for each player.

## 🧠 Logic & Rules
The core logic is defined in `amongus_rules.in`. The fundamental axioms are:
-   **Roles**: Every player is either a **Crewmate** or an **Impostor**.
-   **Uniqueness**: There is exactly **one** Impostor.
-   **Truth**:
    -   **Crewmates** always tell the truth.
    -   **Impostors** may lie (in this model, their statements are treated as false).
-   **Physics**: Players cannot be in two places at once.

## 📂 Project Structure
-   `main.py`: Entry point for the GUI application.
-   `ui/`: Contains all GUI-related code (Pygame logic, sprites, components).
-   `amongus_console.py`: CLI version of the solver.
-   `amongus_rules.in`: The static FOL rules defining the game universe.
-   `amongus_facts.in`: Auto-generated file containing player statements for the current round.
-   `amongus_combined.in`: The final input file sent to Mace4 (Rules + Facts).

## 👥 Team

| Name | GitHub |
| :--- | :--- |
|  **Alex Tat** | [@alex91tat](https://github.com/alex91tat) |
|  **Ariana Turc** | [@arianaturc](https://github.com/arianaturc) |
|  **Paul Dobra** | [@pold8](https://github.com/pold8) |
