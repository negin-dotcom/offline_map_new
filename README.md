```text
1- If using uv to run the project: add this to the pyproject.toml

[tool.uv]
required-environments = [
    "sys_platform == 'win32' and platform_machine == 'AMD64'"
]

then add the packages using:

uv add "PyQt5==5.15.11" "PyQtWebEngine==5.15.7"



2- Download: `iran-latest.osm.pbf` from `https://download.geofabrik.de/asia/iran/`.



3- Download `planetiler` in Powershell using:

New-Item -ItemType Directory -Force .\tools\planetiler `
 curl.exe -fLo .\planetiler.zip `
 https://github.com/onthegomap/planetiler/releases/latest/download/planetiler_windows_amd64.zip `
 Expand-Archive .\planetiler.zip .\tools\planetiler -Force




4- Check the installation of `planetiler` in Powershell using:

.\tools\planetiler\planetiler.exe --help

(The output must be the cli of the `planetiler`.)




5- To convert `.osm.pbf` file into `.mbtiles` in Powershell, run the following command:

.\tools\planetiler\planetiler.exe 
 --osm-path=<path_to_osm_pbf_file>\iran-261227.osm.pbf 
 --output=<path_to_convert_mbtiles>\iran.mbtiles

Example:

.\tools\planetiler\planetiler.exe 
 --osm-path=C:\Users\hajiloo\Desktop\side_projects\offline_map\src\offline_map\data\iran-261227.osm.pbf 
 --output=C:\Users\hajiloo\Desktop\side_projects\offline_map\src\offline_map\data\iran.mbtiles



6- Download `martin-x86_64-pc-windows-msvc.zip`, then unzip it and put it inside the project's directory.

<project_dir>\tools\martin\martin.exe


Example:

C:\Users\hajiloo\Desktop\side_projects\offline_map\src\offline_map\tools\martin\martin.exe



7- Download specific font for text on map in Powershell using:

Invoke-WebRequest `
 -Uri "https://github.com/notofonts/notofonts.github.io/raw/main/fonts/NotoSans/full/ttf/NotoSans-Regular.ttf" `
 -OutFile "C:\Users\hajiloo\Desktop\side_projects\offline_map\src\offline_map\fonts\NotoSans-Regular.ttf"




8- Put the downloaded font inside the project's directory.

<project_dir>\fonts\NotoSans-Regular.ttf

Example:

C:\Users\hajiloo\Desktop\side_projects\offline_map\src\offline_map\fonts\NotoSans-Regular.ttf



9- Run the tile server in Powershell in the root directory of the project using:

.\tools\martin\martin.exe .\data\iran.mbtiles --font .\fonts



10- Check the tile server's health in your browser using:

http://localhost:3000/health

(The output must be `ok`.)


11- If using uv, do:

uv lock
uv sync

12- Then run the project.
If using uv:

uv run .\src\offline_map\main.py


13- (Optional) If using uv, this is the project structure:

offline_map/
│
├── data/
│   ├── iran-latest.osm.pbf
│   └── iran.mbtiles
│
├── fonts/
│   └── NotoSans-Regular.ttf
│
├── tools/
│   └── martin/
│       └── martin.exe
│
├── src/
│   └── offline_map/
│       │
│       ├── __init__.py
│       ├── main.py
│       ├── vehicle_controller.py
│       ├── time_recorder.py
│       │
│       ├── map/
│       │   └── map.html
│       │
│       └── ui/
│           ├── __init__.py
│           └── map_window.py
│
├── pyproject.toml
└── uv.lock
```