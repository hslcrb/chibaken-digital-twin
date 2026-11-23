# 치바 도심과 항만: PLATEAU 건물 표본

[웹 데모](https://twin.chibaken.rhee.life/city.html) · [Blender 원본](../blender/city/chiba-centre.blend) · [작업 데이터 출처와 지문](city-provenance.json)

![치바 도심과 항만 일부 Blender 렌더](../public/assets/city/chiba-centre.jpg)

## 구현 범위

광역 지도는 현 전체의 지형·수심을 보여준다. 이 페이지는 치바시가 공개한 PLATEAU 2024년판의 세 타일 53403028, 53403038, 53403039만 실제 미터 크기로 확대한다. LoD1 건물 4,511개와 지붕·외벽을 구분한 LoD2 건물 392개, 총 4,903개가 표시된다. 빈 곳은 건물이 없는 것으로 판정한 곳이 아니라 **선택한 타일 밖**이다. 역이나 주택은 외형만 나오며 실내·출입·운영은 복원하지 않았다. 색상, 태양과 수면은 실시간 환경이 아니다.

## 출처·권리

- © 千葉市, Project PLATEAU, [치바시 공개 3D 도시 모델](https://www.city.chiba.jp/toshi/toshi/keikaku/202505plateau.html), 2024 v4.1, CityGML. 배포본 `udx_12100_2024_op.xml`의 `resourceConstraints`에서 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 확인. 변경: 타일 선택, 로컬 좌표 변환, 외부 기하 삼각분할, 재질 지정.
- 표고: [국토지리원 표고 타일 사양](https://maps.gsi.go.jp/development/demtile.html), DEM10B z14. 주변 지형은 약 32m 간격으로 표본화했으며 건물의 좌표와 높이는 CityGML 값이다. 국토지리원 지형과 건물 수직 기준의 불일치가 규모에 따라 드러날 수 있다.
- 원본 CityGML의 사람·주소 속성, 사진, 외관 텍스처는 복사하지 않았다. 입력은 해당 도형과 최소한의 출처 정보에 한정했다.

```mermaid
flowchart LR
  A["치바시 공개 CityGML<br/>세 타일"] --> B["외벽·지붕 분리<br/>LoD2 또는 LoD1"]
  C["GSI 14단계 표고"] --> D["실제 미터 Blender 장면"]
  B --> D
  D --> E["GLB · 렌더"]
  E --> F["3D를 누를 때만 로드"]
```

## 다시 만들기

```sh
mkdir -p .source-cache/city
cp tooling/plateau-files.tsv .source-cache/city/files.tsv
while IFS="$(printf '\t')" read -r id url; do
  curl -fL "$url" -o ".source-cache/city/$id.gml"
done < .source-cache/city/files.tsv
python tooling/prepare_plateau.py .source-cache/city/files.tsv .source-cache/city/chiba-centre-buildings.json
python tooling/prepare_center_dem.py .source-cache/city/terrain .source-cache/city/chiba-centre-dem.json
blender -b --python tooling/build_plateau.py -- "$PWD/.source-cache/city"
gltfpack -i .source-cache/city/chiba-centre.glb -o public/assets/city/chiba-centre.glb -c -noq -kn -km -ke
npm run build
npm run verify
```

웹용 GLB는 gltfpack 1.3.0의 Meshopt 무양자화 압축을 사용한다. 이 페이지를 여는 것만으로는 모델을 내려받지 않는다.

변환은 EPSG:6697의 위도·경도·고도를 읽고 동·북·높이의 로컬 미터 좌표로 옮긴다. 유효한 LoD2 지붕과 외벽이 없을 때만 LoD1 솔리드로 내려가며, 구멍이 있는 링은 Blender의 다각형 삼각분할에 전달한다. 렌더에는 세 타일 경계와 표고 격자 한계가 보인다. 현 전역으로 확장하려면 새 타일마다 출처와 범위를 검증하고 가까운 거리에서만 해당 타일을 로드하는 구조가 먼저 필요하다.
