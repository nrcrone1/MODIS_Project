# ADVANCED ENVIRONMENTAL DATA SCIENCE PROJECT - UPDATED FINAL PROJECT SCRIPT
# updated on 12/4/2026
import numpy as np
import scipy.io
import geopandas as gpd
import matplotlib.pyplot as plt

from pathlib import Path
from matplotlib.patches import Polygon
from pyproj import Geod
from pyproj import Transformer
from shapely import contains_xy

data_dir = Path(__file__).resolve().parent.parent / 'Data'

#%% STUDY SITE 
latlim = [17, 32]
lonlim = [-85.5, -70.5]
gshhs_path = data_dir / 'GSHHS_shp' / 'f' / 'GSHHS_f_L1.shp'
S = gpd.read_file(gshhs_path, bbox=(lonlim[0], latlim[0], lonlim[1], latlim[1]))

fig, ax = plt.subplots(figsize=(7, 7))
#plot coastlines
h = S.plot(ax=ax, facecolor=[0.85, 0.85, 0.85], edgecolor=[0.6, 0.6, 0.6])

ax.set_xlim(lonlim)
ax.set_ylim(latlim)
ax.set_xlabel('Longitude', fontweight='bold', color='k')
ax.set_ylabel('Latitude', fontweight='bold', color='k')

ax.tick_params(
    axis='both',
    direction='in',
    length=6,
    width=1.2,
    colors='k',
    labelsize=12
)

for label in ax.get_xticklabels() + ax.get_yticklabels():
    label.set_fontweight('bold')

for spine in ax.spines.values():
    spine.set_linewidth(1.2)
    spine.set_color('k')

ax.set_axisbelow(False)
ax.set_frame_on(True)

plt.show()

#%% STORM TRACKS FROM 2002 TO 2020 WITHIN 100KM OF CAICOS 
storm_mat = scipy.io.loadmat(
    data_dir / 'ibtracs_storms_2002_to_2020.mat',
    simplify_cells=True
)

storm_data = storm_mat['storm_data']

latlim = [20.5, 23.0]
lonlim = [-73.5, -70.0]
gshhs_path = data_dir / 'GSHHS_shp' / 'f' / 'GSHHS_f_L1.shp'
S = gpd.read_file(gshhs_path, bbox=(lonlim[0], latlim[0], lonlim[1], latlim[1]))

target_names = ['MARIA', 'IRMA', 'IRENE', 'IKE', 'HANNA', 'FRANCES']
target_years = [2017, 2017, 2011, 2008, 2008, 2004]
colors = np.array([
    [1.00, 0.00, 0.00],  # Red
    [1.00, 0.75, 0.80],  # Pink
    [1.00, 0.65, 0.00],  # Orange
    [0.50, 0.00, 0.50],  # Purple
    [1.00, 1.00, 0.00],  # Yellow
    [0.50, 0.00, 0.50]   # Purple
])

fig, ax = plt.subplots()
#plot coastlines
h = S.plot(ax=ax, facecolor=[0.85, 0.85, 0.85], edgecolor=[0.6, 0.6, 0.6])

if isinstance(storm_data, dict):
    storm_data = [storm_data]
else:
    storm_data = np.atleast_1d(storm_data)

def get_field(storm, field):
    if isinstance(storm, dict):
        return storm[field]
    return getattr(storm, field)

for s in range(len(target_names)):
    # Find matching storm
    idx = [
        j for j, storm in enumerate(storm_data)
        if str(get_field(storm, 'name')).strip() == target_names[s]
        and int(get_field(storm, 'year')) == target_years[s]
    ]

    # Skip if no matching storm
    if len(idx) == 0:
        print(f"Warning: Storm {target_names[s]} ({target_years[s]}) not found")
        continue

    # Extract coordinates
    storm_lat = np.asarray(get_field(storm_data[idx[0]], 'lat')).flatten()
    storm_lon = np.asarray(get_field(storm_data[idx[0]], 'lon')).flatten()

    # Plot storm track
    ax.plot(storm_lon, storm_lat, color=colors[s, :], linewidth=1.5, zorder=3)

    # Calculate direction
    dx = np.diff(storm_lon)
    dy = np.diff(storm_lat)
    theta = np.arctan2(dy, dx)
    L = 0.04

    for i in range(len(theta)):
        x_tri = L * np.array([1, -0.5, -0.5])
        y_tri = L * np.array([0, np.sqrt(3)/2, -np.sqrt(3)/2])

        R = np.array([
            [np.cos(theta[i]), -np.sin(theta[i])],
            [np.sin(theta[i]),  np.cos(theta[i])]
        ])

        coords = R @ np.array([x_tri, y_tri])

        #plot triangles
        triangle = np.column_stack((
            storm_lon[i] + coords[0, :],
            storm_lat[i] + coords[1, :]
        ))

        ax.add_patch(Polygon(
            triangle,
            closed=True,
            facecolor=colors[s, :],
            edgecolor='none',
            zorder=3
        ))

center_lat = 21.72
center_lon = -71.81
radius_km = 100

# Generate bearings around the circle
azimuth = np.arange(0, 361, 1)

# Calculate circle coordinates
geod = Geod(ellps='WGS84')
circle_lon, circle_lat, _ = geod.fwd(
    np.full(len(azimuth), center_lon),
    np.full(len(azimuth), center_lat),
    azimuth,
    np.full(len(azimuth), radius_km * 1000)
)

#plot star on blue hole location
ax.plot(center_lon, center_lat, 'k*',
        markersize=10, linewidth=1.5, zorder=4)

#plot circle
ax.fill(
    circle_lon, circle_lat,
    color=[0.8, 0.8, 0.8],
    alpha=0.25,
    edgecolor='none',
    zorder=2
)

#formatting
ax.set_xlim([-73.5, -70])
ax.set_ylim([20.5, 23])
ax.set_xlabel('Longitude', fontweight='bold', color='k')
ax.set_ylabel('Latitude', fontweight='bold', color='k')

ax.tick_params(
    axis='both',
    direction='in',
    length=6,
    width=1.2,
    colors='k',
    labelsize=12
)

for label in ax.get_xticklabels() + ax.get_yticklabels():
    label.set_fontweight('bold')

for spine in ax.spines.values():
    spine.set_linewidth(1.2)
    spine.set_color('k')

#formatting
ax.set_frame_on(True)
ax.set_axisbelow(False)

plt.show()


#%% INDIVIDUAL STORM TRACKS
storm_mat = scipy.io.loadmat(
    data_dir / 'ibtracs_storms_2002_to_2020.mat',
    simplify_cells=True
)

storm_data = storm_mat['storm_data']

latlim = [20.5, 23.0]
lonlim = [-73.5, -70.0]
gshhs_path = data_dir / 'GSHHS_shp' / 'f' / 'GSHHS_f_L1.shp'
S = gpd.read_file(gshhs_path, bbox=(lonlim[0], latlim[0], lonlim[1], latlim[1]))

target_names = ['MARIA', 'IRMA', 'IRENE', 'IKE', 'HANNA', 'FRANCES']
target_years = [2017, 2017, 2011, 2008, 2008, 2004]
colors = np.array([
    [1.00, 0.00, 0.00],  # Red
    [1.00, 0.75, 0.80],  # Pink
    [1.00, 0.65, 0.00],  # Orange
    [0.50, 0.00, 0.50],  # Purple
    [1.00, 1.00, 0.00],  # Yellow
    [0.50, 0.00, 0.50]   # Purple
])

if isinstance(storm_data, dict):
    storm_data = [storm_data]
else:
    storm_data = np.atleast_1d(storm_data)

def get_field(storm, field):
    if isinstance(storm, dict):
        return storm[field]
    return getattr(storm, field)

for s in range(len(target_names)):
    # Find matching storm
    idx = [
        j for j, storm in enumerate(storm_data)
        if str(get_field(storm, 'name')).strip() == target_names[s]
        and int(get_field(storm, 'year')) == target_years[s]
    ]

    # Skip if no matching storm
    if len(idx) == 0:
        print(f"Warning: Storm {target_names[s]} ({target_years[s]}) not found")
        continue

    # Extract coordinates
    storm_lat = np.asarray(get_field(storm_data[idx[0]], 'lat')).flatten()
    storm_lon = np.asarray(get_field(storm_data[idx[0]], 'lon')).flatten()
    
    fig, ax = plt.subplots()
    #plot coastlines
    h = S.plot(ax=ax, facecolor=[0.85, 0.85, 0.85], edgecolor=[0.6, 0.6, 0.6])

    # Plot storm track
    ax.plot(storm_lon, storm_lat, color=colors[s, :], linewidth=1.5, zorder=3)

    # Calculate direction
    dx = np.diff(storm_lon)
    dy = np.diff(storm_lat)
    theta = np.arctan2(dy, dx)
    L = 0.04

    for i in range(len(theta)):
        x_tri = L * np.array([1, -0.5, -0.5])
        y_tri = L * np.array([0, np.sqrt(3)/2, -np.sqrt(3)/2])

        R = np.array([
            [np.cos(theta[i]), -np.sin(theta[i])],
            [np.sin(theta[i]),  np.cos(theta[i])]
        ])

        coords = R @ np.array([x_tri, y_tri])

        #plot triangles
        triangle = np.column_stack((
            storm_lon[i] + coords[0, :],
            storm_lat[i] + coords[1, :]
        ))

        ax.add_patch(Polygon(
            triangle,
            closed=True,
            facecolor=colors[s, :],
            edgecolor='none',
            zorder=3
        ))

    center_lat = 21.72
    center_lon = -71.81
    radius_km = 100
    
    # Generate bearings around the circle
    azimuth = np.arange(0, 361, 1)
    
    # Calculate circle coordinates
    geod = Geod(ellps='WGS84')
    circle_lon, circle_lat, _ = geod.fwd(
        np.full(len(azimuth), center_lon),
        np.full(len(azimuth), center_lat),
        azimuth,
        np.full(len(azimuth), radius_km * 1000)
    )
    
    #plot star on blue hole location
    ax.plot(center_lon, center_lat, 'k*',
            markersize=10, linewidth=1.5, zorder=4)
    
    #plot circle
    ax.fill(
        circle_lon, circle_lat,
        color=[0.8, 0.8, 0.8],
        alpha=0.25,
        edgecolor='none',
        zorder=2
    )
    
    #formatting
    ax.set_xlim([-73.5, -70])
    ax.set_ylim([20.5, 23])
    ax.set_xlabel('Longitude', fontweight='bold', color='k')
    ax.set_ylabel('Latitude', fontweight='bold', color='k')
    
    ax.tick_params(
        axis='both',
        direction='in',
        length=6,
        width=1.2,
        colors='k',
        labelsize=12
    )
    
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontweight('bold')
    
    for spine in ax.spines.values():
        spine.set_linewidth(1.2)
        spine.set_color('k')
    
    #formatting
    ax.set_frame_on(True)
    ax.set_axisbelow(False)
    
    plt.show()

#%% ALL NORTH TRACKS
storm_mat = scipy.io.loadmat(
    data_dir / 'ibtracs_storms_2002_to_2020.mat',
    simplify_cells=True
)

storm_data = storm_mat['storm_data']

latlim = [20.5, 23.0]
lonlim = [-73.5, -70.0]
gshhs_path = data_dir / 'GSHHS_shp' / 'f' / 'GSHHS_f_L1.shp'
S = gpd.read_file(gshhs_path, bbox=(lonlim[0], latlim[0], lonlim[1], latlim[1]))

target_names = ['MARIA', 'FRANCES']
target_years = [2017, 2004]
colors = np.array([
    [1.00, 0.00, 0.00],  # Red
    [0.50, 0.00, 0.50]   # Purple
])

fig, ax = plt.subplots()
#plot coastlines
h = S.plot(ax=ax, facecolor=[0.85, 0.85, 0.85], edgecolor=[0.6, 0.6, 0.6])

if isinstance(storm_data, dict):
    storm_data = [storm_data]
else:
    storm_data = np.atleast_1d(storm_data)

def get_field(storm, field):
    if isinstance(storm, dict):
        return storm[field]
    return getattr(storm, field)

for s in range(len(target_names)):
    # Find matching storm
    idx = [
        j for j, storm in enumerate(storm_data)
        if str(get_field(storm, 'name')).strip() == target_names[s]
        and int(get_field(storm, 'year')) == target_years[s]
    ]

    # Skip if no matching storm
    if len(idx) == 0:
        print(f"Warning: Storm {target_names[s]} ({target_years[s]}) not found")
        continue

    # Extract coordinates
    storm_lat = np.asarray(get_field(storm_data[idx[0]], 'lat')).flatten()
    storm_lon = np.asarray(get_field(storm_data[idx[0]], 'lon')).flatten()

    # Plot storm track
    ax.plot(storm_lon, storm_lat, color=colors[s, :], linewidth=1.5, zorder=3)

    # Calculate direction
    dx = np.diff(storm_lon)
    dy = np.diff(storm_lat)
    theta = np.arctan2(dy, dx)
    L = 0.04

    for i in range(len(theta)):
        x_tri = L * np.array([1, -0.5, -0.5])
        y_tri = L * np.array([0, np.sqrt(3)/2, -np.sqrt(3)/2])

        R = np.array([
            [np.cos(theta[i]), -np.sin(theta[i])],
            [np.sin(theta[i]),  np.cos(theta[i])]
        ])

        coords = R @ np.array([x_tri, y_tri])

        #plot triangles
        triangle = np.column_stack((
            storm_lon[i] + coords[0, :],
            storm_lat[i] + coords[1, :]
        ))

        ax.add_patch(Polygon(
            triangle,
            closed=True,
            facecolor=colors[s, :],
            edgecolor='none',
            zorder=3
        ))

center_lat = 21.72
center_lon = -71.81
radius_km = 100

# Generate bearings around the circle
azimuth = np.arange(0, 361, 1)

# Calculate circle coordinates
geod = Geod(ellps='WGS84')
circle_lon, circle_lat, _ = geod.fwd(
    np.full(len(azimuth), center_lon),
    np.full(len(azimuth), center_lat),
    azimuth,
    np.full(len(azimuth), radius_km * 1000)
)

#plot star on blue hole location
ax.plot(center_lon, center_lat, 'k*',
        markersize=10, linewidth=1.5, zorder=4)

#plot circle
ax.fill(
    circle_lon, circle_lat,
    color=[0.8, 0.8, 0.8],
    alpha=0.25,
    edgecolor='none',
    zorder=2
)

#formatting
ax.set_xlim([-73.5, -70])
ax.set_ylim([20.5, 23])
ax.set_xlabel('Longitude', fontweight='bold', color='k')
ax.set_ylabel('Latitude', fontweight='bold', color='k')

ax.tick_params(
    axis='both',
    direction='in',
    length=6,
    width=1.2,
    colors='k',
    labelsize=12
)

for label in ax.get_xticklabels() + ax.get_yticklabels():
    label.set_fontweight('bold')

for spine in ax.spines.values():
    spine.set_linewidth(1.2)
    spine.set_color('k')

#formatting
ax.set_frame_on(True)
ax.set_axisbelow(False)

plt.show()


#%% ALL SOUTH TRACKS
storm_mat = scipy.io.loadmat(
    data_dir / 'ibtracs_storms_2002_to_2020.mat',
    simplify_cells=True
)

storm_data = storm_mat['storm_data']

latlim = [20.5, 23.0]
lonlim = [-73.5, -70.0]
gshhs_path = data_dir / 'GSHHS_shp' / 'f' / 'GSHHS_f_L1.shp'
S = gpd.read_file(gshhs_path, bbox=(lonlim[0], latlim[0], lonlim[1], latlim[1]))

target_names = ['IRMA', 'IRENE', 'IKE']
target_years = [2017, 2011, 2008]
colors = np.array([
    [1.00, 0.75, 0.80],  # Pink
    [1.00, 0.65, 0.00],  # Orange
    [0.50, 0.00, 0.50],  # Purple
])

fig, ax = plt.subplots()
#plot coastlines
h = S.plot(ax=ax, facecolor=[0.85, 0.85, 0.85], edgecolor=[0.6, 0.6, 0.6])

if isinstance(storm_data, dict):
    storm_data = [storm_data]
else:
    storm_data = np.atleast_1d(storm_data)

def get_field(storm, field):
    if isinstance(storm, dict):
        return storm[field]
    return getattr(storm, field)

for s in range(len(target_names)):
    # Find matching storm
    idx = [
        j for j, storm in enumerate(storm_data)
        if str(get_field(storm, 'name')).strip() == target_names[s]
        and int(get_field(storm, 'year')) == target_years[s]
    ]

    # Skip if no matching storm
    if len(idx) == 0:
        print(f"Warning: Storm {target_names[s]} ({target_years[s]}) not found")
        continue

    # Extract coordinates
    storm_lat = np.asarray(get_field(storm_data[idx[0]], 'lat')).flatten()
    storm_lon = np.asarray(get_field(storm_data[idx[0]], 'lon')).flatten()

    # Plot storm track
    ax.plot(storm_lon, storm_lat, color=colors[s, :], linewidth=1.5, zorder=3)

    # Calculate direction
    dx = np.diff(storm_lon)
    dy = np.diff(storm_lat)
    theta = np.arctan2(dy, dx)
    L = 0.04

    for i in range(len(theta)):
        x_tri = L * np.array([1, -0.5, -0.5])
        y_tri = L * np.array([0, np.sqrt(3)/2, -np.sqrt(3)/2])

        R = np.array([
            [np.cos(theta[i]), -np.sin(theta[i])],
            [np.sin(theta[i]),  np.cos(theta[i])]
        ])

        coords = R @ np.array([x_tri, y_tri])

        #plot triangles
        triangle = np.column_stack((
            storm_lon[i] + coords[0, :],
            storm_lat[i] + coords[1, :]
        ))

        ax.add_patch(Polygon(
            triangle,
            closed=True,
            facecolor=colors[s, :],
            edgecolor='none',
            zorder=3
        ))

center_lat = 21.72
center_lon = -71.81
radius_km = 100

# Generate bearings around the circle
azimuth = np.arange(0, 361, 1)

# Calculate circle coordinates
geod = Geod(ellps='WGS84')
circle_lon, circle_lat, _ = geod.fwd(
    np.full(len(azimuth), center_lon),
    np.full(len(azimuth), center_lat),
    azimuth,
    np.full(len(azimuth), radius_km * 1000)
)

#plot star on blue hole location
ax.plot(center_lon, center_lat, 'k*',
        markersize=10, linewidth=1.5, zorder=4)

#plot circle
ax.fill(
    circle_lon, circle_lat,
    color=[0.8, 0.8, 0.8],
    alpha=0.25,
    edgecolor='none',
    zorder=2
)

#formatting
ax.set_xlim([-73.5, -70])
ax.set_ylim([20.5, 23])
ax.set_xlabel('Longitude', fontweight='bold', color='k')
ax.set_ylabel('Latitude', fontweight='bold', color='k')

ax.tick_params(
    axis='both',
    direction='in',
    length=6,
    width=1.2,
    colors='k',
    labelsize=12
)

for label in ax.get_xticklabels() + ax.get_yticklabels():
    label.set_fontweight('bold')

for spine in ax.spines.values():
    spine.set_linewidth(1.2)
    spine.set_color('k')

#formatting
ax.set_frame_on(True)
ax.set_axisbelow(False)

plt.show()


#%% DISTANCE VS WIND SPEED FIGURE 
distance_black = np.array([
    -93.4, -94.0, -94.6, -65.0, -41.6,
    -18.6, -45.7, -41.6, 72.6, 77.6,
    -79.8, -59.0, -50.5, -41.0, -19.6,
    28.4, 71.6, 87.7, 0
])

wind_black = np.array([
    59.2, 56.6, 51.1, 62.2, 70.4,
    66.8, 54.2, 53.4, 58.8, 45.0,
    43.8, 46.2, 46.1, 43.8, 38.6,
    36.1, 36.1, 41.4, 25.7
])

distance_red = np.array([
    15.1, 67.8, 18.6, 6.9,
    33.4, 44.8, 11.0, 4.7
])

wind_red = np.array([
    69.5, 71.6, 56.6, 47.6,
    47.0, 49.5, 41.1, 30.9
])

fig, ax = plt.subplots()

# Scatter plots
ax.scatter(wind_black, distance_black, s=45, color='k')
ax.scatter(wind_red, distance_red, s=45, color='r')

# Red line
x = np.array([25, 75])
y = ((44.8 - 0) / (49.5 - 25)) * (x - 25)
ax.plot(x, y, color='r', linewidth=1.5)

# Vertical dashed lines
ax.axvline(33, linestyle='--', color=[1.00, 1.00, 0.00], linewidth=2)  # Yellow - Cat 1
ax.axvline(43, linestyle='--', color=[1.00, 0.65, 0.00], linewidth=2)  # Orange - Cat 2
ax.axvline(50, linestyle='--', color=[1.00, 0.00, 0.00], linewidth=2)  # Red - Cat 3
ax.axvline(58, linestyle='--', color=[0.50, 0.00, 0.50], linewidth=2)  # Purple - Cat 4
ax.axvline(70, linestyle='--', color=[1.00, 0.75, 0.80], linewidth=2)  # Pink - Cat 5

# Horizontal dashed line
ax.axhline(0, linestyle='--', color='k', linewidth=2)

# Formatting
ax.set_xlim([25, 75])
ax.set_ylim([-100, 100])
ax.set_xticks(np.arange(30, 71, 5))
ax.set_yticks(np.arange(-100, 101, 20))

# Reverse y-axis
ax.invert_yaxis()

# Absolute values for y-axis tick labels
ax.set_yticklabels([str(abs(int(tick))) for tick in ax.get_yticks()])

ax.tick_params(
    axis='both',
    direction='in',
    length=6,
    width=1.2,
    colors='k',
    labelsize=10
)

for label in ax.get_xticklabels() + ax.get_yticklabels():
    label.set_fontweight('bold')

for spine in ax.spines.values():
    spine.set_linewidth(1.2)
    spine.set_color('k')
    
ax.set_xlabel(
    'Max Sustained Winds (m/s)',
    color='k',
    fontweight='bold',
    fontsize=10
)

ax.set_ylabel(
    'Distance from Caicos Blue Hole (km)',
    color='k',
    fontweight='bold',
    fontsize=10
)

ax.set_frame_on(True)

plt.show()



#%% DISTANCE VS WIND SPEED FIGURE WITH MODIS THRESHOLD
distance_black = np.array([
    -93.4, -94.0, -94.6, -65.0, -41.6,
    -18.6, -45.7, -41.6, 72.6, 77.6,
    -79.8, -59.0, -50.5, -41.0, -19.6,
    28.4, 71.6, 87.7, 0
])

wind_black = np.array([
    59.2, 56.6, 51.1, 62.2, 70.4,
    66.8, 54.2, 53.4, 58.8, 45.0,
    43.8, 46.2, 46.1, 43.8, 38.6,
    36.1, 36.1, 41.4, 25.7
])

distance_red = np.array([
    15.1, 67.8, 18.6, 6.9,
    33.4, 44.8, 11.0, 4.7
])

wind_red = np.array([
    69.5, 71.6, 56.6, 47.6,
    47.0, 49.5, 41.1, 30.9
])

fig, ax = plt.subplots()

# Blue points
blue_idx = np.zeros(len(wind_black), dtype=bool)
blue_idx[[8, 9, 15, 18]] = True

ax.scatter(
    wind_black[~blue_idx],
    distance_black[~blue_idx],
    s=45,
    color='k'
)

ax.scatter(
    wind_black[blue_idx],
    distance_black[blue_idx],
    s=45,
    color='b'
)

# Red points
ax.scatter(wind_red, distance_red, s=45, color='r')

# Red line
x = np.array([25, 75])
y = ((44.8 - 0) / (49.5 - 25)) * (x - 25)
ax.plot(x, y, color='r', linewidth=1.5)

# Blue line
x = np.array([25, 75])
y = ((77.6 - 0) / (45 - 25)) * (x - 25)
ax.plot(x, y, color='b', linewidth=1.5)

# Vertical dashed lines
ax.axvline(33, linestyle='--', color=[1.00, 1.00, 0.00], linewidth=2)  # Yellow - Cat 1
ax.axvline(43, linestyle='--', color=[1.00, 0.65, 0.00], linewidth=2)  # Orange - Cat 2
ax.axvline(50, linestyle='--', color=[1.00, 0.00, 0.00], linewidth=2)  # Red - Cat 3
ax.axvline(58, linestyle='--', color=[0.50, 0.00, 0.50], linewidth=2)  # Purple - Cat 4
ax.axvline(70, linestyle='--', color=[1.00, 0.75, 0.80], linewidth=2)  # Pink - Cat 5

# Horizontal dashed line
ax.axhline(0, linestyle='--', color='k', linewidth=2)

# Formatting
ax.set_xlim([25, 75])
ax.set_ylim([-100, 100])
ax.set_xticks(np.arange(30, 71, 5))
ax.set_yticks(np.arange(-100, 101, 20))

# Reverse y-axis
ax.invert_yaxis()

# Absolute values for y-axis tick labels
ax.set_yticklabels([str(abs(int(tick))) for tick in ax.get_yticks()])

ax.tick_params(
    axis='both',
    direction='in',
    length=6,
    width=1.2,
    colors='k',
    labelsize=12
)

for label in ax.get_xticklabels() + ax.get_yticklabels():
    label.set_fontweight('bold')

for spine in ax.spines.values():
    spine.set_linewidth(1.2)
    spine.set_color('k')

ax.set_xlabel(
    'Max Sustained Winds (m/s)',
    color='k',
    fontweight='bold',
    fontsize=14
)

ax.set_ylabel(
    'Distance from Caicos Blue Hole (km)',
    color='k',
    fontweight='bold',
    fontsize=14
)

ax.set_frame_on(True)

plt.show()




#%% LOAD 2004 DATA FOR MAP PROJECTION
filepath = data_dir / 'Caicos_Rrs667_2004_ASO.mat'
mat_data = scipy.io.loadmat(filepath, simplify_cells=True)

lon = np.asarray(mat_data['lon']).squeeze()
lat = np.asarray(mat_data['lat']).squeeze()


#%% LOAD OFFSHORE SEGMENTS 
#only have to do this once
gpkg = data_dir / 'Caicos.gpkg'

northeast = gpd.read_file(gpkg, layer="10km_offshore_northeast")
northwest = gpd.read_file(gpkg, layer="10km_offshore_northwest")
west = gpd.read_file(gpkg, layer="10km_offshore_west")
southwest = gpd.read_file(gpkg, layer="10km_offshore_southwest")
south = gpd.read_file(gpkg, layer="10km_offshore_south")
east = gpd.read_file(gpkg, layer="10km_offshore_east")


# Project MODIS longitude/latitude into UTM
LON, LAT = np.meshgrid(lon, lat)

crs = east.crs
transformer = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
modis_x, modis_y = transformer.transform(LON, LAT)

#northeast mask
northeast_mask = np.zeros(modis_x.shape, dtype=bool)
for geom in northeast.geometry:
    northeast_mask = northeast_mask | contains_xy(geom, modis_x, modis_y)

#northwest mask
northwest_mask = np.zeros(modis_x.shape, dtype=bool)
for geom in northwest.geometry:
    northwest_mask = northwest_mask | contains_xy(geom, modis_x, modis_y)

#west mask
west_mask = np.zeros(modis_x.shape, dtype=bool)
for geom in west.geometry:
    west_mask = west_mask | contains_xy(geom, modis_x, modis_y)

#southwest mask
southwest_mask = np.zeros(modis_x.shape, dtype=bool)
for geom in southwest.geometry:
    southwest_mask = southwest_mask | contains_xy(geom, modis_x, modis_y)

#south mask
south_mask = np.zeros(modis_x.shape, dtype=bool)
for geom in south.geometry:
    south_mask = south_mask | contains_xy(geom, modis_x, modis_y)

#east mask
east_mask = np.zeros(modis_x.shape, dtype=bool)
for geom in east.geometry:
    east_mask = east_mask | contains_xy(geom, modis_x, modis_y)
    

#%% LOAD 2004 DATA FOR ANALYSIS
filepath = data_dir / 'Caicos_Rrs667_2004_ASO.mat'
mat_data = scipy.io.loadmat(filepath, simplify_cells=True)
rrs667 = np.asarray(mat_data['rrs667'])

#%% SPATIAL MAP BEFORE AND AFTER FRANCES 2004
#ten days before frances 234 to 243
#frances at 244
#ten days after frances 245 to 254

TSS = 62.86 * ((rrs667 * np.pi) / (0.1736 - (rrs667 * np.pi)))

combined_mask = northeast_mask | northwest_mask | west_mask | southwest_mask | south_mask | east_mask

TSS_masked = TSS.copy()
TSS_masked[~np.broadcast_to(combined_mask[:, :, np.newaxis], TSS.shape)] = np.nan

TSS_before = np.nanmean(TSS_masked[:, :, 233:243], axis=2)
TSS_after = np.nanmean(TSS_masked[:, :, 244:254], axis=2)

fig, ax = plt.subplots()
ax.pcolormesh(LON, LAT, TSS_before, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('before frances')
plt.colorbar(ax.collections[0], ax=ax)

fig, ax = plt.subplots()
ax.pcolormesh(LON, LAT, TSS_after, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('after frances')
plt.colorbar(ax.collections[0], ax=ax)

plt.show()


#%% LOAD 2008 DATA FOR ANALYSIS
filepath = data_dir / 'Caicos_Rrs667_2008_ASO.mat'
mat_data = scipy.io.loadmat(filepath, simplify_cells=True)
rrs667 = np.asarray(mat_data['rrs667'])

#%% SPATIAL MAP BEFORE AND AFTER HANNA 2008
#ten days before hanna 236 to 245
#hanna at 246
#after hanna 247 to 250

TSS = 62.86 * ((rrs667 * np.pi) / (0.1736 - (rrs667 * np.pi)))
combined_mask = northeast_mask | northwest_mask | west_mask | southwest_mask | south_mask | east_mask
TSS_masked = TSS.copy()
TSS_masked[~np.broadcast_to(combined_mask[:, :, np.newaxis], TSS.shape)] = np.nan

TSS_before = np.nanmean(TSS_masked[:, :, 235:245], axis=2)
TSS_after = np.nanmean(TSS_masked[:, :, 246:250], axis=2)

fig, ax = plt.subplots()
im = ax.pcolormesh(LON, LAT, TSS_before, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('before hanna')
plt.colorbar(im, ax=ax)

fig, ax = plt.subplots()
im = ax.pcolormesh(LON, LAT, TSS_after, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('after hanna')
plt.colorbar(im, ax=ax)


#%% SPATIAL MAP BEFORE AND AFTER IKE 2008
#after hanna / before ike 247 to 250
#ike at 251
#ten days after ike 252 to 261

TSS = 62.86 * ((rrs667 * np.pi) / (0.1736 - (rrs667 * np.pi)))
combined_mask = northeast_mask | northwest_mask | west_mask | southwest_mask | south_mask | east_mask
TSS_masked = TSS.copy()
TSS_masked[~np.broadcast_to(combined_mask[:, :, np.newaxis], TSS.shape)] = np.nan

TSS_before = np.nanmean(TSS_masked[:, :, 246:250], axis=2)
TSS_after = np.nanmean(TSS_masked[:, :, 251:261], axis=2)

fig, ax = plt.subplots()
im = ax.pcolormesh(LON, LAT, TSS_before, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('after hanna / before ike')
plt.colorbar(im, ax=ax)

fig, ax = plt.subplots()
im = ax.pcolormesh(LON, LAT, TSS_after, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('after ike')
plt.colorbar(im, ax=ax)


#%% LOAD 2011 DATA FOR ANALYSIS
filepath = data_dir / 'Caicos_Rrs667_2011_ASO.mat'
mat_data = scipy.io.loadmat(filepath, simplify_cells=True)
rrs667 = np.asarray(mat_data['rrs667'])

#%% SPATIAL MAP BEFORE AND AFTER IRENE 2011
#ten days before irene 225 to 234
#irene at 235
#after irene 236 to 245

TSS = 62.86 * ((rrs667 * np.pi) / (0.1736 - (rrs667 * np.pi)))
combined_mask = northeast_mask | northwest_mask | west_mask | southwest_mask | south_mask | east_mask
TSS_masked = TSS.copy()
TSS_masked[~np.broadcast_to(combined_mask[:, :, np.newaxis], TSS.shape)] = np.nan

TSS_before = np.nanmean(TSS_masked[:, :, 224:234], axis=2)
TSS_after = np.nanmean(TSS_masked[:, :, 235:245], axis=2)

fig, ax = plt.subplots()
im = ax.pcolormesh(LON, LAT, TSS_before, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('before irene')
plt.colorbar(im, ax=ax)

fig, ax = plt.subplots()
im = ax.pcolormesh(LON, LAT, TSS_after, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('after irene')
plt.colorbar(im, ax=ax)


#%% LOAD 2017 DATA FOR ANALYSIS
filepath = data_dir / 'Caicos_Rrs667_2017_ASO.mat'
mat_data = scipy.io.loadmat(filepath, simplify_cells=True)
rrs667 = np.asarray(mat_data['rrs667'])

#%% SPATIAL MAP BEFORE AND AFTER IRMA 2017
#ten days before irma 240 to 249
#irma at 250
#ten days after irma 251 to 260

TSS = 62.86 * ((rrs667 * np.pi) / (0.1736 - (rrs667 * np.pi)))
combined_mask = northeast_mask | northwest_mask | west_mask | southwest_mask | south_mask | east_mask
TSS_masked = TSS.copy()
TSS_masked[~np.broadcast_to(combined_mask[:, :, np.newaxis], TSS.shape)] = np.nan

TSS_before = np.nanmean(TSS_masked[:, :, 239:249], axis=2)
TSS_after = np.nanmean(TSS_masked[:, :, 250:260], axis=2)

fig, ax = plt.subplots()
im = ax.pcolormesh(LON, LAT, TSS_before, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('before irma')
plt.colorbar(im, ax=ax)

fig, ax = plt.subplots()
im = ax.pcolormesh(LON, LAT, TSS_after, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('after irma')
plt.colorbar(im, ax=ax)


#%% SPATIAL MAP BEFORE AND AFTER MARIA 2017
#ten days before maria 255 to 264
#maria at 265
#ten days after maria 266 to 275

TSS = 62.86 * ((rrs667 * np.pi) / (0.1736 - (rrs667 * np.pi)))
combined_mask = northeast_mask | northwest_mask | west_mask | southwest_mask | south_mask | east_mask
TSS_masked = TSS.copy()
TSS_masked[~np.broadcast_to(combined_mask[:, :, np.newaxis], TSS.shape)] = np.nan

TSS_before = np.nanmean(TSS_masked[:, :, 254:264], axis=2)
TSS_after = np.nanmean(TSS_masked[:, :, 265:275], axis=2)

fig, ax = plt.subplots()
im = ax.pcolormesh(LON, LAT, TSS_before, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('before maria')
plt.colorbar(im, ax=ax)

fig, ax = plt.subplots()
im = ax.pcolormesh(LON, LAT, TSS_after, shading='auto', cmap='YlOrBr', vmin=0, vmax=4)
ax.set_title('after maria')
plt.colorbar(im, ax=ax)

plt.show()




















