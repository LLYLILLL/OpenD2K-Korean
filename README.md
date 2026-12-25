# OpenD2K 한국어판

OpenD2K의 메뉴, 전장 명령, 원작 임무 메시지와 추가 캠페인을 한국어로 제공합니다. Windows용 관리 도구에서 번역과 렌더러를 함께 설치하거나 이전 버전으로 복구할 수 있습니다.

[검증 기록](VALIDATION.md) · [공식 번역 안내](https://github.com/OpenD2K/opend2k/blob/b46ca2504b9ae0bc8c8cc1977cd97715ada5a1b2/docs/languages.md#adding-a-language-for-translators)

커뮤니티에서 제작한 Windows x64용 시험판입니다. 기준 버전은 **OpenD2K 0.0.7**과 **GruntMods 1.6.7**입니다. 일부 메뉴와 영상, 이미지에는 영문이 남아 있습니다. 게임 데이터와 그래픽 팩은 별도로 준비해야 합니다.

> **12번 업데이트**는 기존 휴대용 설치본의 호환 패치입니다. 번역 내용은 11번과 같으며 3D 전투 중 모델과 효과 처리 성능이 개선됩니다. 기존 관리 도구에서 **업데이트**를 누르십시오. 릴리스에 첨부된 파일만으로는 설치할 수 없습니다.

## 이미 휴대용 폴더가 있다면

1. 게임을 종료하고 기존 시작 화면에서 **업데이트 및 복구**를 선택하거나 **듄 2000 관리.cmd**를 엽니다.
2. **업데이트**를 누릅니다. 로그인은 필요 없습니다. 관리자가 한글 패치와 서명에 지정된 렌더러를 내려받고 설치본을 검사합니다.
3. 검사 중 메뉴와 하코넨 첫 임무가 별도 설정으로 잠시 실행됩니다. 설치 완료가 표시되면 **게임 시작**을 누릅니다.

설치 중 오류가 나면 사용 중인 버전이 유지됩니다. **이전 버전 복구**는 마지막으로 검사한 실행 파일과 번역으로 돌아갑니다. 현재 설정과 저장 게임, 직접 만든 지도는 그대로 둡니다. 한 번만 설치한 PC에서는 아직 돌아갈 판이 없습니다.

## 호환 자료

다음은 버전 확인을 위한 경로입니다. 원본 설치본을 변경하지 마십시오.

| 폴더 | 준비할 자료 |
| --- | --- |
| `.local/portable/OpenD2K-0.0.7-windows-x64/` | [OpenD2K Windows x64](https://github.com/OpenD2K/opend2k/releases/tag/v0.0.7)의 d2k.exe, SDL3.dll, assets, campaigns, licenses와 동봉 문서 |
| 위 폴더의 `UserData/artpacks/` | opend2k-redesign, models-reimagined, ground-clutter, photo-terrain |
| `.local/portable/GruntMods/Dune 2000 Gruntmods Edition 1.6.7/Dune 2000/data/` | [GruntMods](https://gruntmods.com/dune_2000_gruntmods_edition/)의 게임 자료. UI_DATA/Text.UIB가 이 아래에 있어야 합니다. |

기본 자료가 일치하지 않으면 설치가 보류됩니다.

**듄 2000 AI 제작.cmd**는 로컬 지도 편집기를 Codex에 연결합니다. 이 기능에는 별도의 Codex 설치와 로그인이 필요합니다.

## 번역에 참여하기

| 대상 | 위치 |
| --- | --- |
| 메뉴와 버튼, 설정 설명 | [영문과 한국어 대응표](src/render/ui_text_ko.inc) |
| 유닛, 시설, 임무 문구 | [문자열 키와 한국어](assets/lang/ko/text_ko.tsv) |
| 용어 통일 | [용어집](assets/lang/ko/glossary.tsv) |
| 추가 임무 | [황제 9개](campaigns/emperor) · [GruntMods 19개](campaigns/gruntmods) |

원문 키와 서식 지정자, 줄바꿈 순서를 유지합니다. 원작 영어 본문과 게임 파일은 커밋하지 않습니다. 공식 기여를 계획할 때는 위 번역 안내에 따라 담당자가 겹치지 않도록 먼저 협의합니다. 이 저장소는 공식 채택 전의 독립 작업입니다.

## 개발과 배포

한국어 소스와 실행 모듈을 독립적으로 검토한 뒤 호환되는 조합만 배포합니다. **ko-12**는 기존 관리 도구와의 호환을 위한 서명 파일입니다.

관리 프로그램은 .NET Framework와 Python 3.13.17 Windows embeddable package를 사용합니다. Python은 폴더 안에 포함하며 시스템 설정을 변경하지 않습니다. 관리 창은 `tools/UpdateCenter.cs`에서 빌드합니다. 공개키는 `tools/release-public.xml`에 있습니다. 독립 배포판은 자체 키 쌍과 저장소 주소를 사용하십시오.

[OpenD2K](https://github.com/OpenD2K/opend2k) 기여자에게 감사를 전합니다. 엔진 변경 코드와 도구는 [GPL-3.0-or-later](LICENSE)를 따릅니다. 원작 및 별도 에셋은 각 권리자의 자료입니다. [에셋 안내](LICENSE-ART.md) · [추가 허가](LICENSE-EXCEPTION.md)
