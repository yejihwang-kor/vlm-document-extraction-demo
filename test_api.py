from pathlib import Path

from api.qwen_api import QwenAPI
from core.preprocess import Preprocessor
from core.prompt import DEFAULT_PROMPT


def main():

    # 테스트할 파일
    input_file = Path("input/test.pdf")

    # PDF/Image -> JPG 변환
    preprocessor = Preprocessor(
        temp_dir="temp",
        output_dir="output",
    )

    preprocessor.clear()

    pages = preprocessor.process(input_file)

    # API
    api = QwenAPI()

    for page in pages:

        print("=" * 80)
        print(f"Processing : {page['image_path']}")

        result = api.inference(
            image_path=page["image_path"],
            prompt=DEFAULT_PROMPT,
        )

        # 결과 저장
        output_path = page["output_json"]

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        import json

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(
                result["result"],
                f,
                ensure_ascii=False,
                indent=4,
            )

        print(f"Saved : {output_path}")
        print(f"Model : {result['model']}")
        print(f"Tokens : {result['usage']['total_tokens']}")

    print("\nDone.")


if __name__ == "__main__":
    main()