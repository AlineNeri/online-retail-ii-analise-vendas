from pathlib import Path
import shutil
import tempfile
from urllib.request import Request, urlopen
from zipfile import ZipFile


PROJECT_DIR = Path(__file__).resolve().parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
SOURCE_FILE = RAW_DIR / "online_retail_II.xlsx"
SOURCE_URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
ARCHIVE_MEMBER = "online_retail_II.xlsx"


def download_source_data():
    if SOURCE_FILE.is_file() and SOURCE_FILE.stat().st_size > 0:
        print(f"Arquivo de origem já existe: {SOURCE_FILE}")
        return SOURCE_FILE

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(dir=RAW_DIR) as temporary_directory:
        temporary_path = Path(temporary_directory)
        archive_path = temporary_path / "online_retail_ii.zip"
        workbook_path = temporary_path / ARCHIVE_MEMBER
        request = Request(
            SOURCE_URL,
            headers={"User-Agent": "sales-analysis-portfolio/1.0"},
        )

        with (
            urlopen(request, timeout=120) as response,
            archive_path.open("wb") as archive_file,
        ):
            shutil.copyfileobj(response, archive_file)

        with ZipFile(archive_path) as archive:
            if ARCHIVE_MEMBER not in archive.namelist():
                raise ValueError(f"O arquivo {ARCHIVE_MEMBER} não está no pacote oficial.")

            with (
                archive.open(ARCHIVE_MEMBER) as source,
                workbook_path.open("wb") as target,
            ):
                shutil.copyfileobj(source, target)

        if workbook_path.stat().st_size == 0:
            raise ValueError("O arquivo de dados baixado está vazio.")

        workbook_path.replace(SOURCE_FILE)

    print(f"Dados UCI salvos em: {SOURCE_FILE}")
    return SOURCE_FILE


if __name__ == "__main__":
    download_source_data()
