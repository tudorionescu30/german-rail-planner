# German Rail Planner 🚂

An interactive tool for exploring the German railway network with timetables, maps, and route planning.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Qt](https://img.shields.io/badge/PySide6-Qt-green.svg)](https://www.qt.io/)
[![License](https://img.shields.io/badge/License-GPL%20v3-blue.svg)](LICENSE)

## About

This project provides two complementary tools for working with German public transport data:

1. **Interactive Train Map** - Visual display of all train stations and routes in Germany
2. **Route Planner** - Find optimal routes between stations using A* search algorithm

Data source: [GTFS.de](https://gtfs.de/) (Schienenregionalverkehr Deutschland)

## Features

### 01_Interactive_Map
- 🗺️ Interactive map showing all train stations in Germany
- 📍 Click on stations to view their timetables
- 🔍 Zoom in/out with mouse scroll or trackpad pinch
- 📊 Display departure times, destinations, and arrival times

### 02_Route_Planner
- 🔎 Find optimal routes between any two stations
- 🔄 Shows transfer stations along the route
- ⚡ Uses A* algorithm for efficient pathfinding
- 💡 Fuzzy search for station name suggestions

## Project Structure

```
├── 01_Interactive_Map/
│   ├── ui.py              # Main application with Qt GUI
│   ├── README.md          # Original documentation
│   └── LICENSE
├── 02_Route_Planner/
│   ├── ui.py              # CLI interface
│   ├── data_processing.py # A* algorithm & data handling
│   ├── README.md          # Original documentation
│   └── LICENSE
└── data/                  # GTFS data files
    ├── stops.txt
    ├── stop_times.txt
    ├── trips.txt
    ├── routes.txt
    └── ...
```

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/german-rail-planner.git
cd german-rail-planner

# Install dependencies
pip install pandas numpy PySide6 rapidfuzz
```

## Usage

### Interactive Map
```bash
cd 01_Interactive_Map
python ui.py
```

### Route Planner
```bash
cd 02_Route_Planner
python ui.py
```
Then follow the prompts to enter your start and end stations.

## Algorithm

The route planner uses the **A* search algorithm** with geodesic distance as the heuristic function:

```python
def get_heuristic(start, end):
    """Calculate Euclidean distance between coordinates"""
    return sqrt((end[0]-start[0])**2 + (end[1]-start[1])**2)
```

The algorithm explores the graph of connected stations, prioritizing paths that minimize the sum of:
- Actual distance traveled
- Estimated distance to destination

## Screenshots

*[Add screenshots of your application here]*

## Technologies Used

- **Python 3.8+**
- **PySide6/Qt** - GUI framework
- **Pandas** - Data processing
- **NumPy** - Numerical operations
- **RapidFuzz** - Fuzzy string matching for station search

## Data Source

The project uses GTFS (General Transit Feed Specification) data from [gtfs.de](https://gtfs.de/), specifically the "Schienenregionalverkehr Deutschland" dataset.

## License

This project is licensed under the GNU General Public License v3.0 - see the [LICENSE](LICENSE) file for details.

## Authors

- **Tudor Ionescu** - tudor.ionescu@student.jade-hs.de
- **Lea Gercken** (Route Planner collaboration)

## Acknowledgments

- Jade University of Applied Sciences - Angewandtes Programmieren course
- GTFS.de for providing open transport data
