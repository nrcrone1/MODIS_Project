# MODIS Project
## Project title: Using MODIS imagery to improve understanding of storm-induced sediment processes on carbonate platforms

Project description: Shallow carbonate platforms, such as Turks and Caicos, serve as large carbon sinks and produce ~50% of Earth's marine carbonate sediment. Tropical cyclones harbor 
the potential to transport large amounts of carbonate sediment off of the platform and into blue holes and the deep sea. However, it is preventatively difficult to gather in-situ observations of sediment transport intense hurricane events.

MODIS satellite imagery provides daily, high resolution (1 x 1 km) ocean color data which can be used to quantify total suspended solids (TSS) over shallow carbonate platforms. 

Intense storms can transport coarse-grained sands from the shallow carbonate platform and deposit them in blue holes. Coarse-grained signatures in sediment cores collected from blue holes have been widely used to reconstruct annual storm frequency over the past several hundred years.

This project utilizes MODIS satellite imagery to estimate sediment suspension before and after tropical cyclones that pass the Caicos platform to improve our understanding of storm characteristics that are conducive transporting sediments into blue holes. The results illustrate the utility of satellite imagery for improving sediment core interpretation.

## Central Question / Objective
The objective of this project is to characterize TCs that pass the Caicos platform based on their capacity to resuspend and transport sediment around the platform. In doing so, I aim to answer the following question:
What characteristics of tropical cyclones promote sediment suspension on the Caicos platform?
   
I hypothesize that since tropical cyclones have counterclockwise winds, storms that pass on the south of the platform will generate onshore-directed winds which promote sediment resuspension.

## Repository structure

```text
MODIS_Project/
├── README.md
├── Code/
│   └── final_project_scipt.py
└── Data/
    ├── Caicos_Rrs667_2004_ASO.mat
    ├── Caicos_Rrs667_2008_ASO.mat
    ├── Caicos_Rrs667_2011_ASO.mat
    ├── Caicos_Rrs667_2017_ASO.mat
    ├── ibtracs_storms_2002_to_2020.mat
    ├── Caicos.gpkg
    └── TSS rasters

```

## How to run

1. Download the Data and Code folders from this repository
2. The file structure must remain unchanged. The python script uses relative paths to find the Data folder
3. Download the [GSHHS_shp](https://olddominion-my.sharepoint.com/:f:/r/personal/ncron001_odu_edu/Documents/GSHHS_shp?d=w094a8d5ddec2490aba7d8db16bb2d714&csf=1&web=1&e=aPubY9) folder from OneDrive and place it into the Data folder
4. Install the required Python libraries to your environment of choice. All of the necessary libraries can be installed using the following:
```text
conda install numpy scipy matplotlib geopandas shapely pyproj
```
5. Open the `Code` folder and run `final_project_script.py`

## Data Reproducibility 
The code provided in `final_project_script.py` performs all of the python-based data analysis featured in the report for this project. The polygons used to define the study regions around the Caicos platforms were generated using QGIS, a free and open-source GIS software. These polygons are used to mask the TSS data in python, and the resulting matrices were exported to QGIS to produce the final figures. The polygons are available in the `Caicos.gpkg` geopackage and exported TSS files are available in under `/Data/TSS rasters/`.


