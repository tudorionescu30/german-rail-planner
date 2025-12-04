# This file is part of 'Programmieraufgabe 1: Bahn-Karte', an application
# that provides a German train routemap and timetable.
#
# 'Programmieraufgabe 1: Bahn-Karte' is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# 'Programmieraufgabe 1: Bahn-Karte' is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with 'Programmieraufgabe 1: Bahn-Karte'. If not, see <https://www.gnu.org/licenses/>.

import sys

import pandas as pd
from PySide6 import QtCore, QtGui, QtWidgets


class TimetableModel(QtCore.QAbstractTableModel):
    def __init__(self):
        """
        Initialize the TimeTableModel instance.

        This method sets up the initial state of the object. It loads the necessary data from the
        data files, generates the route sequences, initializes the current data as an empty DataFrame,
        and precomputes the destinations and arrival times for faster lookup later on.
        """
        super().__init__()
        self.total_list = self.load_needed_data()
        self.stop_sequences = self.get_route_sequence()
        self.current_data = pd.DataFrame()

        self.destinations_precomputed = self.total_list.set_index('stop_id')['stop_name'].to_dict()
        self.arrival_times_precomputed = self.total_list.set_index(['trip_id', 'stop_id'])['arrival_time'].to_dict()

        self.display_trainstation('Germany')

    @QtCore.Slot(str)
    def display_trainstation(self, name):
        """
        Display information related to a given train station.

        This slot function is meant to be connected to a Qt Signal and
        is called when that signal is emitted. It takes a train station
        name as input and modifies the current data of the object to only
        include information related to the given train station. It also
        computes and adds the destinations and arrival times for each trip
        starting from the given station. After the data modification, it
        emits a signal indicating that the layout has changed.

        Notes:
        The function immediately returns if the input name is not a valid
        train station name.

        Parameters:
        name (str): The name of the train station.

        Returns:
        None. The function directly modifies the object's data and doesn't return anything.
        """
        valid_station_names = self.total_list['stop_name'].unique()
        if name not in valid_station_names:
            return

        data = self.total_list[self.total_list.stop_name == name]
        data = data.drop(['stop_name', 'stop_id', 'stop_sequence'], axis=1)
        data["destination"] = None
        data["arrival_time"] = None

        destinations = {}
        arrival_times = {}

        for route_trips in self.stop_sequences:
            for trip_stop_sequence in route_trips[1:]:
                if not trip_stop_sequence:
                    continue

                route_id = route_trips[0]
                last_stop = trip_stop_sequence[1][-1]
                stop_id, arrival_time, _ = last_stop
                trip_id = trip_stop_sequence[0]

                if route_id not in destinations:
                    destination = self.destinations_precomputed.get(stop_id)
                    destinations[route_id] = destination

                arrival_time = self.arrival_times_precomputed.get((trip_id, stop_id))
                arrival_times[trip_id] = arrival_time

        data["destination"] = data["route_id"].map(destinations)
        data["arrival_time"] = data["trip_id"].map(arrival_times)

        data = data.reindex(columns=['trip_id', 'route_id', 'service_id',
                                     'departure_time', 'destination', 'arrival_time'])

        self.current_data = data
        self.layoutChanged.emit()

    def rowCount(self, parent=None):
        """
        Return the number of rows in the current data.

        Returns:
        int: The number of rows in the current data.
        """
        return len(self.current_data)

    def columnCount(self, parent=None):
        """
        Return the number of columns in the current data.

        Returns:
        int: The number of columns in the current data.
        """
        return len(self.current_data.columns)

    def data(self, index, role=QtCore.Qt.DisplayRole):
        """
        Return the data at the given index for the given role.

        Parameters:
        index (QModelIndex): The index of the data.
        role (optional): The role of the data. The default role is DisplayRole.

        Returns:
        str: The data at the given index for the DisplayRole.
        """
        if role == QtCore.Qt.DisplayRole:
            data = self.current_data.iloc[index.row(), index.column()]
            return str(data)

    def headerData(self, section, orientation, role=QtCore.Qt.DisplayRole):
        """
        Return the header data for the given section, orientation, and role.

        Parameters:
        section (int): The index of the section.
        orientation (Qt.Orientation): The orientation of the header.
        role (optional): The role of the data. The default role is DisplayRole.

        Returns:
        str: The header data at the given section for the DisplayRole and Horizontal orientation.
        None: If the role is not DisplayRole or the orientation is not Horizontal.
        """
        if role != QtCore.Qt.DisplayRole or orientation != QtCore.Qt.Orientation.Horizontal:
            return None

        headers = ['Trip', 'Route', 'Service', 'Departure', 'Destination', 'Arrival']
        if section < len(headers):
            return headers[section]

        return None

    def load_needed_data(self):
        """
        Load and process the required data from the dataset files.

        This method reads the 'stop_times.txt', 'stops.txt', and 'trips.txt' files from the data
        directory, and merges them into a single pandas DataFrame. It then cleans the data by
        dropping unnecessary columns and sorting the data by 'route_id', 'trip_id', and 'stop_sequence'.

        Returns:
        DataFrame: The processed DataFrame containing the required data.
        """
        stop_times = pd.read_csv("data/stop_times.txt")
        stops = pd.read_csv("data/stops.txt")
        trips = pd.read_csv("data/trips.txt")

        big_list = pd.merge(stop_times, stops)
        total_list = pd.merge(big_list, trips)

        total_list = total_list.drop(['location_type', 'pickup_type', 'parent_station',
                                      'drop_off_type', 'stop_lon', 'stop_lat'], axis=1)
        total_list = total_list.sort_values(['route_id', 'trip_id', 'stop_sequence'])

        return total_list

    def get_route_sequence(self):
        """
        Generate a sequence of routes, their associated trips, stop sequences and arrival times.

        This function groups the total_list DataFrame by route_id and trip_id.
        For each trip, it forms a sequence of stops (with associated arrival times
        and stop sequences) and appends it to the associated route. The output is
        a list of all routes, each containing the route_id and all associated trip
        stop sequences.

        Returns:
        list: A list of all routes, each represented as a list that starts with the route_id and
        is followed by all associated trip stop sequences. Each trip stop sequence is represented
        as a list that starts with the trip_id and is followed by a list of stops. Each stop is
        represented as a tuple containing the stop_id, arrival_time, and stop_sequence.
        """
        route_grouped = self.total_list.groupby('route_id')
        all_route_sequence = []

        for route_id, route_group in route_grouped:
            trip_grouped = route_group.groupby('trip_id')
            route_trips = [route_id]
            for trip_id, trip_group in trip_grouped:
                trip_stop_sequence = [trip_id, list(zip(trip_group['stop_id'], trip_group['arrival_time'], trip_group['stop_sequence']))]
                route_trips.append(trip_stop_sequence)
            all_route_sequence.append(route_trips)

        return all_route_sequence


class GermanyMap(QtWidgets.QGraphicsView):
    current_trainstation = QtCore.Signal(str)
    trainstationClicked = QtCore.Signal(str)

    def __init__(self):
        """
        Initializes the GermanyMap instance.

        This method sets up the graphics view, including setting the minimum size, drag mode,
        mouse tracking, initial zoom level, and various attributes related to the appearance
        and interaction with the view (pen colors, background color, animation, etc.). It
        also sets up an animation for the zoom level with a specific duration and easing curve.
        """
        super().__init__()
        self.setMinimumSize(300, 360)
        self.setDragMode(QtWidgets.QGraphicsView.ScrollHandDrag)
        self._zoom_level = 1
        self.setMouseTracking(True)
        self.previous_item = None
        self.dragged = False
        self.grey_pen = QtGui.QPen("grey")
        self.grey_pen.setWidthF(0.5)
        self.red_pen = QtGui.QPen("red")
        self.red_pen.setWidthF(1)
        self.clicked_item = None
        self.setBackgroundBrush(QtGui.QColor('white'))
        self.zoom_animation = QtCore.QPropertyAnimation(self, b"zoom_level")
        self.zoom_animation.setEasingCurve(QtCore.QEasingCurve.OutCubic)
        self.zoom_animation.setDuration(250)

    def resizeEvent(self, event):
        """
        Override the resizeEvent function to update the aspect ratio of the scene.

        Parameters:
        event (QEvent): The event parameters passed by the Qt framework. This includes
                        information like the old and new size of the widget.
        """
        self.update_aspect_ratio()

    def update_aspect_ratio(self):
        """
        Updates the aspect ratio of the scene in accordance with the current window size.

        This method calculates the scales of width and height based on the size of the scene and
        the widget. It uses the minimum of these scales to transform the scene's aspect ratio.
        The transformation also considers the current zoom level of the scene.

        Returns:
        None: The function directly modifies the object's state and does not return a value.
        """
        scene_size = self.sceneRect()
        width_scale = self.width() / scene_size.width()
        height_scale = self.height() / scene_size.height()

        min_scale = min(width_scale, height_scale)

        self.setTransform(QtGui.QTransform.fromScale(min_scale * self._zoom_level,
                                                     min_scale * self._zoom_level))

    @QtCore.Property(float)
    def zoom_level(self):
        """
        Gets the current zoom level of the scene.
        This is a property decorator method that provides access to the _zoom_level attribute of the class instance.

        Returns:
        float: The current zoom level of the scene.
        """
        return self._zoom_level

    @zoom_level.setter
    def zoom_level(self, value):
        """
        Sets the zoom level of the scene to the provided value.

        This is a property decorator method that allows setting the _zoom_level attribute of the class instance.
        After setting the zoom level, it calls the update_aspect_ratio() method to adjust the scene's aspect ratio
        according to the new zoom level.

        Returns:
        None: The function directly modifies the object's state and does not return a value.
        """
        self._zoom_level = value
        self.update_aspect_ratio()

    def wheelEvent(self, event):
        """
        Handles the wheel event to zoom in or out of the scene.

        This method is called when the user scrolls the mouse wheel while the scene is focused.
        It zooms in when the wheel is scrolled up and zooms out when the wheel is scrolled down.
        The zoom level is constrained between a minimum and maximum value.

        Returns:
        None: The function directly modifies the object's state and does not return a value.
        """
        zoom_in_factor = 1.25
        zoom_out_factor = 1 / zoom_in_factor

        min_zoom_level = 1
        max_zoom_level = 10

        if event.angleDelta().y() > 0:
            new_zoom_level = self._zoom_level * zoom_in_factor
            if new_zoom_level > max_zoom_level:
                error = 'Maximum level of zoom reached'
                print(error)
                return
        else:
            new_zoom_level = self._zoom_level * zoom_out_factor
            if new_zoom_level < min_zoom_level:
                error = 'Minimum level of zoom reached'
                print(error)
                return

        self.zoom_animation.stop()
        self.zoom_animation.setStartValue(self._zoom_level)
        self.zoom_animation.setEndValue(new_zoom_level)
        self.zoom_animation.start()

    def mouseReleaseEvent(self, event):
        """
        Handles the mouse release event on the scene.

        This method is called when the user releases the mouse button on the scene.
        If the mouse has not been dragged and the clicked item is a train station, it highlights the station
        and emits the 'trainstationClicked' signal with the station's name. If the clicked item is not a
        train station, it emits the 'trainstationClicked' signal with the message 'No station here'.

        Returns:
        None: The function directly modifies the object's state and does not return a value.
        """
        self.setCursor(QtCore.Qt.ArrowCursor)
        if not self.dragged:
            item = self.itemAt(event.position().toPoint())
            if item is not None and item.data(0) == 'train_station':
                if self.clicked_item is not None:
                    self.clicked_item.setPen(self.grey_pen)
                    self.clicked_item.setBrush(QtGui.QBrush('black'))
                self.clicked_item = item
                item.setPen(self.red_pen)
                item.setBrush(QtGui.QBrush('red'))
                self.trainstationClicked.emit(item.name)
                self.highlight_connected_routes(item.id)
            else:
                self.trainstationClicked.emit('No station here')
        self.dragged = False
        super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):
        """
        Handles the mouse move event on the scene.

        This method is called when the user moves the mouse on the scene. If the left mouse button is not
        pressed and the mouse is moved over a train station item (not the previously clicked item), it
        highlights the station and emits the 'current_trainstation' signal with the station's name.

        Returns:
        None: The function directly modifies the object's state and does not return a value.
        """
        if event.buttons() & QtCore.Qt.LeftButton:
            self.dragged = True
            self.setCursor(QtCore.Qt.PointingHandCursor)
        else:
            self.setCursor(QtCore.Qt.ArrowCursor)

        if not event.buttons() & QtCore.Qt.LeftButton:
            item = self.itemAt(event.position().toPoint())
            if self.previous_item is not None and self.previous_item != self.clicked_item:
                self.previous_item.setPen(self.grey_pen)
                self.previous_item.setBrush(QtGui.QBrush('black'))
            if item is not None and item.data(0) == 'train_station' and item != self.clicked_item:
                item.setPen(self.red_pen)
                item.setBrush(QtGui.QBrush('red'))
                self.previous_item = item
                self.current_trainstation.emit(item.name)
        super().mouseMoveEvent(event)

    def highlight_connected_routes(self, station_id):
        """
        Highlights the routes that are connected to a given station.

        This function receives a station ID and iterates over all routes
        to identify and highlight the ones that start or end at the given station.
        Routes that do not meet this condition are drawn with a default color.

        Note
        This function relies on the parent's 'route_stops' and 'route_items' attributes.

        Returns:
        None: The function directly modifies the object's state and does not return a value.
        """
        for idx, route in enumerate(self.parent().parent().route_stops):
            start_station_id, _ = route[0]
            end_station_id, _ = route[-1]
            if start_station_id == station_id or end_station_id == station_id:
                self.parent().parent().route_items[idx].setPen(self.red_pen)
            else:
                self.parent().parent().route_items[idx].setPen(self.grey_pen)


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        """
        Initializes the MainWindow instance.

        This method sets up the main window for the application with a specific size,
        loads necessary data, and sets up the map of Germany and a timetable model.
        It also sets up the graphics scene and the connections between the map and
        the status bar, timetable, and labels.
        """
        super().__init__()
        self.resize(1500, 800)
        self.stop_times, self.stops, self.trips = self.load_data()
        self.total_list = self.get_total_list()
        self.route_items = []
        self.route_stops = self.get_routes_coordinates()

        self.station_radius = 2
        self.gray_pen = QtGui.QPen("grey")
        self.gray_pen.setWidthF(0.5)

        scene = QtWidgets.QGraphicsScene()
        self.draw_routes(scene)
        self.draw_trainstations(scene)

        self.status_bar = self.statusBar()

        germany_map = GermanyMap()
        germany_map.setScene(scene)
        germany_map.setRenderHint(QtGui.QPainter.Antialiasing)
        germany_map.current_trainstation.connect(self.status_bar.showMessage)

        self.table_view = QtWidgets.QTableView()
        self.table_model = TimetableModel()
        self.table_view.setModel(self.table_model)
        germany_map.trainstationClicked.connect(self.handle_trainstation_clicked)

        layout = QtWidgets.QHBoxLayout()
        layout.addWidget(germany_map)

        trainstation_label = QtWidgets.QLabel('Germany')
        trainstation_label.setAlignment(QtCore.Qt.AlignCenter)
        germany_map.trainstationClicked.connect(trainstation_label.setText)

        vlayout = QtWidgets.QVBoxLayout()
        vlayout.addWidget(trainstation_label)
        vlayout.addWidget(self.table_view)
        layout.addLayout(vlayout)

        window_content = QtWidgets.QWidget()
        window_content.setLayout(layout)
        self.setCentralWidget(window_content)

    @QtCore.Slot(str)
    def handle_trainstation_clicked(self, name):
        """
        Handles the event of a train station being clicked.

        This slot method is connected to the 'trainstationClicked' signal of the GermanyMap object.
        When a train station is clicked, it updates the timetable model to display data related
        to the clicked train station and adjusts the column widths in the table view.

        Parameters:
        name (str): The name of the clicked train station.

        Returns:
        None: The function directly modifies the object's state and does not return a value.
        """
        self.table_model.display_trainstation(name)
        self.table_view.setColumnWidth(0, 100)
        self.table_view.setColumnWidth(4, 200)

    def draw_routes(self, scene):
        """
        Draws the routes on the given scene.

        This function takes a scene as an argument and iterates over each route
        defined in the 'route_stops' attribute of the object. It then generates
        a path for each route and draws it on the scene.

        Returns:
        None: The function directly modifies the scene and does not return a value.
        """
        scale_factor = 60

        # Display routes and save train stations
        for idx, route in enumerate(self.route_stops):
            routepath = QtGui.QPainterPath()
            scaled_stops = []

            for stop_id, stop in route:
                lat, lon = stop
                x, y = (lon) * scale_factor*0.6, -(lat) * scale_factor
                scaled_stops.append((x, y))

            routepath.moveTo(*scaled_stops[0])

            for stop in scaled_stops[1:]:
                routepath.lineTo(*stop)

            route_item = QtWidgets.QGraphicsPathItem()
            route_item.setPath(routepath)
            route_item.setPen(self.gray_pen)
            scene.addItem(route_item)
            self.route_items.append(route_item)

    def create_station(self, stop, stop_id, pen, brush):
        """
        Helper function to create and configure a station.
        """
        station = QtWidgets.QGraphicsEllipseItem(*stop, self.station_radius * 2,
                                                        self.station_radius * 2)
        station.setPen(pen)
        station.setBrush(brush)
        station.setData(0, 'train_station')
        station.id = stop_id
        station.name = self.total_list.stop_name[self.total_list.stop_id ==
                                                 stop_id].iloc[0]
        return station

    def draw_trainstations(self, scene):
        """
        Draws the train stations on the provided scene.

        This function takes a scene as an argument and iterates over each route
        defined in the 'route_stops' attribute of the object. It then creates
        start and end station points for each route and adds them to the scene.

        Returns:
        None: The function directly modifies the scene and does not return a value.
        """
        scale_factor = 60

        # Display train stations
        for idx, route in enumerate(self.route_stops):
            scaled_stops = []
            stop_ids = []

            for stop_id, stop in route:
                lat, lon = stop
                x, y = (lon) * scale_factor * 0.6, -(lat) * scale_factor
                scaled_stops.append((x, y))
                stop_ids.append(stop_id)

            start_station = self.create_station(scaled_stops[0], stop_ids[0],
                                                self.gray_pen, QtGui.QBrush("black"))
            end_station = self.create_station(scaled_stops[-1], stop_ids[-1],
                                              self.gray_pen, QtGui.QBrush("black"))

            scene.addItem(start_station)
            scene.addItem(end_station)

    def get_routes_coordinates(self):
        """
        Retrieves the coordinates of all routes.

        This function groups the total_list attribute by 'route_id', selects the
        first 'trip_id' for each route, and sorts the data by 'stop_sequence'.
        It then iterates over each route and constructs a list of tuples containing
        the 'stop_id' and its corresponding latitude and longitude coordinates.
        These lists are appended to the 'all_route_stops' list.

        Returns:
        list
            A list of lists, where each list contains tuples of 'stop_id' and
            its corresponding latitude and longitude coordinates for each route.
        """
        unique_trip_ids = self.total_list.groupby('route_id')['trip_id'].first()
        self.total_list = self.total_list[self.total_list['trip_id'].isin(unique_trip_ids)]
        self.total_list = self.total_list.sort_values('stop_sequence')

        route_grouped = self.total_list.groupby(['route_id'])
        all_route_stops = []
        for _, group in route_grouped:
            route_coordinates = list(
                zip(group['stop_id'], zip(group['stop_lat'], group['stop_lon'])))
            all_route_stops.append(route_coordinates)

        return all_route_stops

    def get_total_list(self):
        """
        Merges the stop_times, stops, and trips dataframes into a single dataframe.

        Returns:
            DataFrame: The merged dataframe containing stop times, stops, and trips information.
        """
        self.big_list = pd.merge(self.stop_times, self.stops)
        self.total_list = pd.merge(self.big_list, self.trips)

        return self.total_list

    def load_data(self):
        """
        Loads the stop_times, stops, and trips data from data directory.

        Returns:
            Tuple[DataFrame, DataFrame, DataFrame]: A tuple containing three dataframes for stop_times, stops, and trips respectively.
        """
        stop_times = pd.read_csv("data/stop_times.txt")
        stops = pd.read_csv("data/stops.txt")
        trips = pd.read_csv("data/trips.txt")

        return stop_times, stops, trips


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())