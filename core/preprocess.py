from pathlib import Path
import shutil

import fitz
from PIL import Image


SUPPORTED_IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".tif",
    ".tiff",
}

SUPPORTED_DOCUMENT_EXTENSIONS = {
    ".pdf",
}


class Preprocessor:

    def __init__(
        self,
        temp_dir: Path,
        output_dir: Path,
        dpi: int = 300,
    ):
        self.temp_dir = Path(temp_dir)
        self.output_dir = Path(output_dir)
        self.dpi = dpi

        self.temp_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    def clear(self):
        """
        temp 폴더 초기화
        """

        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

        self.temp_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    def process(self, input_path: Path):

        input_path = Path(input_path)

        suffix = input_path.suffix.lower()

        if suffix in SUPPORTED_DOCUMENT_EXTENSIONS:
            return self._process_pdf(input_path)

        if suffix in SUPPORTED_IMAGE_EXTENSIONS:
            return self._process_image(input_path)

        raise ValueError(f"Unsupported file : {input_path}")

    def process_directory(self, folder_path: Path):

        image_list = []

        folder_path = Path(folder_path)

        for file in sorted(folder_path.iterdir()):

            if not file.is_file():
                continue

            suffix = file.suffix.lower()

            if (
                suffix not in SUPPORTED_IMAGE_EXTENSIONS
                and suffix not in SUPPORTED_DOCUMENT_EXTENSIONS
            ):
                continue

            image_list.extend(
                self.process(file)
            )

        return image_list

    def _process_pdf(self, pdf_path: Path):
    
        image_dir = self.temp_dir / pdf_path.stem
        image_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        json_dir = self.output_dir / pdf_path.stem
        json_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        doc = fitz.open(pdf_path)

        results = []

        for page_idx in range(len(doc)):

            page = doc.load_page(page_idx)

            pix = page.get_pixmap(
                dpi=self.dpi,
            )

            image_path = (
                image_dir /
                f"page_{page_idx + 1}.jpg"
            )

            pix.save(image_path)

            results.append(
                {
                    "source_file": pdf_path.name,
                    "page": page_idx + 1,
                    "image_path": image_path,
                    "output_json": json_dir / f"page_{page_idx + 1}.json",
                }
            )

        doc.close()

        return results

    def _process_image(self, image_path: Path):
    
        image_dir = self.temp_dir / image_path.stem
        image_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        json_dir = self.output_dir / image_path.stem
        json_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        output_image = image_dir / "page_1.jpg"

        image = Image.open(image_path)

        image = image.convert("RGB")

        image.save(
            output_image,
            quality=95,
        )

        return [
            {
                "source_file": image_path.name,
                "page": 1,
                "image_path": output_image,
                "output_json": json_dir / "page_1.json",
            }
        ]