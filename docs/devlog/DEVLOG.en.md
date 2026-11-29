# Chiba Prefecture Digital Twin development log

[한국어](DEVLOG.ko.md) · English · [日本語](DEVLOG.ja.md) · [Index](README.md) · [기존 한국어 원문 / Korean archive / 韓国語原文](../DEVLOG.ko.md)

This edited chronology follows the prefecture terrain, Sakura and Funabashi details, five-city OSM work, Yatomi and Shinkawa, and the November 29 opening of the public viewer. Measurements, failed attempts and boundaries are tied to their evidence. The earlier Korean archive and individual scene records are kept in place.

<a id="terrain"></a>

## Prefecture · coordinates and elevation

Chiba was the project's first subject outside Korea. The Boso Peninsula and Tokyo Bay needed a common terrain and coordinate frame before individual landmarks could be added. The N03 boundary data dated January 1, 2025 yields 54 municipal entries. Chiba City's six wards remain in the input and are grouped as one city in the UI. Areas of undetermined jurisdiction may remain in the terrain mask without appearing in the municipality list.

The GSI DEM10B RGB values are decoded as elevations. Of 20,620 land locations on a 260×310 grid, 20,619 have source pixels; one coastal point was filled from neighbours. Files existed for 18 of 30 tile locations; the rest are recorded as 404s. The sampled maximum of 379.28 m is a grid statistic. The origin is 140.3°E, 35.5°N. Blender uses east/north/up; the browser GLB uses east/up/south. The municipality markers are points inside polygons, not town hall locations.

The first oblique render cropped the northwest and showed a rectangular water edge. Repositioning the camera and water plane fixed the framing without changing heights or coordinates. The oblique, north-up orthographic and southern images provide cross-checks. The roughly 0.5 km sample spacing and 9× vertical scale are for the overview; detail scenes use 1×. [Source fingerprints](../data-provenance.json) · [Oblique render](../renders/boso-oblique.jpg) · [Orthographic render](../renders/chiba-overhead.jpg).

<a id="viewer"></a>

## Rail, sea, land cover and the static viewer

The editable terrain was saved in Blender 4.3.2. The static viewer requests same-origin GLB files and metadata without a database, application server or live tile API. JIS codes identify boundary meshes. The initial overview renders on interaction or resize and caps pixel density at 1.7×. When WebGL was unavailable in the test browser, the failure path showed a still Blender render rather than a blank canvas. That image does not replace interactive 3D.

Passenger rail was added as an opt-in layer without replacing the prefecture GLB. NOAA ETOPO 2022 bathymetry and the sea surface are separate objects, so views around Tokyo Bay and the Pacific can be compared. ESA WorldCover 2021 was aligned with elevation to distinguish woodland, cropland and urban land. Reconstruction uses `tooling/prepare.py`, `tooling/build_blender.py` and `blender/chiba-input.json`. Python checks decoding and axes; Node checks GLB integrity and municipality matching; a separate Chromium smoke test checks focus, toggles, reset and overflow. None of these measurements certify field gradients or device performance.

[Rail](../RAIL.ko.md) · [Marine](../MARINE.ko.md) · [Land cover](../LANDCOVER.ko.md) · [Unified viewer](../UNIFIED.ko.md).

<a id="coast-city"></a>

## Coast and Chiba City · separating scales

The 31 m Inubosaki and 15 m Sunosaki lighthouses use official locations and no vertical exaggeration in detail. The Futtsu tower model was checked for thirty-six 7×7 m slabs and a highest deck of 21.8 m above ground. The Chiba Port Tower's 125.15 m body, 137.25 m antenna height and 15.12×26.18 m diamond dimensions come from published specifications; the entrance, glazing pattern and plaza are interpretations. The first rendering clipped the antenna and base, so the camera was reframed.

Katakai is a sandy coast, Byobugaura a sea cliff, and Niemonjima–Futomi a rocky island and channel. Byobugaura's dark strata came from a colour texture also connected as a normal input; only that reference was disconnected, leaving the GLB unchanged. Niemonjima retained its 5,072 elevations and closed a coastline gap with a lower rock surface. Tateyama uses 18,775 GSI DEM5A samples and map/orthophoto comparison to separate Yuhi Pier's T-plan and breakwater. Water levels and unmeasured exterior details are approximations.

The unified map moves among 4,903 exteriors in three Chiba PLATEAU tiles, 3,206 mapped outlines in Tako and Otaki, and eight existing coastal locations. It distinguishes surveyed exteriors from estimated heights. Public drawings informed city hall and its northeastern block. The teal band seen while orbiting was a depth/clipping problem; separating the interaction camera from the depth range fixed it without deleting the sea ([PR #1](https://github.com/hslcrb/chibaken-digital-twin/pull/1)).

[Coast](../COAST-DETAIL.ko.md) · [Port Tower](../PORT-TOWER.ko.md) · [City](../CITY.ko.md) · [City hall research](../CHIBA-INTERIM-RESEARCH.ko.md) · [Orbit fix](../ATLAS-ORBIT-HOTFIX.ko.md).

<a id="sakura-funabashi"></a>

## 11.28 · Sakura and Funabashi detail with GPU batching

After the repository became public, detail scenes were attached to the existing atlas as on-demand layers. The Liefde windmill uses municipal dimensions and exterior references: 552,844 B, 12 meshes and primitives, 10,374 triangles. Blender lacked its denoiser on the first attempt; the render was repeated at 64 samples without denoising. Software Chromium at 1280 and 390 px recorded zero requests before selection, one on selection, and zero repeat fetches after reset and Back.

The elementary and secondary school exteriors remain at their own Funabashi locations. After refining roof triangulation and resampling ground contact about every 2 m, shared window prototypes were parented together and exported as 534 GPU instances. The GLB shrank from 864,548 to 766,764 B and WebGL submissions from 1,148 to 20 with all 71,910 expanded triangles preserved. Furusato Square's management building, paths and waterfront used 180 plant instances; the GLB went from 1,558,384 to 1,523,744 B with 42,006 expanded triangles unchanged. Its roughly 248.29 m² map outline and 198 m² municipal listing describe different scopes.

At Sakura Castle Park, 27,225 GSI 5 m samples represent extant earthworks and moats. The modern museum is modelled separately from the former castle, without inventing a keep. The published 18,435 m² facility area and the 13,814.74 m² map outline of its main building are distinct. For 648 tree instances, the GLB shrank from 2,572,644 to 2,447,112 B with 435,148 expanded triangles; submissions dropped from 575 to 19 at 1280 px and 605 to 19 at 390 px. Three samurai residences and five main Hotta buildings are documented as exteriors. Interiors, unmeasured dimensions, two Hotta outbuildings and physical-device FPS are outside the verified scope.

[Liefde](../SAKURA-LIEFDE.ko.md) · [Funabashi](../FUNABASHI-CAMPUS.ko.md) · [Furusato](../SAKURA-FURUSATO-SQUARE.ko.md) · [Castle park](../SAKURA-CASTLE-PARK.ko.md) · [Samurai street](../SAKURA-SAMURAI-STREET.ko.md) · [Hotta](../SAKURA-HOTTA.ko.md).

<a id="regional"></a>

## 11.28 night–11.29 early morning · five cities and woodland

The 130 downtown Sakura OSM outlines form a sample distinct from the citywide dataset. The latter selected 7,004 features, including 15 relations, from the Kanto PBF and 2025 boundaries. Small triangles collapsed with the first 16-bit quantization, so the export kept position precision in Meshopt. A clean remote checkout found a SHA-256 mismatch between the published downtown GeoJSON and the actual Blender input. Both datasets had the same 130 IDs; publication was corrected to the actual API sample without changing the model.

The same extraction and grounding pipeline added 15,449 Yachiyo, 19,148 Narita, 1,415 Inzai and 5,903 Yotsukaido outlines. The five-city total is 48,919, without adding the downtown sample again. A Narita wall stood up to 5.256 m above the model's 140 m terrain. Sampling intermediate crossings reduced that discrepancy to under 3 cm while retaining the 35 cm below-ground extension. It is a model-to-model contact measurement.

Woodland combined OSM polygons with GSI triangles. Representative trees total 33,184: 8,805 in Sakura, 1,485 in Yachiyo, 13,984 in Narita, 6,656 in Inzai and 2,254 in Yotsukaido. Sakura had 469 woodland outlines. Road, rail, building and water setbacks and viewport culling were checked. The tree positions and species are not a field census, and the buildings do not cover every other municipality.

[Sakura sources](../SAKURA-OSM-DATA.ko.md) · [Ground contact](../OSM-TERRAIN-CONTACT.ko.md) · [Yachiyo and Narita forests](../OSM-MUNICIPAL-FORESTS.ko.md) · [Inzai and Yotsukaido buildings](../OSM-ADJACENT-CITIES.ko.md) · [Their forests](../OSM-ADJACENT-FORESTS.ko.md).

<a id="terrain-seams"></a>

## 11.29 early morning · Yatomi seam and Shinkawa terrace

For a 1.8 km section of Yatomi and the upper Kashima River, 32,761 GSI samples were taken at 10 m spacing. Compared at matching coordinates with the 140 m overview, the mean difference was 2.38 m and the central peak 14.84 m. The detail mesh supports 105 road centre lines and seven watercourses. The eastern edge hung above the overview at low camera angles; the measured DEM was retained and only the outer 75 m display band was joined to the overview triangles. Mean discrepancy across 2,052 high-overlap vertices fell from 4.8045 m to below 0.1 mm; the maximum between vertices remained 0.5687 m. A five-city audit flagged missing overview triangles in parts of Narita and Inzai. It was not a repair of every municipal seam.

The follow-up Shinkawa–Murakami–Kayada 1.6 km section uses 25,921 samples at 10 m, 185 buildings, 382 road/path segments and two watercourses on the same ground surface. The terrace is visible without inferring measured channel width, depth or bridge geometry.

[Yatomi relief](../SAKURA-YATOMI-RELIEF.ko.md) · [Yatomi seam](../SAKURA-YATOMI-SEAM.ko.md) · [Five-city audit](../OSM-REGIONAL-TERRAIN-SEAMS.ko.md) · [Shinkawa](../YACHIYO-SHINKAWA-RELIEF.ko.md).

<a id="public-viewer"></a>

## 11.29 afternoon · source button and public viewer

The Gyeongju source-button pattern was adapted to Chiba's dark atlas masthead. The former footer attribution links remain. The new link works without JavaScript, announces its new tab and provides at least 44 px of height. At 440 px or below it hides only the edition label. The canvas, GLBs, deep links and attribution are unchanged. [PR #28](https://github.com/hslcrb/chibaken-digital-twin/pull/28) merged at 17:01:03 KST.

All 46 Node checks and the TypeScript/Vite build passed. After Pages deployed `42ad280f`, only the dedicated custom hostname was opened without sign-in. The root, Yatomi deep link and its actual GLB returned HTTP 200 without a cookie. The default and hashed Pages addresses still redirected to Access with HTTP 302. This change does not alter licences or establish WebGL performance on a physical phone.

[Closeout](milestones/CLOSEOUT-20261129.en.md) · [Deployment and rollback](deployments/2026-11-29-public-viewer.en.md) · [Merge ledger](milestones/CLOSEOUT-20261129-LEDGER.md).
