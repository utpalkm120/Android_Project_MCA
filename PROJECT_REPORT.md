# Project Report: PyLator Mobile Translation Application

## Problem Background

Language differences often create communication barriers in education, travel, daily interaction, and online collaboration. Many users need a simple mobile tool that can quickly translate typed text from one language to another without requiring complex setup. A translation application is especially useful when it provides a clean interface, supports common languages, and can speak translated text aloud for better pronunciation and accessibility.

PyLator is a mobile translation application developed using Python and Kivy. It allows users to enter source text, choose input and output languages, translate the text, listen to the result using text-to-speech, swap languages, and clear the interface. The project is designed as a mobile-friendly version of a translation tool and is configured for Android packaging using Buildozer.

## Objectives

- To design and develop a mobile translation application with a simple and user-friendly interface.
- To allow users to translate text between multiple supported languages.
- To provide language selection through dropdown controls.
- To support text-to-speech so translated text can be listened to.
- To provide basic utility actions such as swapping source/output text and clearing text boxes.
- To prepare the project for Android deployment using Buildozer.

## Methodology

The project follows a practical application-development approach:

1. Requirement analysis was done to identify the main features required in a mobile translator: text input, language selection, translation output, speech playback, and clear navigation.
2. The frontend interface was developed with Kivy widgets such as `ScreenManager`, `BoxLayout`, `Label`, `Button`, `DropDown`, and `TextInput`.
3. A separate language dictionary was created in `mobile_version/languages.py` to map language names to language codes.
4. Translation functionality was implemented using the `googletrans` library.
5. Text-to-speech functionality was implemented using `gTTS`, with temporary MP3 files generated and played through Kivy's audio system.
6. Custom font registration was added to improve multilingual text rendering for scripts such as Hindi, Bengali, Arabic, and other non-Latin languages.
7. Buildozer configuration was prepared to package the application for Android with required permissions and dependencies.

## Key Findings / Results

- The application successfully provides a mobile-friendly translation workflow.
- Users can select source and target languages from a predefined list of supported languages.
- The default workflow translates English text into Hindi, but users can change both languages.
- The swap feature allows quick reversal of input/output languages and text.
- The listen feature converts translated text into speech using `gTTS`.
- The clear feature resets both input and output fields.
- The project does not require a local database because it does not store user data permanently.
- Android deployment is supported through `buildozer.spec`, with internet permission enabled for online translation and text-to-speech services.

## Homepage Screenshot

Homepage Screenshot: ______________________________

> Paste or attach the application homepage screenshot here when preparing the final printed/submitted report.

## Technology Stack

Frontend: Kivy UI framework, Kivy widgets, `main.kv`, custom styled buttons/text inputs, portrait mobile layout.

Backend: Python, `googletrans==4.0.0rc1` for translation, `gTTS` for text-to-speech, Kivy `SoundLoader` for audio playback.

Database: No database is used. The application works as a real-time translation utility and does not permanently store user input, translations, or accounts.

Others: Buildozer for Android packaging, Android internet permission, multilingual font support through Nirmala/Noto font fallback, temporary MP3 generation for speech output.

## Implementation

The application starts from `mobile_version/main.py`. The `MainApp` class registers the application font and creates a `ScreenManager` with two screens:

- `MainScr`: the welcome screen that displays the project name, contributor details, and a button to start translating.
- `Home`: the main translation screen where users type text, choose languages, translate, listen, swap, and clear data.

The `Home` screen creates the main interface programmatically. It includes language dropdowns, input and output text boxes, and action buttons for translation, listening, swapping, and clearing. The language dropdown values come from `mobile_version/languages.py`, where each language name is mapped to its corresponding translation code.

When the user presses the Translate button, the `translate_text()` method reads the selected languages, validates the input, calls `googletrans.Translator()`, and displays the translated result in the output box. If the user presses Listen, the `speak_output_text()` method starts a background thread so the interface remains responsive. The worker function uses `gTTS` to create a temporary MP3 file, and `_play_tts_audio()` plays it through Kivy's audio system.

The UI style is supported by `mobile_version/main.kv`, which sets the background color and applies the registered font to labels, buttons, and text inputs. The project dependencies are listed in `requirements.txt`, and Android packaging settings are defined in `buildozer.spec`.

## Conclusion

PyLator achieves the core goal of providing a simple mobile translation application. It combines a Kivy-based frontend with online translation and text-to-speech services, supports multiple languages, and includes Android packaging configuration. The project can be improved further by adding offline translation support, speech-to-text input, translation history, favorites, and stronger error handling for poor internet connectivity.
