# Programmieraufgabe 2: Bahn-Verbindungssuche (Public Transport Route Planner)

## About the Project
This project provides an interactive tool for planning routes in public transport networks. It utilizes data from https://gtfs.de/ to generate the optimal paths between stations in the German public transport network.

## Key Features
- Optimal route planning for all public transport stations in Germany.
- Display transfer stations along the planned route.
- Use of A* search algorithm to find the shortest path between stations.

## Libraries Used
The program is implemented in Python and makes use of the following libraries:
- pandas: Used for handling and processing the large datasets.
- numpy: Used for numerical operations.
- datetime: Used for handling date and time data.
- rapidfuzz: Used for handling user inputs

## Instructions for Use
1. Start the program with `python ui.py`
2. When prompted, input your start station and end station. The program will then generate and display the optimal route, including any transfer stations.

## License
This project is under the GPL v3 license. For more information, see the [LICENSE] file.
