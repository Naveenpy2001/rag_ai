import logging
import pymupdf

from app.domain.repositories.pdf_extractor import PDFExtractor

logger = logging.getLogger(__name__)


class PDFExtractionError(Exception):
    pass


class PyMuPDFExtractor(PDFExtractor):

    def extract_pages(
        self,
        pdf_bytes: bytes,
    ) -> list[tuple[int, str]]:

        try:
            pages = []

            with pymupdf.open(
                stream=pdf_bytes,
                filetype="pdf",
            ) as pdf:

                if pdf.is_encrypted:
                    raise PDFExtractionError(
                        "Password-protected PDFs are not supported."
                    )

                for page_number, page in enumerate(pdf, start=1):

                    text = page.get_text("text").strip()

                    if text:
                        pages.append((page_number, text))

            if not pages:
                raise PDFExtractionError(
                    "No readable text found in PDF."
                )

            return pages

        except PDFExtractionError:
            raise

        except Exception as exc:
            logger.exception("PDF extraction failed")

            raise PDFExtractionError(
                f"PDF extraction failed: {type(exc).__name__}: {exc}"
            ) from exc