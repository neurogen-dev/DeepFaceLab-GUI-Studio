# DeepFaceLab GUI Studio

[English](#english) · [Русский](#русский) · **[Portable — Boosty](https://boosty.to/neurogen)**

## English

DeepFaceLab GUI Studio is a Windows interface for the original TensorFlow trainer in **DeepAscension 1.0.1**. It guides you through frame extraction, face alignment, XSeg masks, training, DFM export for supported models, merging and MP4 encoding.

**GitHub hosts the Classic GUI source code only.** All ready-to-run Portable builds are distributed exclusively through [Neurogen on Boosty](https://boosty.to/neurogen). The dual-trainer edition includes Classic and Torch with separate Python environments.

![Classic GUI showing the source and destination video panels](docs/classic.png)

### Install on Windows x64

Use **PowerShell** in the repository root, the directory containing this README. There is no compilation step. Choose one setup.

| Goal | What to use |
| --- | --- |
| Train with your existing Classic projects | A — use DeepAscension's own Python and dependencies |
| Edit the GUI, test languages or preview the layout | B — install Python and Qt in a separate environment |
| Assemble your own Classic training environment | C — start with B, then add the external engine, weights and TensorFlow |

Get the source with [Git for Windows](https://git-scm.com/download/win) or use **Code → Download ZIP**, extract the archive and open PowerShell in the extracted folder.

```powershell
git clone https://github.com/neurogen-dev/DeepFaceLab-GUI-Studio.git
cd DeepFaceLab-GUI-Studio
```

#### A. Existing DeepAscension 1.0.1 installation

Use a **backup copy** in a short writable path, for example `D:\DFL`. The [upstream DeepAscension project](https://github.com/Cxsmo-ai/DeepAscension) identifies the required base version. Its Git checkout alone does not supply `main.py`, the Python runtime or weights. A stock DeepFaceLab checkout may use different command options.

The commands below copy only this GUI and its launcher. Existing files of the same name are overwritten. Skip the pip steps in B and C for this setup.

```powershell
$DFL = 'D:\DFL'
foreach ($file in '_internal\setenv.bat','_internal\python_common\python.exe','_internal\DeepFaceLab\main.py') {
    if (!(Test-Path -LiteralPath (Join-Path $DFL $file) -PathType Leaf)) { throw "Missing $file" }
}
Copy-Item -LiteralPath '.\_internal\DeepFaceLab\classic_gui' -Destination "$DFL\_internal\DeepFaceLab" -Recurse -Force -ErrorAction Stop
Copy-Item -LiteralPath '.\DeepAscension Studio (Classic).bat' -Destination $DFL -Force -ErrorAction Stop
& "$DFL\DeepAscension Studio (Classic).bat"
```

The batch file loads `_internal\setenv.bat` and starts `_internal\python_common\python.exe`. A global Python installation, Visual Studio, PyTorch and a separate CUDA Toolkit are unnecessary for this route if the existing installation works.

#### B. GUI development from a clean environment

Install [CPython 3.7.9 for Windows x86-64](https://www.python.org/downloads/release/python-379/) with pip and the Python launcher. This legacy version matches the Classic Python generation and is out of support. Keep it isolated, use trusted files and keep web services disabled. Install the [Microsoft Visual C++ x64 runtime](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist) if Windows reports missing runtime DLLs.

```powershell
py -3.7 -m venv .venv-classic
$Python = (Resolve-Path .\.venv-classic\Scripts\python.exe).Path
& $Python -m pip install "pip==24.0" "setuptools==67.8.0" "wheel==0.42.0"
& $Python -m pip install -r .\requirements-gui.txt
& $Python -m pip check
Push-Location .\_internal\DeepFaceLab
try { & $Python -m classic_gui --classic } finally { Pop-Location }
```

Close the window before continuing. This runs the actual GUI with [PyQt5](https://pypi.org/project/PyQt5/5.15.9/), including language selection and F1 help. The buttons for extraction, training and export require the external engine. The Classic batch file always uses the bundled interpreter, so launch the virtual environment with the commands above.

#### C. Independent TensorFlow environment

Use a fresh working copy of the GUI source. Complete B first. This route targets native Windows and the Classic TensorFlow backend. It is an alternative environment for an external engine, not a reconstruction of the vendor runtime.

1. From a trusted **DeepAscension 1.0.1** installation, merge the contents of `_internal\DeepFaceLab` into the same folder of your working copy. Keep this repository's `classic_gui` intact. Include `main.py`, `core`, `facelib`, `DFLIMG`, `localization`, `mainscripts`, `models`, `samplelib`, `merger`, `utils`, `XSegEditor` and the remaining engine resources. Do not copy the vendor's Python packages into the virtual environment.
2. Keep the original detector and landmark weights in `facelib`, including `S3FD.npy`, `2DFAN.npy` and `3DFAN.npy`. For generic XSeg, copy the complete `_internal\model_generic_xseg` folder. Your own XSeg weights go in `workspace\xseg_model`. Keep model assets and private media out of Git.
3. Put the Windows **ffmpeg.exe** and **ffprobe.exe** from [FFmpeg](https://ffmpeg.org/download.html) in `_internal\ffmpeg`. The Python package `ffmpeg-python` only wraps the command-line tools.
4. Start with CPU for the checks below. For NVIDIA acceleration, install a compatible driver and follow the [TensorFlow Windows compatibility table](https://www.tensorflow.org/install/source_windows) for TensorFlow 2.10, [CUDA 11.2](https://developer.nvidia.com/cuda-11.2.2-download-archive) and [cuDNN 8.1 for CUDA 11.x](https://developer.nvidia.com/rdp/cudnn-archive). Make their DLLs available on PATH in this shell. Newer native Windows TensorFlow releases do not support CUDA. Avoid mixing DirectML and CUDA packages in one environment.
5. In the repository root, install the [Classic dependencies](requirements-classic.txt). The [constraints file](constraints-win-py37.txt) pins the resolved Windows packages. It does not include engine code or weights. The last three commands in the next block set up this shell and check the environment.

```powershell
$Python = (Resolve-Path .\.venv-classic\Scripts\python.exe).Path
& $Python -m pip install --only-binary=:all: -r .\requirements-classic.txt -c .\constraints-win-py37.txt
$env:PATH = "$PWD\_internal\ffmpeg;$env:PATH"
$env:PYTHONNOUSERSITE = '1'
& $Python -m pip check
```

Run the checks and open the desktop in the same PowerShell window. On later launches, repeat the shell setup from `$env:PATH` onward. The GUI starts `main.py` with its own Python interpreter.

```powershell
$Python = (Resolve-Path .\.venv-classic\Scripts\python.exe).Path
foreach ($tool in 'ffmpeg','ffprobe') { & ".\_internal\ffmpeg\$tool.exe" -version }
& $Python -c "from PyQt5 import QtSvg; import cv2, ffmpeg, tf2onnx, tensorflow as tf; print(tf.__version__, tf.config.list_physical_devices('GPU'))"
& $Python .\_internal\DeepFaceLab\main.py --help
Push-Location .\_internal\DeepFaceLab
try { & $Python -m classic_gui --classic } finally { Pop-Location }
```

The CLI help should include `videoed`, `extract`, `xseg`, `train`, `exportdfm` and `merge`. An empty TensorFlow GPU list means the GPU is unavailable to this process. Use CPU mode or check the driver, CUDA and cuDNN versions. This manual setup needs validation on your engine and GPU. A successful GUI launch alone does not verify training or export.

**Verification.** Classic opened in an isolated Python 3.7.1 environment with the three GUI packages. For Python 3.7.9 on Windows x64, all 82 engine and GUI packages resolved to wheels. Training and export have not been tested with this independent environment.

#### First run and common issues

- Select the language in the top bar and press **F1** for step-by-step help. Try a short disposable clip first. Check SRC and DST frames, alignment and masks before training. Extraction can clear the selected output folder. XSeg can write masks inside aligned JPEGs.
- If `py -3.7` fails, check `py -0p` or use the full path to 64-bit Python 3.7. For Qt plugin errors, clear stale `QT_PLUGIN_PATH` and `QT_QPA_PLATFORM_PLUGIN_PATH` in the shell and verify `pip check` with the same interpreter.
- If the GUI opens but a task fails, read the separate console. Check the path to `main.py`, the selected model directory and both FFmpeg tools. Answer training prompts there and save before closing.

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

### Установка на Windows x64

Запускайте команды **PowerShell** из корня репозитория рядом с этим README. Компиляция не требуется. Выберите подходящий способ.

| Задача | Способ |
| --- | --- |
| Продолжить обучение в существующем проекте Classic | A — использовать Python и зависимости DeepAscension |
| Доработать GUI, проверить переводы или вёрстку | B — установить Python и Qt в отдельное окружение |
| Самостоятельно настроить среду обучения Classic | C — выполнить B и подключить движок, веса и TensorFlow |

Скачайте исходники через [Git для Windows](https://git-scm.com/download/win) или выберите **Code → Download ZIP**, распакуйте архив и откройте PowerShell в распакованной папке.

```powershell
git clone https://github.com/neurogen-dev/DeepFaceLab-GUI-Studio.git
cd DeepFaceLab-GUI-Studio
```

#### A. Уже установлен DeepAscension 1.0.1

Работайте с **резервной копией** в коротком пути с правом записи, например `D:\DFL`. Нужна версия 1.0.1 [исходного проекта DeepAscension](https://github.com/Cxsmo-ai/DeepAscension). Простое клонирование репозитория автора не даст `main.py`, среду Python и веса. У оригинального DeepFaceLab могут отличаться параметры команд.

Следующие команды копируют только GUI и сценарий запуска. Одноимённые файлы заменяются. При этом способе пропустите установку через pip из разделов B и C.

```powershell
$DFL = 'D:\DFL'
foreach ($file in '_internal\setenv.bat','_internal\python_common\python.exe','_internal\DeepFaceLab\main.py') {
    if (!(Test-Path -LiteralPath (Join-Path $DFL $file) -PathType Leaf)) { throw "Missing $file" }
}
Copy-Item -LiteralPath '.\_internal\DeepFaceLab\classic_gui' -Destination "$DFL\_internal\DeepFaceLab" -Recurse -Force -ErrorAction Stop
Copy-Item -LiteralPath '.\DeepAscension Studio (Classic).bat' -Destination $DFL -Force -ErrorAction Stop
& "$DFL\DeepAscension Studio (Classic).bat"
```

Сценарий загружает `_internal\setenv.bat` и запускает `_internal\python_common\python.exe`. Если базовая установка работает, отдельно устанавливать Python, Visual Studio, PyTorch или CUDA Toolkit для этого способа не требуется.

#### B. Чистое окружение для разработки интерфейса

Установите [CPython 3.7.9 для Windows x86-64](https://www.python.org/downloads/release/python-379/) с pip и Python Launcher. Эта устаревшая ветка соответствует версии Python в Classic. Поддержка прекращена, поэтому изолируйте окружение, используйте доверенные файлы и оставьте веб-сервисы выключенными. При ошибках отсутствующих системных DLL установите [Microsoft Visual C++ x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist).

```powershell
py -3.7 -m venv .venv-classic
$Python = (Resolve-Path .\.venv-classic\Scripts\python.exe).Path
& $Python -m pip install "pip==24.0" "setuptools==67.8.0" "wheel==0.42.0"
& $Python -m pip install -r .\requirements-gui.txt
& $Python -m pip check
Push-Location .\_internal\DeepFaceLab
try { & $Python -m classic_gui --classic } finally { Pop-Location }
```

Закройте окно перед продолжением. Уже можно проверять GUI на [PyQt5](https://pypi.org/project/PyQt5/5.15.9/), языки и справку F1. Для извлечения лиц, обучения и экспорта нужен внешний движок. Файл запуска Classic всегда выбирает комплектный Python. Для виртуальной среды используйте команды выше.

#### C. Самостоятельная настройка TensorFlow

Начните с чистой рабочей копии исходников GUI и выполните раздел B. Этот способ позволяет самостоятельно установить зависимости для движка Classic под Windows. Состав пакетов отличается от среды разработчика DeepAscension.

1. Из доверенной установки **DeepAscension 1.0.1** перенесите содержимое `_internal\DeepFaceLab` в одноимённую папку рабочей копии. Сохраните `classic_gui` из этого репозитория. Нужны `main.py`, `core`, `facelib`, `DFLIMG`, `localization`, `mainscripts`, `models`, `samplelib`, `merger`, `utils`, `XSegEditor` и остальные ресурсы движка. Не копируйте чужие пакеты Python внутрь виртуальной среды.
2. Оставьте в `facelib` оригинальные веса детектора и разметки лица, включая `S3FD.npy`, `2DFAN.npy` и `3DFAN.npy`. Для универсальной маски XSeg скопируйте всю папку `_internal\model_generic_xseg`. Свои веса XSeg храните в `workspace\xseg_model`. Не добавляйте веса и личные видео в Git.
3. Поместите **ffmpeg.exe** и **ffprobe.exe** из [сборки FFmpeg для Windows](https://ffmpeg.org/download.html) в `_internal\ffmpeg`. Пакет `ffmpeg-python` служит обёрткой для этих программ.
4. Первую проверку можно выполнить на CPU. Для NVIDIA установите совместимый драйвер. По [таблице совместимости TensorFlow для Windows](https://www.tensorflow.org/install/source_windows) для TensorFlow 2.10 нужны [CUDA 11.2](https://developer.nvidia.com/cuda-11.2.2-download-archive) и [cuDNN 8.1 для CUDA 11.x](https://developer.nvidia.com/rdp/cudnn-archive). Добавьте каталоги с DLL в PATH текущей консоли. Более новые версии TensorFlow под обычной Windows не поддерживают CUDA. Разделяйте среды DirectML и CUDA.
5. Из корня репозитория установите [зависимости Classic](requirements-classic.txt). В [файле ограничений](constraints-win-py37.txt) зафиксированы версии пакетов Windows, включая косвенные зависимости. Код движка и веса предоставляются отдельно. Последние три команды настраивают текущую консоль и проверяют окружение.

```powershell
$Python = (Resolve-Path .\.venv-classic\Scripts\python.exe).Path
& $Python -m pip install --only-binary=:all: -r .\requirements-classic.txt -c .\constraints-win-py37.txt
$env:PATH = "$PWD\_internal\ffmpeg;$env:PATH"
$env:PYTHONNOUSERSITE = '1'
& $Python -m pip check
```

Выполните проверки и откройте интерфейс в том же окне PowerShell. При следующих запусках повторяйте команды начиная с `$env:PATH`. GUI запускает `main.py` через тот же Python, которым открыт интерфейс.

```powershell
$Python = (Resolve-Path .\.venv-classic\Scripts\python.exe).Path
foreach ($tool in 'ffmpeg','ffprobe') { & ".\_internal\ffmpeg\$tool.exe" -version }
& $Python -c "from PyQt5 import QtSvg; import cv2, ffmpeg, tf2onnx, tensorflow as tf; print(tf.__version__, tf.config.list_physical_devices('GPU'))"
& $Python .\_internal\DeepFaceLab\main.py --help
Push-Location .\_internal\DeepFaceLab
try { & $Python -m classic_gui --classic } finally { Pop-Location }
```

Справка движка должна содержать `videoed`, `extract`, `xseg`, `train`, `exportdfm` и `merge`. Пустой список GPU означает, что TensorFlow не видит видеокарту. Выберите CPU или проверьте версии драйвера, CUDA и cuDNN. Эту конфигурацию нужно проверить на вашей версии движка и видеокарте. Запуск GUI сам по себе не подтверждает работоспособность обучения и экспорта.

**Что проверено.** Classic открылся в отдельном окружении Python 3.7.1 с тремя пакетами GUI. Для Python 3.7.9 под Windows x64 найдены совместимые бинарные пакеты всех 82 зависимостей интерфейса и движка. Обучение и экспорт в этой самостоятельной конфигурации не проверялись.

#### Первый запуск и решение проблем

- Выберите язык в верхней панели. Нажмите **F1** для справки по текущему шагу. Начните с короткой копии ролика. Проверьте кадры SRC и DST, выравнивание лиц и маски. Извлечение кадров может очистить выбранную папку. XSeg может записывать маски в выровненные JPEG.
- Если команда `py -3.7` недоступна, проверьте `py -0p` или укажите полный путь к 64-битному Python 3.7. При ошибке плагинов Qt очистите старые переменные `QT_PLUGIN_PATH` и `QT_QPA_PLATFORM_PLUGIN_PATH` в этой консоли и выполните `pip check` через тот же интерпретатор.
- Если GUI открывается, но операция завершается ошибкой, прочитайте сообщение в отдельной консоли. Проверьте путь к `main.py`, папку модели и обе программы FFmpeg. В консоли отвечайте на вопросы тренера и сохраните модель перед выходом.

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
