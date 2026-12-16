"""Build argv for the original main.py without importing a device backend."""
import os
from pathlib import Path
from shutil import disk_usage

from .i18n import tr

ROOT = Path(__file__).resolve().parents[3]
VIDEOS = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".m4v", ".mpg", ".mpeg", ".ts"}
MODELS = ("SAEHD", "AMP", "ME", "Q512")


def has_images(folder, aligned=False):
    extensions = {".jpg", ".jpeg"} if aligned else {".jpg", ".jpeg", ".png", ".bmp"}
    return folder.is_dir() and any(p.suffix.lower() in extensions and p.is_file() for p in folder.iterdir())


def inventory(work):
    """Snapshot filenames only. Never unpickle a checkpoint or unpack a faceset."""
    counts, samples, packed = {}, {}, set()
    for folder in ("data_src", "data_dst", "data_src/aligned", "data_dst/aligned",
                   "data_dst/merged", "data_dst/merged_mask"):
        valid = (".jpg", ".jpeg") if folder.endswith("aligned") else (".png", ".jpg", ".jpeg", ".bmp")
        counts[folder] = 0
        if (work / folder).is_dir():
            with os.scandir(str(work / folder)) as entries:
                for item in entries:
                    if item.name.lower() in ("faceset.pak", "faceset.zip") and item.is_file():
                        packed.add(folder)
                    if item.name.lower().endswith(valid) and item.is_file():
                        counts[folder] += 1
                        if folder not in samples or item.name < samples[folder].name:
                            samples[folder] = Path(item.path)
    files = [p.name for p in (work / "model").glob("*") if p.is_file()]
    models = {m: sorted(name for name in files if name.endswith("_" + m + "_data.dat")) for m in MODELS}
    exports = sorted(name for name in files if name.lower().endswith(".dfm"))
    return counts, samples, packed, models, exports, disk_usage(str(work if work.exists() else work.parent))


def command(root, action, model, videos, options=None):
    """Return arguments, changed paths and warning. All preflight is read-only."""
    opts = options or {}
    if model not in MODELS:
        raise ValueError(tr("Неизвестная модель"))
    work = root / "workspace"
    src, dst = work / "data_src", work / "data_dst"
    models = work / "model"
    masks = work / "xseg_model"
    kind, _, side = action.partition("/")
    frames = {"src": src, "dst": dst}.get(side)
    aligned = frames / "aligned" if frames else None

    def video(key):
        path = videos.get(key)
        if not path or not path.is_file() or path.suffix.lower() not in VIDEOS:
            raise ValueError(tr("Выберите видео ") + key.upper() + tr(" на первом шаге."))
        return path

    def require(folder, faces=False):
        if not has_images(folder, faces):
            raise ValueError(tr("Сначала подготовьте изображения в папке\n") + str(folder))

    if kind == "frames":
        fps = opts.get("fps", 0) if side == "src" else 0
        args = ["videoed", "extract-video", "--input-file", video(side),
                "--output-dir", frames, "--output-ext", "png", "--fps", fps]
        targets = [frames]
        rate = tr("%s кадр/с") % fps if fps else tr("все кадры")
        note = tr("DFL удалит прежние PNG в этой папке и извлечёт %s. Проверьте свободное место.") % rate
    elif kind == "faces":
        require(frames)
        args = ["extract", "--input-dir", frames, "--output-dir", aligned, "--detector", opts.get("detector", "s3fd")]
        if "face_type" in opts:
            args += ["--face-type", opts["face_type"], "--image-size", opts["size"],
                     "--jpeg-quality", opts["quality"], "--max-faces-from-image", opts["limit"],
                     "--no-output-debug"]
        targets = [aligned]
        note = tr("Извлечение может очистить папку лиц, включая маски и разметку.")
    elif kind in ("editor", "apply", "generic"):
        require(aligned, True)
        args = ["xseg", "editor" if kind == "editor" else "apply", "--input-dir", aligned]
        if kind != "editor":
            weights = masks if kind == "apply" else root / "_internal" / "model_generic_xseg"
            if not any(weights.glob("*.npy")):
                raise ValueError(tr("Нет весов XSeg в ") + str(weights))
            args += ["--model-dir", weights]
        targets = [aligned]
        note = tr("XSeg сохраняет изменения масок и разметки внутри JPEG.")
    elif kind in ("train", "xseg"):
        for folder in (src / "aligned", dst / "aligned"):
            if not any((folder / name).is_file() for name in ("faceset.pak", "faceset.zip")):
                require(folder, True)
        target = masks if kind == "xseg" else models
        args = ["train", "--training-data-src-dir", src / "aligned", "--training-data-dst-dir",
                dst / "aligned", "--pretraining-data-dir", work / "pretrain_faces",
                "--model-dir", target, "--model", "XSeg" if kind == "xseg" else model]
        targets = [target]
        note = tr("Обучение создаёт или обновляет веса выбранной модели. Сохраняйте и останавливайте его в окне DFL.")
    elif kind in ("export", "merge"):
        if not any(p.is_file() for p in models.glob("*_" + model + "_data.dat")):
            raise ValueError(tr("Сначала сохраните модель ") + model + tr(" в ") + str(models))
        args = ["exportdfm" if kind == "export" else "merge", "--model-dir", models, "--model", model]
        targets = [models]
        note = tr("Экспорт может заменить предыдущий DFM этой модели.")
        if kind == "merge":
            require(dst)
            require(dst / "aligned", True)
            targets = [dst / "merged", dst / "merged_mask"]
            args += ["--input-dir", dst, "--aligned-dir", dst / "aligned",
                     "--output-dir", targets[0], "--output-mask-dir", targets[1]]
            note = tr("DFL может заменить готовые кадры и маски.")
    elif kind in ("encode", "mask"):
        sequence = dst / ("merged" if kind == "encode" else "merged_mask")
        require(sequence)
        targets = [work / ("result.mp4" if kind == "encode" else "result_mask.mp4")]
        if targets[0].resolve() in [p.resolve() for p in videos.values()]:
            raise ValueError(tr("Файл результата выбран как исходное видео. Выберите другой источник."))
        args = ["videoed", "video-from-sequence", "--input-dir", sequence, "--output-file", targets[0],
                "--reference-file", video("dst"), "--include-audio" if kind == "encode" else "--lossless"]
        note = tr("Существующий файл результата может быть заменён.")
        if kind == "encode" and "bitrate" in opts:
            args += ["--bitrate", opts["bitrate"]]
    else:
        raise ValueError(tr("Неизвестный шаг"))
    if kind in ("train", "xseg") and "interval" in opts:
        args += ["--saving-time", opts["interval"]]
    if kind in ("faces", "train", "merge", "xseg") and opts.get("cpu"):
        args += ["--cpu-only"]
    return list(map(str, args)), targets, note
