import streamlit as st

from core.prompt import DEFAULT_PROMPT
from pathlib import Path
import shutil

from core.preprocess import Preprocessor
from api.qwen_api import QwenAPI
import json
import pandas as pd
import time

st.set_page_config(
    page_title="VLM Document Extraction",
    layout="wide",
)

if "results" not in st.session_state:
    st.session_state.results = []

if "selected_page" not in st.session_state:
    st.session_state.selected_page = 0
    
INPUT_DIR = Path("input")
TEMP_DIR = Path("temp")
OUTPUT_DIR = Path("output")

INPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

st.title("📄 VLM Document Extraction Test")

# -----------------------------------------------------------------------------
# Prompt
# -----------------------------------------------------------------------------

if "prompt" not in st.session_state:
    st.session_state.prompt = DEFAULT_PROMPT

with st.expander("📝 Prompt", expanded=False):

    prompt = st.text_area(
        label="Prompt",
        key="prompt",
        height=700,
        label_visibility="collapsed",
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        if st.button("Reset Prompt"):
            st.session_state.prompt = DEFAULT_PROMPT
            st.rerun()

    with col2:
        st.caption(f"{len(prompt):,} characters")
        
# -----------------------------------------------------------------------------
# Sidebar
# -----------------------------------------------------------------------------

with st.sidebar:

    st.header("⚙ Settings")

    st.subheader("Generation")

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.0,
        step=0.1,
    )

    top_p = st.slider(
        "Top P",
        min_value=0.1,
        max_value=1.0,
        value=1.0,
        step=0.1,
    )

    max_tokens = st.number_input(
        "Max Tokens",
        min_value=512,
        max_value=32768,
        value=8192,
        step=512,
    )

    if st.session_state.results:
        st.divider()
        st.subheader("📂 Result List")
    
        groups = {}
    
        for idx, item in enumerate(st.session_state.results):
    
            filename = item["page"]["source_file"]
    
            if filename not in groups:
                groups[filename] = []
    
            groups[filename].append((idx, item))
            
            for filename in groups:
                groups[filename].sort(
                    key=lambda x: x[1]["page"]["page"]
                )
    
        for filename, pages in groups.items():
        
            with st.expander(f"📄 {filename}", expanded=True):
    
                for idx,page in pages:
    
                    if st.button(
                        f"Page {page['page']['page']}",
                        key=f"page_{idx}",
                        width="stretch",
                    ):
                        st.session_state.selected_page = idx
# -----------------------------------------------------------------------------
# Input
# -----------------------------------------------------------------------------

st.subheader("Input")

uploaded_files = st.file_uploader(
    "Select PDF / Images",
    type=[
        "pdf",
        "jpg",
        "jpeg",
        "png",
        "bmp",
        "tif",
        "tiff",
    ],
    accept_multiple_files=True,
)

run = st.button(
    "🚀 Run",
    width="stretch",
)

if run:
    start_time = time.time()
    
    st.session_state.results = []
    st.session_state.selected_page = 0
    
    if not uploaded_files:
        st.warning("파일을 선택하세요.")
        st.stop()

    # input 폴더 초기화
    if INPUT_DIR.exists():
        shutil.rmtree(INPUT_DIR)

    INPUT_DIR.mkdir(exist_ok=True)

    # 업로드 파일 저장
    saved_files = []

    for file in uploaded_files:

        save_path = INPUT_DIR / file.name

        with open(save_path, "wb") as f:
            f.write(file.getbuffer())

        saved_files.append(save_path)

    st.success(f"{len(saved_files)}개 파일 저장 완료")

    # preprocess
    preprocessor = Preprocessor(
        temp_dir=TEMP_DIR,
        output_dir=OUTPUT_DIR,
    )

    preprocessor.clear()

    pages = []

    for file in saved_files:

        pages.extend(
            preprocessor.process(file)
        )

    st.success(f"{len(pages)}개 페이지 생성 완료")

    api = QwenAPI()

    progress = st.progress(0)

    total = len(pages)

    for idx, page in enumerate(pages):

        result = api.inference(
            image_path=page["image_path"],
            prompt=prompt,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
        )

        page["output_json"].parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with open(
            page["output_json"],
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                result["result"],
                f,
                ensure_ascii=False,
                indent=4,
            )

        st.session_state.results.append(
            {
                "page": page,
                "result": result,
            }
        )

        progress.progress((idx + 1) / total)
        
    st.session_state.selected_page = 0
    elapsed = time.time() - start_time

    st.success(
        f"Inference Complete ({elapsed:.2f} sec)"
    )
    
st.divider()

# -----------------------------------------------------------------------------
# Result
# -----------------------------------------------------------------------------

if st.session_state.results:
    
    st.divider()
    
    if st.session_state.selected_page >= len(st.session_state.results):
        st.session_state.selected_page = 0
                      
    selected = st.session_state.results[
        st.session_state.selected_page
    ]            
    page_info = selected["page"]
    selected_result = selected["result"]["result"]

    left, right = st.columns([1, 1])

    # --------------------------------------------------------
    # Original Image
    # --------------------------------------------------------

    with left:

        st.subheader("Original Image")

        st.image(
            str(page_info["image_path"]),
            width="stretch",
        )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    with right:

        st.subheader("Header")

        header = selected_result.get("header", {})

        if isinstance(header, dict):

            for key, value in header.items():
                st.write(f"**{key}** : {value}")

        st.divider()

        st.subheader("Tables")

        tables = selected_result.get("tables", [])

        for table in tables:

            st.markdown(f"### {table.get('name','')}")

            rows = table.get("rows", [])
            columns = table.get("columns", [])

            if rows:

                if columns:

                    fixed_rows = []

                    for row in rows:

                        row = list(row)

                        # 부족하면 빈 문자열 추가
                        if len(row) < len(columns):
                            row.extend([""] * (len(columns) - len(row)))

                        # 많으면 잘라냄
                        elif len(row) > len(columns):
                            row = row[:len(columns)]

                        fixed_rows.append(row)

                    df = pd.DataFrame(
                        fixed_rows,
                        columns=columns,
                    )

                else:

                    df = pd.DataFrame(rows)

                st.dataframe(
                    df,
                    width="stretch",
                )

        st.divider()

        with st.expander("Raw JSON"):

            json_str = json.dumps(
                selected_result,
                ensure_ascii=False,
                indent=4,
            )

            st.code(
                json_str,
                language="json",
            )
            
        usage = selected["result"]["usage"]

        st.divider()

        st.subheader("Token Usage")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Prompt",
            usage["prompt_tokens"],
        )

        c2.metric(
            "Completion",
            usage["completion_tokens"],
        )

        c3.metric(
            "Total",
            usage["total_tokens"],
        )
        
        st.download_button(
            label="Download JSON",
            data=json.dumps(
                selected_result,
                ensure_ascii=False,
                indent=4,
            ),
            file_name=page_info["output_json"].name,
            mime="application/json",
        )