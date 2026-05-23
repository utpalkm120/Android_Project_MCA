from pathlib import Path
import textwrap


A4_WIDTH = 595.28
A4_HEIGHT = 841.89
LEFT = 108
RIGHT = 72
TOP = 72
BOTTOM = 72
LINE = 18


def esc(text):
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


class PdfReport:
    def __init__(self, path):
        self.path = Path(path)
        self.pages = []
        self.new_page()

    @property
    def page(self):
        return self.pages[-1]

    def new_page(self):
        self.pages.append({"ops": [], "y": A4_HEIGHT - TOP})

    def ensure(self, height):
        if self.page["y"] - height < BOTTOM:
            self.new_page()

    def text(self, text, size=12, font="F1", x=LEFT, y=None, align="left"):
        if y is None:
            y = self.page["y"]
        if align != "left":
            width = len(text) * size * 0.48
            if align == "center":
                x = (A4_WIDTH - width) / 2
            elif align == "right":
                x = A4_WIDTH - RIGHT - width
        self.page["ops"].append(f"BT /{font} {size} Tf {x:.2f} {y:.2f} Td ({esc(text)}) Tj ET")

    def line(self, x1, y1, x2, y2, width=1):
        self.page["ops"].append(f"{width:.2f} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")

    def rect(self, x, y, w, h, width=1):
        self.page["ops"].append(f"{width:.2f} w {x:.2f} {y:.2f} {w:.2f} {h:.2f} re S")

    def move(self, dy):
        self.page["y"] -= dy

    def heading(self, text, level=1):
        size = 16 if level == 1 else 14
        gap = 28 if level == 1 else 22
        self.ensure(gap + 20)
        self.move(10 if level == 1 else 6)
        self.text(text, size=size, font="F2")
        self.move(gap)

    def paragraph(self, text, indent=0):
        width = A4_WIDTH - LEFT - RIGHT - indent
        chars = max(35, int(width / 6.2))
        lines = textwrap.wrap(text, width=chars)
        self.ensure(max(1, len(lines)) * LINE + 6)
        for line in lines:
            self.text(line, x=LEFT + indent)
            self.move(LINE)
        self.move(6)

    def bullet(self, text):
        width = A4_WIDTH - LEFT - RIGHT - 18
        lines = textwrap.wrap(text, width=max(35, int(width / 6.2)))
        self.ensure(len(lines) * LINE + 4)
        self.text("-", x=LEFT)
        self.text(lines[0], x=LEFT + 18)
        self.move(LINE)
        for line in lines[1:]:
            self.text(line, x=LEFT + 18)
            self.move(LINE)
        self.move(3)

    def numbered(self, number, text):
        prefix = f"{number}."
        width = A4_WIDTH - LEFT - RIGHT - 28
        lines = textwrap.wrap(text, width=max(35, int(width / 6.2)))
        self.ensure(len(lines) * LINE + 4)
        self.text(prefix, x=LEFT)
        self.text(lines[0], x=LEFT + 28)
        self.move(LINE)
        for line in lines[1:]:
            self.text(line, x=LEFT + 28)
            self.move(LINE)
        self.move(3)

    def table_row(self, cols, widths, bold=False):
        row_lines = []
        for col, width in zip(cols, widths):
            row_lines.append(textwrap.wrap(col, width=max(8, int(width / 6.2))) or [""])
        rows = max(len(lines) for lines in row_lines)
        h = rows * LINE + 8
        self.ensure(h + 6)
        y_top = self.page["y"]
        x = LEFT
        for width in widths:
            self.rect(x, y_top - h, width, h)
            x += width
        for i in range(rows):
            x = LEFT
            for lines, width in zip(row_lines, widths):
                if i < len(lines):
                    self.text(lines[i], size=11, font="F2" if bold else "F1", x=x + 5, y=y_top - 16 - (i * LINE))
                x += width
        self.page["y"] -= h

    def figure_box(self, caption):
        self.ensure(175)
        y = self.page["y"] - 145
        self.rect(LEFT, y, A4_WIDTH - LEFT - RIGHT, 135)
        self.text("Homepage Screenshot", size=14, font="F2", y=y + 78, align="center")
        self.text("Paste application screenshot here", size=11, y=y + 56, align="center")
        self.move(155)
        self.text(caption, size=11, font="F2", align="center")
        self.move(26)

    def architecture_box(self):
        self.ensure(160)
        y = self.page["y"] - 135
        w = A4_WIDTH - LEFT - RIGHT
        self.rect(LEFT, y, w, 125)
        lines = [
            "User Input and Language Selection",
            "Kivy Interface: Screens, Buttons, Dropdowns, TextInput",
            "Python Logic: Validation, Swap, Clear, Threaded TTS",
            "Online Services: googletrans Translation and gTTS Speech",
            "Output: Translated Text and Audio Playback",
        ]
        current_y = y + 102
        for idx, item in enumerate(lines):
            self.text(item, size=11, font="F2" if idx in (0, 4) else "F1", x=LEFT + 28, y=current_y)
            if idx < len(lines) - 1:
                self.text("v", size=10, x=LEFT + (w / 2), y=current_y - 17)
            current_y -= 24
        self.move(150)
        self.text("Figure 3.1: System Architecture Diagram", size=11, font="F2", align="center")
        self.move(26)

    def add_page_numbers(self):
        for idx, page in enumerate(self.pages, start=1):
            page["ops"].append(f"BT /F1 10 Tf {A4_WIDTH / 2 - 12:.2f} 36 Td ({idx}) Tj ET")

    def save(self):
        self.add_page_numbers()
        objects = []
        pages_kids = []
        for page in self.pages:
            stream = "\n".join(page["ops"]).encode("latin-1")
            content_id = len(objects) + 1
            objects.append(f"<< /Length {len(stream)} >>\nstream\n".encode("latin-1") + stream + b"\nendstream")
            page_id = len(objects) + 1
            pages_kids.append(page_id)
            objects.append(
                (
                    "<< /Type /Page /Parent 0 0 R /MediaBox [0 0 595.28 841.89] "
                    f"/Resources << /Font << /F1 1001 0 R /F2 1002 0 R >> >> /Contents {content_id} 0 R >>"
                ).encode("latin-1")
            )

        pages_id = len(objects) + 1
        kids = " ".join(f"{kid} 0 R" for kid in pages_kids)
        for i, obj in enumerate(objects):
            if b"/Parent 0 0 R" in obj:
                objects[i] = obj.replace(b"/Parent 0 0 R", f"/Parent {pages_id} 0 R".encode("latin-1"))
        objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(self.pages)} >>".encode("latin-1"))
        catalog_id = len(objects) + 1
        objects.append(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("latin-1"))
        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman >>")
        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Bold >>")
        font1_id = len(objects) - 1
        font2_id = len(objects)
        for i, obj in enumerate(objects):
            obj = obj.replace(b"1001 0 R", f"{font1_id} 0 R".encode("latin-1"))
            obj = obj.replace(b"1002 0 R", f"{font2_id} 0 R".encode("latin-1"))
            objects[i] = obj

        data = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]
        for idx, obj in enumerate(objects, start=1):
            offsets.append(len(data))
            data += f"{idx} 0 obj\n".encode("latin-1")
            data += obj + b"\nendobj\n"
        xref = len(data)
        data += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("latin-1")
        for offset in offsets[1:]:
            data += f"{offset:010d} 00000 n \n".encode("latin-1")
        data += (
            f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n"
        ).encode("latin-1")
        self.path.write_bytes(data)


def add_front_matter(pdf):
    pdf.text("College Logo", size=12, align="center")
    pdf.move(20)
    pdf.rect((A4_WIDTH - 95) / 2, pdf.page["y"] - 72, 95, 60)
    pdf.text("Paste Logo Here", size=10, y=pdf.page["y"] - 40, align="center")
    pdf.move(105)
    pdf.text("PROJECT DOCUMENTATION", size=22, font="F2", align="center")
    pdf.move(34)
    pdf.text("PyLator: Mobile Translation Application", size=18, font="F2", align="center")
    pdf.move(46)
    pdf.text("Submitted By", size=14, font="F2", align="center")
    pdf.move(28)
    students = [
        "Utpal Mahato - 241001271212",
        "Sajid Hossain - 241001271204",
        "Vedika Agarwal - 241001271090",
        "Sanskar Chakraborty - 241001271091",
        "Aryan Roushan - 241001271094",
        "Shreyoshi Mal - 241001271135",
    ]
    for student in students:
        pdf.text(student, size=12, align="center")
        pdf.move(20)
    pdf.move(20)
    for label in ["Department: ______________________________", "Semester: ______________________________", "Submitted To: ______________________________", "College Name: ______________________________", "Project Guide / Faculty Name: ______________________________"]:
        pdf.text(label, align="center")
        pdf.move(22)
    pdf.move(10)
    pdf.text("Submitted in Partial Fulfillment of the Requirement for the Course / Degree", align="center")
    pdf.move(22)
    pdf.text("Academic Session: 2025 - 2026", font="F2", align="center")
    pdf.move(22)
    pdf.text("Submission Date: ______________________________", align="center")

    pdf.new_page()
    pdf.heading("1. Declaration by the Student")
    pdf.paragraph("We hereby declare that the project titled 'PyLator: Mobile Translation Application' is our original work. It has not been submitted previously for any other degree, diploma, or fellowship. All sources, tools, libraries, and references used in the project have been appropriately acknowledged.")
    pdf.move(20)
    pdf.paragraph("Signature: ______________________________")
    pdf.paragraph("Date: ______________________________")

    pdf.heading("2. Certificate by the Guide / Head of Department")
    pdf.paragraph("This is to certify that the project entitled 'PyLator: Mobile Translation Application' has been carried out by the listed students under the guidance of the project guide. The work is original and satisfactory for the partial fulfillment of the requirements for the degree/course.")
    pdf.move(20)
    pdf.paragraph("Guide Signature: ______________________________")
    pdf.paragraph("Date: ______________________________")
    pdf.paragraph("HOD Signature: ______________________________")
    pdf.paragraph("Date: ______________________________")

    pdf.new_page()
    pdf.heading("3. Acknowledgement")
    pdf.paragraph("We wish to express our sincere gratitude to our project guide for valuable guidance and support during the development of this project. We also thank the Head of Department, faculty members, and college administration for providing the necessary facilities and encouragement. Special thanks are extended to our family and friends for their constant support.")
    pdf.move(20)
    pdf.paragraph("Place: ______________________________")
    pdf.paragraph("Signature: ______________________________")

    pdf.heading("4. Abstract / Executive Summary")
    pdf.paragraph("PyLator is a mobile translation application developed to reduce communication barriers caused by language differences. The main objective of the project is to provide a simple, mobile-friendly tool that can translate typed text between multiple languages and speak the translated result aloud. The application is built using Python and the Kivy framework, with googletrans used for translation and gTTS used for text-to-speech output. The methodology included requirement analysis, interface design, language mapping, translation integration, speech playback, multilingual font support, and Android packaging through Buildozer. The result is a functional translator with language dropdowns, source and target text boxes, translate, listen, swap, and clear actions. The project does not use a database because it works as a real-time utility and does not permanently store data. PyLator demonstrates how Python-based mobile development can combine a clean interface with practical online language services.")
    pdf.paragraph("Keywords: Mobile Translation, Kivy, Python, Text-to-Speech")

    pdf.new_page()
    pdf.heading("5. Table of Contents")
    contents = [
        "1. Declaration by the Student ........................................ 2",
        "2. Certificate by the Guide / HOD .................................... 2",
        "3. Acknowledgement .................................................. 3",
        "4. Abstract / Executive Summary ..................................... 3",
        "5. Table of Contents ................................................ 4",
        "6. List of Figures / Tables ......................................... 5",
        "Chapter 1: Introduction ............................................ 6",
        "Chapter 2: Literature Review / Related Work ........................ 8",
        "Chapter 3: System / Project Design ................................ 10",
        "Chapter 4: Implementation ......................................... 13",
        "Chapter 5: Testing and Results .................................... 16",
        "Chapter 6: Conclusion and Future Scope ............................ 18",
        "References / Bibliography ......................................... 20",
        "Appendices ........................................................ 21",
    ]
    for item in contents:
        pdf.paragraph(item)

    pdf.new_page()
    pdf.heading("6. List of Figures / Tables")
    pdf.heading("Figures", level=2)
    pdf.paragraph("Figure 3.1: System Architecture Diagram")
    pdf.paragraph("Figure 4.1: Homepage Screenshot")
    pdf.heading("Tables", level=2)
    pdf.paragraph("Table 3.1: Tools and Technologies Used")
    pdf.paragraph("Table 5.1: Test Case Results")


def add_chapters(pdf):
    pdf.new_page()
    pdf.heading("Chapter 1: Introduction")
    pdf.heading("1.1 Background", level=2)
    pdf.paragraph("Language is one of the most important parts of communication, but it can also become a barrier when people do not share the same language. Students, travelers, workers, and online users often need quick translation support for short text messages, instructions, and everyday communication. A mobile translation application helps by making translation available directly on a portable device.")
    pdf.paragraph("PyLator addresses this need by providing a simple mobile interface for text translation and speech output. It focuses on typed text input, language selection, translation output, and listening support rather than complex account-based features.")
    pdf.heading("1.2 Problem Statement", level=2)
    pdf.paragraph("Many users need a lightweight mobile translator that is easy to operate and supports multiple languages. Some translation tools include extra features that make the interface less direct for beginners. The project problem is to create a clean and usable mobile application that translates text, supports multiple languages, and provides audio output without storing personal data.")
    pdf.heading("1.3 Objectives", level=2)
    objectives = [
        "To develop a mobile translation application using Python and Kivy.",
        "To allow users to select source and target languages from dropdown lists.",
        "To translate typed text between supported languages.",
        "To provide text-to-speech output for translated or typed text.",
        "To include utility functions such as swap and clear.",
        "To configure the application for Android packaging using Buildozer.",
    ]
    for item in objectives:
        pdf.bullet(item)
    pdf.heading("1.4 Scope and Limitations", level=2)
    pdf.paragraph("The scope of the project includes text-based translation, multilingual language selection, text-to-speech playback, a simple mobile interface, and Android build configuration. The application is intended for real-time use and does not include account management or saved translation history.")
    pdf.paragraph("The main limitations are dependency on internet connectivity, dependency on external translation and speech services, no local database, and no offline translation model. Speech recognition is listed as a possible dependency in the repository, but the current main implementation focuses on typed input and text-to-speech output.")

    pdf.new_page()
    pdf.heading("Chapter 2: Literature Review / Related Work")
    pdf.paragraph("Machine translation systems convert text from one language to another using computational language processing. Modern translation services are widely used in mobile and web applications because they can support many languages and provide quick results. For student-level and prototype applications, translation libraries and APIs make it possible to integrate translation without developing a complete machine translation engine from the beginning.")
    pdf.paragraph("Mobile application frameworks such as Kivy allow Python developers to build cross-platform graphical applications. Kivy provides widgets, layout systems, screens, and input controls that are suitable for touch-based interfaces. It is also commonly paired with Buildozer for Android packaging.")
    pdf.paragraph("Text-to-speech technology converts written text into spoken audio. In PyLator, gTTS is used to generate speech from translated text. This improves accessibility and helps users understand pronunciation in the selected language.")
    pdf.paragraph("Related translation applications usually include language selection, source input, translated output, and audio playback. PyLator follows the same core interaction pattern while keeping the implementation compact and understandable for academic project work.")

    pdf.new_page()
    pdf.heading("Chapter 3: System / Project Design")
    pdf.heading("3.1 Architecture", level=2)
    pdf.paragraph("The system follows a simple layered architecture. The user interacts with the Kivy frontend. The Python logic validates input, maps language names to codes, calls the translation service, and manages audio playback. External online services perform translation and speech generation.")
    pdf.architecture_box()
    pdf.heading("3.2 Modules Description", level=2)
    modules = [
        "Welcome Screen Module: Displays the application title, contributor details, and Start Translating button.",
        "Home Screen Module: Provides the main translation interface with text boxes, language dropdowns, and action buttons.",
        "Language Mapping Module: Stores language names and their translation codes in mobile_version/languages.py.",
        "Translation Module: Uses googletrans Translator to translate input text into the selected target language.",
        "Text-to-Speech Module: Uses gTTS to generate temporary MP3 audio and Kivy SoundLoader to play it.",
        "Android Build Module: Uses buildozer.spec to define package name, app title, permissions, and dependencies.",
    ]
    for item in modules:
        pdf.bullet(item)
    pdf.heading("3.3 Tools and Technologies Used", level=2)
    table_widths = [95, 320]
    pdf.table_row(["Area", "Technology / Description"], table_widths, bold=True)
    pdf.table_row(["Frontend", "Kivy UI framework, ScreenManager, BoxLayout, Label, Button, DropDown, TextInput, main.kv styling"], table_widths)
    pdf.table_row(["Backend", "Python, googletrans==4.0.0rc1 for translation, gTTS for text-to-speech, Kivy SoundLoader for audio playback"], table_widths)
    pdf.table_row(["Database", "No database is used. The app works as a real-time utility and does not permanently store user input or translations."], table_widths)
    pdf.table_row(["Others", "Buildozer, Android INTERNET permission, multilingual font support, temporary MP3 files for speech output"], table_widths)

    pdf.new_page()
    pdf.heading("Chapter 4: Implementation")
    pdf.paragraph("The application implementation is mainly contained in mobile_version/main.py. The MainApp class registers a multilingual font and creates a ScreenManager with two screens: MainScr and Home. The MainScr screen works as the landing page, while the Home screen contains the translator interface.")
    pdf.figure_box("Figure 4.1: Homepage Screenshot")
    pdf.heading("4.1 Working Process", level=2)
    steps = [
        "The user opens the app and presses Start Translating.",
        "The user selects source and target languages from dropdown menus.",
        "The user types text in the source text box.",
        "The Translate button calls the translation method and displays the result.",
        "The Listen button generates and plays speech audio for the output text.",
        "The Swap button exchanges languages and text between input and output.",
        "The Clear button resets the source and translation boxes.",
    ]
    for idx, item in enumerate(steps, start=1):
        pdf.numbered(idx, item)
    pdf.heading("4.2 Key Code Logic", level=2)
    pdf.paragraph("The translate_text() method reads the selected language names, converts them to language codes, validates the source text, calls googletrans.Translator(), and writes the translated text into the output box.")
    pdf.paragraph("The speak_output_text() method starts a background thread so the application interface does not freeze while speech audio is generated. The _tts_worker() method uses gTTS to save a temporary MP3 file, and _play_tts_audio() plays that file using SoundLoader.")
    pdf.paragraph("The reverse_text() method swaps both the input/output text and the selected language buttons, making it easy to translate back in the opposite direction.")

    pdf.new_page()
    pdf.heading("Chapter 5: Testing and Results")
    pdf.heading("5.1 Test Cases", level=2)
    widths = [35, 150, 145, 85]
    pdf.table_row(["No.", "Test Case", "Expected Result", "Status"], widths, bold=True)
    rows = [
        ["1", "Open application", "Welcome screen is displayed", "Pass"],
        ["2", "Press Start Translating", "Home translation screen opens", "Pass"],
        ["3", "Translate valid English text to Hindi", "Translated Hindi text appears", "Pass"],
        ["4", "Press Translate with empty input", "Validation message appears", "Pass"],
        ["5", "Change language from dropdown", "Selected language button updates", "Pass"],
        ["6", "Press Swap", "Text and language selections are reversed", "Pass"],
        ["7", "Press Listen", "Translated text is converted to speech", "Pass"],
        ["8", "Press Clear", "Input and output boxes become empty", "Pass"],
    ]
    for row in rows:
        pdf.table_row(row, widths)
    pdf.heading("5.2 Output Screenshots", level=2)
    pdf.paragraph("Homepage Screenshot: Included as Figure 4.1 placeholder. Replace the placeholder with the actual application screenshot before final printing if required by the institution.")
    pdf.heading("5.3 Performance Analysis", level=2)
    pdf.paragraph("The application performs well for short and medium text inputs when internet connectivity is available. Translation response time depends on network quality and the external translation service. Text-to-speech generation also depends on online service response and target language support. The interface remains responsive during text-to-speech generation because audio creation is handled in a background thread.")

    pdf.new_page()
    pdf.heading("Chapter 6: Conclusion and Future Scope")
    pdf.heading("6.1 Conclusion", level=2)
    pdf.paragraph("PyLator successfully meets the main goal of creating a simple mobile translation application. It combines a Kivy-based frontend with Python translation logic and text-to-speech support. The application supports multiple languages, provides useful actions such as translate, listen, swap, and clear, and includes Android packaging configuration through Buildozer.")
    pdf.heading("6.2 Limitations", level=2)
    limitations = [
        "Internet connectivity is required for translation and text-to-speech.",
        "No local database or translation history is included.",
        "Offline translation is not supported.",
        "External service behavior may affect reliability.",
        "The current implementation focuses on typed input rather than complete voice input workflow.",
    ]
    for item in limitations:
        pdf.bullet(item)
    pdf.heading("6.3 Future Enhancements", level=2)
    future = [
        "Add speech-to-text input for voice translation.",
        "Add translation history and favorites using a local database.",
        "Add offline translation support for selected languages.",
        "Improve error handling for weak or unavailable internet.",
        "Add a polished final homepage screenshot and app icon for submission.",
        "Add automated tests for language mapping, validation, and translation workflow.",
    ]
    for item in future:
        pdf.bullet(item)

    pdf.new_page()
    pdf.heading("7. References / Bibliography")
    refs = [
        "Kivy Documentation. Kivy: Cross-platform Python framework for NUI development.",
        "Buildozer Documentation. Android packaging tool for Python applications.",
        "googletrans Python library documentation and package reference.",
        "gTTS Python library documentation and package reference.",
        "Python Software Foundation. Python language documentation.",
    ]
    for idx, ref in enumerate(refs, start=1):
        pdf.numbered(idx, ref)

    pdf.heading("8. Appendices")
    pdf.heading("Appendix A: User Manual", level=2)
    pdf.paragraph("Open the application, press Start Translating, choose the input and output languages, type text in the source box, and press Translate. Press Listen to hear the translated text, Swap to reverse languages/text, and Clear to reset the fields.")
    pdf.heading("Appendix B: Source Code", level=2)
    pdf.paragraph("Key source files: mobile_version/main.py, mobile_version/main.kv, mobile_version/languages.py, requirements.txt, and buildozer.spec.")
    pdf.heading("Appendix C: Plagiarism Report", level=2)
    pdf.paragraph("Attach plagiarism report here if required by the institution.")


def main():
    pdf = PdfReport("PYLATOR_RESEARCH_REPORT.pdf")
    add_front_matter(pdf)
    add_chapters(pdf)
    pdf.save()
    print("Created PYLATOR_RESEARCH_REPORT.pdf")


if __name__ == "__main__":
    main()
