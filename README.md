\# AI Maze Solver Using Pathfinding Algorithms



A Python Pygame-based Artificial Intelligence academic project that visualizes maze pathfinding using \*\*A\*\*\*, \*\*BFS\*\*, and \*\*DFS\*\* algorithms.



\## Project Overview



\*\*AI Maze Solver Using Pathfinding Algorithms\*\* is an interactive visualization project built with Python and Pygame. The user can enter a grid size, select a pathfinding algorithm, choose a start and goal position, and then visualize the generated path inside a randomly created obstacle grid.



This project demonstrates basic Artificial Intelligence search techniques and compares how different algorithms solve a maze/pathfinding problem.



\## Features



\* Interactive Pygame GUI

\* Start screen with background image

\* User-defined grid size

\* Random obstacle generation

\* Start and goal point selection using mouse click

\* Path visualization

\* Algorithm selection menu

\* A\* Search Algorithm

\* Breadth-First Search (BFS)

\* Depth-First Search (DFS)

\* Iteration count tracking

\* Execution time tracking

\* Result saving system

\* Last result display option

\* PyInstaller-ready executable build support



\## Algorithms Used



\### 1. A\* Search Algorithm



A\* uses a heuristic function to find an efficient path from the start node to the goal node. It combines the actual cost and estimated cost to guide the search.



\### 2. Breadth-First Search (BFS)



BFS explores nodes level by level. It is useful for finding the shortest path in an unweighted grid.



\### 3. Depth-First Search (DFS)



DFS explores as deep as possible before backtracking. It is useful for understanding graph traversal, although it may not always find the shortest path.



\## Technologies Used



\* Python

\* Pygame

\* NumPy

\* Heap Queue

\* Deque

\* File Handling

\* Search Algorithms

\* Artificial Intelligence Concepts



\## Project Structure



```text

Academic-Project-on-Artificial-Intelligence/

│

├── another.py

├── field1.png

├── README.md

├── requirements.txt

├── .gitignore

│

└── results.txt

```



> Note: `results.txt` is generated automatically after running the program. It does not need to be uploaded to GitHub.



\## Required Files



Make sure these files are in the same project folder:



```text

another.py

field1.png

```



The `field1.png` file is used as the start screen background image.



\## How to Run the Project



\### Step 1: Clone the Repository



```bash

git clone https://github.com/Elahi-01/Academic-Project-on-Artificial-Intelligence.git

cd Academic-Project-on-Artificial-Intelligence

```



\### Step 2: Install Required Packages



```bash

pip install -r requirements.txt

```



If `requirements.txt` is not available, install the packages manually:



```bash

pip install pygame numpy

```



\### Step 3: Run the Project



```bash

python another.py

```



\## How to Use



1\. Open the application.

2\. Click \*\*Start Game\*\*.

3\. Enter a grid size between \*\*1 and 65\*\*.

4\. Select an algorithm:



&#x20;  \* Press `1` for A\*

&#x20;  \* Press `2` for BFS

&#x20;  \* Press `3` for DFS

5\. Click on the grid to select the \*\*start point\*\*.

6\. Click again to select the \*\*goal point\*\*.

7\. Click the \*\*Go\*\* button to run the selected algorithm.

8\. The path will be displayed in green if a path is found.

9\. Click \*\*Results\*\* from the start menu to view the last saved result.



\## Color Meaning



| Color | Meaning          |

| ----- | ---------------- |

| White | Empty cell       |

| Black | Obstacle         |

| Red   | Start point      |

| Blue  | Goal point       |

| Green | Final path       |

| Gray  | Grid line/button |



\## Result Tracking



The program saves algorithm performance results in `results.txt`.



Saved information includes:



\* Algorithm name

\* Number of iterations

\* Time taken

\* Start position

\* Goal position



\## Build Windows EXE



To create a Windows executable file:



```bash

pip install pyinstaller

pyinstaller --onefile --windowed --add-data "field1.png;." another.py

```



After building, the executable file will be created inside:



```text

dist/another.exe

```



You can rename it to:



```text

AI\_Maze\_Solver\_Demo.exe

```



\## Playable Demo



Download the Windows executable demo from the \*\*Releases\*\* section:



```text

https://github.com/Elahi-01/Academic-Project-on-Artificial-Intelligence/releases

```



\### How to Run the EXE



1\. Download the `.exe` file from Releases.

2\. Double click to run.

3\. If Windows shows a security warning, click \*\*More info → Run anyway\*\*.



\## Academic Purpose



This project was developed as an academic Artificial Intelligence project to demonstrate search algorithms and pathfinding visualization using Python.



\## Author



\*\*MD Fazley Elahi\*\*



GitHub: \[Elahi-01](https://github.com/Elahi-01)



\## License



This project is created for academic and learning purposes.



