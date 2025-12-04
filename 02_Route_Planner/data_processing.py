# This file is part of the Programmieraufgabe 2: Bahn-Verbindungssuche project.
# Copyright (C) 2023 Tudor Ionescu and Lea Gercken
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

import datetime as dt

import numpy as np
import pandas as pd


def get_routes_coordinates(total_list):
    """
    Retrieves the coordinates of all routes.
    This function groups the total_list attribute by 'route_id', selects the
    first 'trip_id' for each route, and sorts the data by 'stop_sequence'.
    It then iterates over each route and constructs a list of tuples containing
    the 'stop_id' and its corresponding latitude and longitude coordinates.
    These lists are appended to the 'all_route_stops' list.

    Returns:
    list: A list of lists, where each list contains tuples of 'stop_id' and
          its corresponding latitude and longitude coordinates for each route.
    """
    unique_trip_ids = total_list.groupby('route_id')['trip_id'].first()
    total_list = total_list[total_list['trip_id'].isin(unique_trip_ids)]
    total_list = total_list.sort_values('stop_sequence')
    route_grouped = total_list.groupby(['route_id'])

    all_route_stops = []
    for _, group in route_grouped:
        route_coordinates = list(
            zip(group['stop_name'], zip(group['stop_lat'], group['stop_lon']), group['route_id']))
        all_route_stops.append(route_coordinates)

    return all_route_stops

def get_total_list(stop_times, stops, trips):
    """
    Merges the stop_times, stops, and trips dataframes into a single dataframe.

    Parameters:
    stop_times (DataFrame): The dataframe containing stop times information.
    stops      (DataFrame): The dataframe containing stops information.
    trips      (DataFrame): The dataframe containing trips information.

    Returns:
    DataFrame: The merged dataframe containing stop times, stops, and trips information with unnecessary columns dropped.
    """
    big_list = pd.merge(stop_times, stops)
    total_list = pd.merge(big_list, trips)

    total_list = total_list.drop(['location_type', 'pickup_type', 'parent_station',
                                  'drop_off_type', 'service_id'], axis=1)

    return total_list

def load_data():
    """
    Loads the stop_times, stops, and trips data from data directory.

    Returns:
    Tuple[DataFrame, DataFrame, DataFrame]: A tuple containing three dataframes for stop_times, stops, and trips respectively.
    """
    stop_times = pd.read_csv("data/stop_times.txt")
    stops = pd.read_csv("data/stops.txt")
    trips = pd.read_csv("data/trips.txt")

    return stop_times, stops, trips

def convert_to_dict(all_route_stops):
    """
    Convert a list of route stops into a dictionary.

    Parameters:
    all_route_stops (list): List of routes and their corresponding stops.

    Returns:
    dict: Dictionary mapping stop names to their coordinates.
    """
    stop_dict = {}
    for route in all_route_stops:
        for stop in route:
            stop_name, coordinates, _ = stop
            stop_dict[stop_name] = coordinates

    return stop_dict

def get_heuristic(start, end):
    """
    Calculate and return the distance between two points.

    The function uses the formula sqrt((x2-x1)**2 + (y2-y1)**2) to
    calculate the distance between the points (x1, y1) and (x2, y2).

    Parameters:
    start (tuple): A tuple representing the starting point (x1, y1).
    end   (tuple): A tuple representing the ending point (x2, y2).

    Returns:
    float: The distance between the two points.
    """
    x1, y1 = start
    x2, y2 = end
    distance = np.sqrt((x2-x1)**2 + (y2-y1)**2)

    return distance

def a_star(graph, start, goal, stop_dict):
    """
    Implements the A* search algorithm to find the shortest path in a graph.

    The function maintains a set of nodes for which a shortest path is known
    (the 'open set') and repeatedly selects the node in the open set with
    the smallest estimated total cost to reach the goal, including the known
    cost to reach the node from the start.

    Parameters:
    graph     (dict): A dictionary representing the graph, where the keys are node names
                      and the values are lists of tuples, each containing a neighboring
                      node name and the distance to that node.
    start      (str): The name of the start node.
    goal       (str): The name of the goal node.
    stop_dict (dict): A dictionary with each station as a key and its coordinates as values.

    Returns:
    list:  A list of nodes representing the shortest path from start to goal,
           if such a path exists.
    tuple: A tuple containing two None values if no path exists.
    """
    open_set = {start}
    came_from = {}

    g_score = {node: float('inf') for node in stop_dict.keys()}
    g_score[start] = 0

    f_score = {node: float('inf') for node in stop_dict.keys()}
    f_score[start] = get_heuristic(stop_dict[start], stop_dict[goal])

    while open_set:
        current = min(open_set, key=lambda node: f_score[node])
        if current == goal:
            return reconstruct_path(came_from, current)

        open_set.remove(current)
        for neighbor, distance in graph[current]:
            tentative_gScore = g_score[current] + distance

            if tentative_gScore < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_gScore
                f_score[neighbor] = tentative_gScore + get_heuristic(stop_dict[neighbor], stop_dict[goal])

                if neighbor not in open_set:
                    open_set.add(neighbor)

    return None, None

def reconstruct_path(came_from, current):
    """
    Reconstructs the shortest path from start to goal by following the 'breadcrumbs'
    in the `came_from` dictionary from the goal to the start.

    The path is constructed in reverse order, starting with the goal, then
    repeatedly adding the node that led to the current one, until the start
    node is reached. The path is then reversed to get from start to goal.

    Parameters:
    came_from (dict): A dictionary mapping each node to the node that led to it
                      on the shortest path from the start node.
    current    (str): The name of the current node (initially the goal node).

    Returns:
    list: A list of nodes representing the shortest path from start to goal.
    """
    total_path = [current]

    while current in came_from.keys():
        current = came_from[current]
        total_path.append(current)

    total_path.reverse()

    return total_path

def build_graph(all_route_stops, stop_dict):
    """
    Builds a graph representation of the routes based on the stop information.

    The graph is a dictionary where the keys are the stop names and the values are
    lists of tuples. Each tuple contains a neighboring stop name and the distance
    to that neighbor.

    Parameters:
    all_route_stops (list): A list of lists, where each list contains tuples of
                            'stop_name' and its corresponding latitude and longitude
                            coordinates for each route.
    stop_dict       (dict): A dictionary mapping stop names to their coordinates.

    Returns:
    dict: A graph representation of the routes.
    """
    graph = {station: [] for station in stop_dict.keys()}
    for route in all_route_stops:
        for i in range(len(route) - 1):
            stop1, stop2 = route[i][0], route[i+1][0]
            distance = get_heuristic(stop_dict[stop1], stop_dict[stop2])
            graph[stop1].append((stop2, distance))
            graph[stop2].append((stop1, distance)) # bidirectional

    return graph

def get_departure_time(total_list, start_station):
    """
    Retrieves the departure time of the start station.

    Parameters:
    total_list (DataFrame): The dataframe containing stop times, stops, and trips information.
    start_station    (str): The start station entered by the user.

    Returns:
    str: The departure time of the start station.
    """
    departure_time = total_list[total_list['stop_name'] == start_station]['departure_time'].values[0]
    return departure_time

def get_transfer_stations(total_list, path, start_station, end_station):
    '''
    Retrieves the transfer stations in a path.

    Parameters:
    total_list (DataFrame): The dataframe containing stop times, stops, and trips information.
    path            (list): A list of stop names in the path.
    start_station    (str): The name of the start station.
    end_station      (str): The name of the end station.

    Returns:
    list: A list of transfer stations in the path.
    '''
    route_ids = [total_list[total_list['stop_name'] == stop]['route_id'].values[0] for stop in path]

    transfer_stations = [start_station]
    previous_route_id = route_ids[0]

    # Iterate over the rest of the stations in the path
    for i in range(1, len(path)):
        if route_ids[i] != previous_route_id:
            transfer_stations.append(path[i])
            previous_route_id = route_ids[i]

    # Always add the end station if it's not already in the list
    if end_station not in transfer_stations:
        transfer_stations.append(end_station)

    return transfer_stations


def calculate_traveling_time(total_list, path):
    """
    Calculate the total traveling time from the departure of the first train
    to the arrival at the final destination.

    Parameters:
    total_list (DataFrame): The dataframe containing stop times, stops, and trips information.
    path            (list): A list of stop names in the path.

    Returns:
    str: The total traveling time as a string in the format 'HH:MM:SS'.
    """
    # Get the departure time of the first station
    departure_row = total_list[total_list['stop_name'] == path[0]]
    departure_time = dt.datetime.strptime(departure_row['departure_time'].values[0], "%H:%M:%S")

    # Get the arrival time at the final destination
    arrival_row = total_list[total_list['stop_name'] == path[-1]]
    arrival_time_str = arrival_row['arrival_time'].values[0]
    arrival_time_parts = list(map(int, arrival_time_str.split(':')))

    # Calculate the datetime object for the arrival time
    arrival_time = departure_time + dt.timedelta(hours=arrival_time_parts[0], minutes=arrival_time_parts[1], seconds=arrival_time_parts[2])

    # Calculate the total traveling time
    total_time = arrival_time - departure_time

    # Return the total traveling time as a string
    return str(total_time)