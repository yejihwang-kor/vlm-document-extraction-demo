# 📄 VLM 문서 정보 추출 데모

Vision-Language Model(VLM)을 이용하여 문서의 정보를 추출하고 결과를 확인하기 위한 테스트용 웹 애플리케이션입니다.

PDF 또는 이미지 파일을 입력하면 자동으로 이미지(JPG)로 변환한 후 VLM(OpenAI Compatible API)에 전달하여 문서 정보를 JSON 형태로 추출하고, 추출 결과를 화면에서 확인할 수 있습니다.

---

## 주요 기능

- PDF / 이미지 파일 입력
- PDF 자동 이미지(JPG) 변환
- 이미지 전처리
- 사용자 프롬프트 직접 수정
- OpenAI Compatible API 연동
- 문서 정보 JSON 추출
- Header 정보 표시
- Table 형태 시각화
- Raw JSON 확인
- JSON 다운로드
- Token 사용량 확인

---

## 화면 구성

### Prompt

- Prompt 직접 수정
- Prompt 초기화

### Input

지원 포맷

- PDF
- JPG
- JPEG
- PNG
- BMP
- TIFF

여러 파일을 동시에 입력할 수 있습니다.

---

### Result

- 원본 이미지
- Header 정보
- Table 시각화
- Raw JSON
- Token Usage
- JSON 다운로드

---

## 처리 흐름

```
문서(PDF / Image)

        │

        ▼

이미지 전처리

        │

        ▼

Prompt + Image

        │

        ▼

VLM API

        │

        ▼

JSON 추출

        │

        ├── output 폴더 저장
        └── 화면 시각화
```

---

## 프로젝트 구조

```
.
├── api/
│   └── qwen_api.py
├── core/
│   ├── preprocess.py
│   └── prompt.py
├── input/
├── output/
├── temp/
├── app.py
├── requirements.txt
└── README.md
```

---

## 실행 방법

### 1. 패키지 설치

```bash
pip install -r requirements.txt
```

### 2. 환경 변수 설정

`.env`

```text
OPENAI_API_KEY=EMPTY
OPENAI_BASE_URL=http://localhost:8345/v1
MODEL_NAME=Qwen2.5-VL-7B-Instruct
```

### 3. 실행

```bash
streamlit run app.py
```

---

## 결과 저장

추론 결과는 `output/` 폴더에 JSON 형태로 자동 저장됩니다.

페이지별로 JSON 파일이 생성됩니다.

---

## 사용 라이브러리

- Python
- Streamlit
- OpenAI Python SDK
- PyMuPDF
- Pillow
- Pandas

---

## 목적

- VLM 기반 문서 정보 추출 테스트
- Prompt 실험 및 비교
- 추출 결과 검증
- 모델 성능 확인
- 문서 유형별 테스트
