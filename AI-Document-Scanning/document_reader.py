from pypdf import PdfReader
from pptx import Presentation
from docx import Document
from PIL import Image
import pytesseract
import os

if os.name == "nt":
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
else:
    pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"

def read_pdf(file_path):
    text:str = ""
    reader = PdfReader(file_path)
    
    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"
    return text


def read_ppt(file_path):
    text = ""
    ppt = Presentation(file_path)

    for slide in ppt.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                text += shape.text + "\n"

    return text


def read_txt(file_path):
    with open(file_path) as file:
        return file.read()


def read_word(file_path):
    text = ""
    doc = Document(file_path)

    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"

    return text


# def read_image(file_path):
#     image = Image.open(file_path)
#     return pytesseract.image_to_string(image)

def read_image(file_path):
    image = Image.open(file_path).convert("RGB")

    image = image.resize(
        (image.width * 2, image.height * 2),
        Image.Resampling.LANCZOS
    )

    return pytesseract.image_to_string(
        image,
        config="--psm 3"
    )