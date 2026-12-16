# DeepFaceLab GUI Studio

[English](#english) · [Русский](#русский) · **[Portable — Boosty](https://boosty.to/neurogen)**

## English

DeepFaceLab GUI Studio is a Windows interface for the original TensorFlow trainer in **DeepAscension 1.0.1**. It guides you through frame extraction, face alignment, XSeg masks, training, DFM export for supported models, merging and MP4 encoding.

**GitHub hosts the Classic GUI source code only.** All ready-to-run Portable builds are distributed exclusively through [Neurogen on Boosty](https://boosty.to/neurogen). The dual-trainer edition includes Classic and Torch with separate Python environments.

![Classic GUI showing the source and destination video panels](docs/classic.png)

### Run Classic from source

You need an existing DeepAscension 1.0.1 installation with Python 3.7, PyQt5, TensorFlow, FFmpeg and `_internal/setenv.bat`. The repository contains the GUI, launcher, translations and interface assets. The training engine, runtimes and model weights come from your installation.

1. Back up your project. Clone this repository or select **Code → Download ZIP** and extract the source.
2. Copy the `_internal` folder and `DeepAscension Studio (Classic).bat` into the DeepAscension root, next to `workspace`. Merge the folders, keeping the existing engine files. Check that `classic_gui` sits alongside `_internal/DeepFaceLab/main.py`.
3. Run **DeepAscension Studio (Classic).bat**. Select your language in the top bar. Press **F1** for help with the current step.

Choose the source video (SRC) and destination video (DST). Check alignment and masks before training. Answer the original trainer’s prompts in the console and save the model before closing it. Frame extraction can clear the selected output folder.

### Classic or Torch?

| | Classic | Torch in Portable |
| --- | --- | --- |
| Best suited to | Continuing an existing DeepFaceLab project | Starting a new project on NVIDIA hardware |
| Environment | Python 3.7, TensorFlow, PyQt5 | Python 3.13, PyTorch 2.15, PySide6 |
| Training files | `.dat` and `.npy` | `.pt` |
| Training controls | Original console prompts | GUI settings, batch tuning and a low-VRAM mode |

Torch supports mixed precision, including BF16 on compatible GPUs. Reducing decoder memory use can leave room for a larger batch or higher resolution. Speed depends on the GPU, architecture and settings. Renaming a checkpoint does not convert it. Keep the original training files when exporting a `.dfm` for inference.

The interface supports English, Russian, French, Brazilian Portuguese, Spanish, German, Arabic and Chinese. Console messages follow the underlying tools. Use trusted checkpoints and media you have permission to process.

### License

The GUI and launcher are distributed under [GPL-3.0](LICENSE). Based on [DeepFaceLab](https://github.com/iperov/DeepFaceLab) and DeepAscension 1.0.1. Neurogen’s changes dated 17 December 2026 include the interface, translations, guides, video preview and integration with the original DFL commands. Third-party components retain their own licenses.

---

## Русский

DeepFaceLab GUI Studio — интерфейс для Windows, который запускает классический тренер TensorFlow из **DeepAscension 1.0.1**. В нём можно извлечь кадры, выровнять лица, подготовить маски XSeg, обучить модель, экспортировать DFM для поддерживаемых архитектур, выполнить слияние и собрать MP4.

**На GitHub опубликованы только исходники интерфейса Classic.** Все готовые Portable-сборки распространяются исключительно через [Boosty Neurogen](https://boosty.to/neurogen). В сборке с двумя тренерами у Classic и Torch отдельные среды Python.

### Как запустить Classic из исходников

Понадобится установленный DeepAscension 1.0.1 с Python 3.7, PyQt5, TensorFlow, FFmpeg и `_internal/setenv.bat`. В репозитории есть код интерфейса, сценарий запуска, переводы и графические ресурсы. Движок, среды выполнения и веса моделей берутся из вашей установки.

1. Сделайте резервную копию проекта. Клонируйте репозиторий или выберите **Code → Download ZIP** и распакуйте исходники.
2. Скопируйте папку `_internal` и файл `DeepAscension Studio (Classic).bat` в корень DeepAscension рядом с `workspace`. Объедините папки, сохранив файлы движка. Проверьте, что папка `classic_gui` находится рядом с `_internal/DeepFaceLab/main.py`.
3. Запустите **DeepAscension Studio (Classic).bat**. Выберите язык в верхней панели. Клавиша **F1** открывает справку по текущему шагу.

Выберите исходное видео (SRC) и целевое видео (DST). Перед обучением проверьте выравнивание лиц и маски. На вопросы классического тренера отвечайте в консоли. Сохраните модель перед выходом. При извлечении кадров программа может очистить выбранную папку.

### Какой тренер выбрать

| | Classic | Torch в Portable |
| --- | --- | --- |
| Для каких задач | Продолжить существующий проект DeepFaceLab | Начать новый проект на NVIDIA |
| Среда | Python 3.7, TensorFlow, PyQt5 | Python 3.13, PyTorch 2.15, PySide6 |
| Файлы обучения | `.dat` и `.npy` | `.pt` |
| Настройки обучения | Стандартные вопросы в консоли | Настройки в GUI, подбор размера батча и режим экономии видеопамяти |

Torch поддерживает смешанную точность, включая BF16 на совместимых видеокартах. Экономия памяти декодера может позволить увеличить батч или разрешение. Скорость зависит от видеокарты, архитектуры и настроек. Переименование файла не конвертирует модель. При экспорте `.dfm` для инференса сохраняйте исходные файлы обучения.

Интерфейс доступен на русском, английском, французском, бразильском португальском, испанском, немецком, арабском и китайском. Язык консоли зависит от движка. Используйте доверенные веса и материалы, на обработку которых у вас есть разрешение.

### Лицензия

Интерфейс и сценарий запуска распространяются по [GPL-3.0](LICENSE). В основе проекта — [DeepFaceLab](https://github.com/iperov/DeepFaceLab) и DeepAscension 1.0.1. Изменения Neurogen от 17 декабря 2026 года включают интерфейс, переводы, справку, предпросмотр видео и запуск стандартных команд DFL. Для сторонних компонентов действуют лицензии их авторов.
