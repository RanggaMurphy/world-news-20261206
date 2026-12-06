# Gazetteer — the places on the page

Every place named on the front page, with its map pin where it has one.
Coordinates are the pin's position in `sources.json`. A pin that was
nudged so it would not print over another pin is marked; the nudge is a
matter of legibility, and the legend still names the true place.

## Pinned places (stories 1-13)

| Pin | Place | Country | Lat, Lon | Notes |
|-----|-------|---------|----------|-------|
| 1 | Fort Hood, Texas | United States | 31.1, -97.8 | The Army base where the 2009 shooting happened and the execution was carried out |
| 2 | Bandar Abbas | Iran | 27.2, 56.3 | Nearest port on the Strait of Hormuz; the pin was moved here from the middle of the strait so it sits on land |
| 3 | Ningde, Fujian | China | 26.7, 119.5 | The Jikeng Tunnel sits on the Shenyang-Haikou expressway near here |
| 4 | Reko Diq, Balochistan | Pakistan | 28.9, 62.0 | The copper-gold mining camp in the desert near the Afghan border |
| 5 | Riyadh | Saudi Arabia | 24.7, 46.7 | The capital the Houthis threatened; nudged clear of pin 13 |
| 6 | London | United Kingdom | 51.5, -0.1 | Where the MI6 chief gave his speech |
| 7 | Washington | United States | 38.9, -77.0 | The White House and the press secretary's new office |
| 8 | Beirut | Lebanon | 33.9, 35.5 | Where Hezbollah announced its political movement |
| 9 | Santa Clara, California | United States | 37.4, -122.0 | Nvidia's home town; nudged clear of pin 10 |
| 10 | San Francisco | United States | 37.8, -122.4 | Home of OpenAI and Anthropic; nudged clear of pin 9 |
| 11 | Manchester | United Kingdom | 53.5, -2.2 | Old Trafford, where United beat Coventry 3-1 |
| 12 | San Bernardino, California | United States | 34.1, -117.3 | The national forest renamed after John Wayne; nudged clear of pins 9 and 10 |
| 13 | Abu Dhabi | United Arab Emirates | 24.5, 54.4 | Yas Marina Circuit, home of the season finale; nudged clear of pin 5 |

## Brief places (stories 14-34, no pins)

| Story | Place | Country | Notes |
|-------|-------|---------|-------|
| 14 | Washington | United States | The shutdown talks |
| 15 | Doha | Qatar | The forum where the UN chief spoke |
| 16 | Washington | United States | The friendly-fire inquiry |
| 17 | Beijing | China | The space test was reported from here |
| 18 | Phoenix, Arizona | United States | The TSMC fab site |
| 19 | Washington | United States | The Bolton sentencing |
| 20 | New York | United States | The Mangione court filing |
| 21 | Athens | Greece | The tax site that went offline |
| 22 | Havana | Cuba | The leaflet flight |
| 23 | Simi Valley, California | United States | The Reagan Library, where the tariff warning was given |
| 24 | Simi Valley, California | United States | The Reagan National Defense Forum |
| 25 | Brasilia | Brazil | The hospital Bolsonaro left |
| 26 | Sydney | Australia | Bondi Beach |
| 27 | London | United Kingdom | The Premier League round |
| 28 | Gaza City | Palestine | The flooded tent camps |
| 29 | London | United Kingdom | The boats announcement |
| 30 | San Antonio, Texas | United States | The ICE shooting |
| 31 | Taipei | Taiwan | The premier's office |
| 32 | Farasan | Saudi Arabia | The port pier that was hit |
| 33 | Washington | United States | The Huang testimony |
| 34 | Mogadishu | Somalia | The deputy premier's statement |

## How the map is drawn

The map is an equirectangular projection over lon -168 to 192 and lat
-58 to 84, drawn into a box 548 by 162 pixels. The continents are
filled silhouettes from coarse lon/lat outlines embedded in
`render.py`. Britain is drawn as its own island so the mainland ring
stays simple; New Zealand gets the same treatment. The outlines are
rough on purpose: a newspaper map needs shapes a reader recognises at a
glance, not survey precision.

Three places needed care. The Strait of Hormuz is water, so its pin
sits at Bandar Abbas, the nearest port on the Iranian coast. Santa
Clara and San Francisco are 60 kilometres apart, which is less than a
pixel on this map, so their pins step aside from each other. Riyadh and
Abu Dhabi are close enough that their pins touch, so Abu Dhabi's pin
steps east. The legend still names the true place in every case.
