# This file is part of the Public Transport Route Planner project.
# Copyright (C) 2023 Tudor Ionescu and Lea Gercken
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

import datetime as dt

import data_processing as dp
from rapidfuzz import process


def get_station_input(stop_dict, stops):
    """
    Prompt the user to enter the start and end stations.

    Parametes:
    stop_dict (dict): A dictionary mapping station names to their coordinates.

    Returns:
    tuple: Tuple containing the start and end station names entered by the user.
    """
    start_station = "\nEnter the start station:\n"
    start_station = input(grey(start_station))
    message = "Did you mean one of these stations?"

    while start_station not in stop_dict:
        suggestions = get_suggestions(stops, start_station)
        print(grey(message))
        for suggestion in suggestions:
            print(suggestion)
        start_station = "Please enter the exact name of the station from the suggestions.\n"
        start_station = input(grey(start_station))

    end_station = "\nEnter the end station:\n"
    end_station = input(grey(end_station))

    while end_station not in stop_dict:
        suggestions = get_suggestions(stops, end_station)
        print(grey(message))
        for suggestion in suggestions:
            print(suggestion)
        end_station = "Please enter the exact name of the station from the suggestions.\n"
        end_station = input(grey(end_station))

    return start_station, end_station

def get_suggestions(stops, user_input):
    '''
    Returns a list of stations that match the user input.

    Parameters:
    stops      (DataFrame): The dataframe containing stops information.
    user_input       (str): The input entered by the user.

    Returns:
    list: A list of station names that match the user input.
    '''
    stop_names = stops['stop_name'].values
    suggestions = process.extract(user_input, stop_names)

    station_names = list(set([element[0] for element in suggestions]))


    return station_names

def bold(string):
    '''
    Returns the bold version of a givan string

    Parameters:
    string (str): The string to be modified

    Returns:
    str: The bold version of the string
    '''
    return "\033[1m" + string + "\033[0m"

def grey(string):
    '''
    Returns the grey version of a givan string

    Parameters:
    string (str): The string to be modified

    Returns:
    str: The grey version of the string
    '''
    return "\033[2m" + string + "\033[0m"


# Load data
stop_times, stops, trips = dp.load_data()
total_list = dp.get_total_list(stop_times, stops, trips)
all_route_stops = dp.get_routes_coordinates(total_list)
stop_dict = dp.convert_to_dict(all_route_stops)

# Build graph
graph = dp.build_graph(all_route_stops, stop_dict)

# Get user input
start_station, end_station = get_station_input(stop_dict, stops)

# Compute shortest path and transfer stations
path = dp.a_star(graph, start_station, end_station, stop_dict)

# Get the transfer stations
transfer_stations = dp.get_transfer_stations(total_list, path, start_station, end_station)

# Calculate the total travel time
total_time = dp.calculate_traveling_time(total_list, path)
total_time_parts = list(map(int, total_time.split(':')))
total_time_delta = dt.timedelta(hours=total_time_parts[0], minutes=total_time_parts[1], seconds=total_time_parts[2])

# Get the departure time of the first train
departure_time = dt.datetime.strptime(dp.get_departure_time(total_list, start_station), "%H:%M:%S")

# Calculate arrival time at the destination
arrival_time = (departure_time + total_time_delta).time()


if path:
    # Print shortest path
    time_info = f"\nYour train departs from {start_station} at {departure_time.time()} and arrives at {end_station} at {arrival_time}"
    destination_message = f"\nThe departure time of your train in {start_station} is: {departure_time}"
    final_message = f"\nThe shortest path from {start_station} to {end_station} is:"
    print(bold(grey(final_message)))
    print(grey(" -> ".join(transfer_stations)))
    print(grey(time_info))
else:
    print(f"No path found between {start_station} and {end_station}")