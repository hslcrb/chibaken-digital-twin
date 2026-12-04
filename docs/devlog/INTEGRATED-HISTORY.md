# Chiba digital twin — integrated development history

## E01
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/docs/data-provenance.json
### ko
전역 지도는 N03 행정경계와 GSI DEM 자료를 기반으로 한다. 출처 장부는 54개 시정촌, 20620개 육지 표본 중 20619개 실측 표본과 1개 보간 표본, 전역 표고 과장 9배를 기록한다. 해시는 원본 추적 근거이며 이번 작업에서 원격 데이터 자체를 다시 내려받아 검증하지는 못했다.
### en
The regional map uses N03 administrative boundaries and GSI DEM data. Its provenance ledger records 54 municipalities, 20619 measured and 1 filled sample out of 20620 land samples, and 9-fold vertical exaggeration. The hashes document provenance; this work did not download and revalidate the upstream data.
### ja
全域地図はN03の行政界とGSIのDEMデータを使用する。出典台帳には54市町村、陸地サンプル20620点のうち実測20619点と補間1点、標高の9倍強調が記録されている。ハッシュは原資料を追跡する根拠であり、今回は元データの再取得・検証を行えていない。

## E02
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/src/atlas.ts
### ko
Three.js의 정사영 카메라와 GLB 로더를 사용한다. 메타데이터와 모델에서 각각 54개 시정촌을 확인하고, 사용자 조작·리사이즈·자산 도착·레이어 변경 시에만 렌더를 요청한다. 기기 픽셀 비율 상한은 1.7이다. 이는 코드 관찰이며 실제 프레임 속도 측정은 아니다.
### en
The atlas uses a Three.js orthographic camera and GLB loader. It checks for 54 municipalities in both metadata and the model and requests rendering on interaction, resize, asset arrival or layer change. The device pixel ratio is capped at 1.7. This is a code observation, not a measured frame rate.
### ja
Three.jsの正射影カメラとGLBローダーを使う。メタデータとモデルの双方で54市町村を確認し、操作・サイズ変更・アセット到着・レイヤー変更時に描画を要求する。デバイスピクセル比の上限は1.7である。これはコードの観察であり、実測フレームレートではない。

## E03
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/src/orbit-depth.ts
### ko
PR #1의 조감 절단선 수정은 모델 경계의 깊이를 계산하고 렌더용 카메라를 시선 축에서 후퇴시키며 far 평면을 확장한다. 원래 OrbitControls의 자세와 구도를 유지하는 선택이다. 실제 수정 패치를 읽었으나 전후 이미지와 현재 브라우저 재현은 확인하지 못했다.
### en
The overview clipping fix in PR #1 calculates depth from the model bounds, retreats the render camera along the viewing axis and extends the far plane. This preserves the original OrbitControls pose and framing. The patch was inspected, but the before-and-after images and current browser reproduction were not verified.
### ja
PR #1の俯瞰クリッピング修正はモデル境界から深度を計算し、描画用カメラを視線軸に沿って後退させ、far平面を拡張する。元のOrbitControlsの姿勢と構図を保つ選択である。パッチは確認したが、前後画像と現時点のブラウザー再現は未確認である。

## E04
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/src/ground-transition.ts
### ko
전역 지형과 상세 지면의 접합은 동일한 월드 좌표에서 경계 거리를 계산하고 상세·전역 마스크에 적용한다. 코드에는 알파 페이드와 디더링 분기가 있으며 상세 투명 표면의 depthWrite를 끈다. 지도 전체의 접합 정확도나 실제 셰이더 화면 품질까지 보증하지 않는다.
### en
Regional and detail ground transitions compute distance to a boundary in the same world coordinates and apply it to the detail and regional masks. The code contains alpha-fade and dithering branches and disables depthWrite for the transparent detail surface. This does not establish seamless accuracy everywhere or actual shader image quality.
### ja
全域地形と詳細地表の接合は共通のワールド座標で境界距離を計算し、詳細・全域のマスクに適用する。コードにはアルファフェードとディザリングの分岐があり、透明な詳細面のdepthWriteを無効化する。地図全域の接合精度や実際のシェーダー画質までは保証しない。

## E05
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/docs/devlog/README.md
### ko
기존 개발기 색인은 전역 지형, 철도·해양, 연안·도심, 상세 모델, 다섯 도시와 숲, 지형 접합, 운영 공개의 7개 주제를 한영일로 연결한다. 기존 문서는 보존하고 본 기록은 별도의 단일 원천으로 관리한다. 역사적 운영 공개는 현재 배포 확인과 다르다.
### en
The existing devlog index links 7 topics in Korean, English and Japanese: regional terrain, rail and sea, coast and city, detailed models, five cities and woodland, terrain seams, and public operation. Existing documents are preserved; this record is maintained as a separate single source. Historical public operation is not present-day deployment verification.
### ja
既存の開発記録索引は全域地形、鉄道・海洋、沿岸・市街、詳細モデル、5市と森林、地形接合、公開運用という7章を韓英日で結び付ける。既存資料を保存し、本記録は別の単一原典で管理する。過去の公開運用は現在の配備確認とは異なる。

## E06
Source: https://github.com/hslcrb/chibaken-digital-twin/blob/f5ff433a0e6f127d1141a6a4e99be65e6ba963d4/docs/README.md
### ko
기존 문서 색인은 자료와 모델, 검증, 배포를 분리하며 렌더를 현장 사진이나 측량으로 취급하지 않는다. 공개 데이터의 재사용 조건은 각각의 출처를 따라야 한다. 모든 라이선스 원문 및 모델 권리, 전체 커밋·부모별 변화, 실제 시각 자산 검토는 미완료이며 개인 위치 추적 자료는 수집하지 않는다.
### en
The existing documentation index distinguishes sources, models, verification and deployment; renders are not field photographs or surveys. Reuse conditions follow each data source. Full license-text and model-rights review, complete commit and parent-level changes, and visual-asset inspection remain incomplete; personal location tracking data is not collected.
### ja
既存の資料索引は出典・モデル・検証・配備を区別し、レンダーを現地写真や測量結果として扱わない。再利用条件は各データ出典に従う。全ライセンス原文とモデルの権利、全コミット・親ごとの差分、実際の視覚資料の確認は未完了であり、個人の位置追跡データは収集しない。
