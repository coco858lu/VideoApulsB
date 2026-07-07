import os
import re
import subprocess
import sys
import json
import time
import random
import traceback
from itertools import cycle
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Thread, Event

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QGroupBox, QLabel, QLineEdit, QPushButton, QComboBox,
    QRadioButton, QProgressBar, QTextEdit, QFileDialog, QMessageBox,
    QFrame, QButtonGroup, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal, QObject, QTimer
from PyQt5.QtGui import QTextCursor, QDragEnterEvent, QDropEvent


# ========== 现代化扁平浅色主题样式 ==========
MODERN_STYLE = """
/* 全局样式 */
QMainWindow, QWidget {
    background-color: #F5F6FA;
    color: #2C3E50;
    font-family: "Microsoft YaHei", "Segoe UI", "PingFang SC", "Helvetica Neue", sans-serif;
    font-size: 13px;
}

QGroupBox {
    background-color: #FFFFFF;
    border: 1px solid #E8EAED;
    border-radius: 8px;
    padding: 18px 10px 6px 10px;
    font-weight: 600;
    font-size: 13px;
    color: #2C3E50;
}
QGroupBox::title {
    subcontrol-origin: padding;
    subcontrol-position: top left;
    padding: 0px 8px;
    margin-left: 4px;
    background-color: #F5F6FA;
    border-radius: 5px;
    color: #1976D2;
    font-weight: 700;
    font-size: 12px;
}

/* 标签 */
QLabel {
    color: #5A6178;
    font-size: 13px;
    background: transparent;
    border: none;
    padding: 2px 0;
}

/* 输入框 */
QLineEdit {
    background-color: #FFFFFF;
    border: 1.5px solid #DDE1E6;
    border-radius: 8px;
    padding: 8px 12px;
    color: #2C3E50;
    font-size: 13px;
    selection-background-color: #BBDEFB;
}

QLineEdit:focus {
    border-color: #1976D2;
    background-color: #FFFFFF;
}

QLineEdit:hover:!focus {
    border-color: #90CAF9;
}

/* 下拉框 — 使用默认样式，只调整高度以对齐输入框 */
QComboBox {
    padding: 8px 10px;
}

/* 单选按钮 */
QRadioButton {
    color: #5A6178;
    font-size: 13px;
    spacing: 8px;
    background: transparent;
}

QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border-radius: 9px;
    border: 2px solid #C8CDD6;
    background-color: #FFFFFF;
}

QRadioButton::indicator:checked {
    border-color: #1976D2;
    background-color: #1976D2;
}

QRadioButton::indicator:checked:hover {
    background-color: #1565C0;
    border-color: #1565C0;
}

QRadioButton::indicator:hover {
    border-color: #90CAF9;
}

/* 按钮 */
QPushButton {
    background-color: #1976D2;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 9px 20px;
    font-size: 13px;
    font-weight: 600;
    min-height: 18px;
}

QPushButton:hover {
    background-color: #1565C0;
}

QPushButton:pressed {
    background-color: #0D47A1;
}

QPushButton:disabled {
    background-color: #B0BEC5;
    color: #ECEFF1;
}

/* 次要按钮（浏览、清空日志等） */
QPushButton.secondary {
    background-color: #FFFFFF;
    color: #1976D2;
    border: 1.5px solid #1976D2;
    font-weight: 500;
}

QPushButton.secondary:hover {
    background-color: #E3F2FD;
}

QPushButton.secondary:pressed {
    background-color: #BBDEFB;
}

/* 危险按钮（停止） */
QPushButton.danger {
    background-color: #E53935;
}

QPushButton.danger:hover {
    background-color: #C62828;
}

QPushButton.danger:pressed {
    background-color: #B71C1C;
}

QPushButton.danger:disabled {
    background-color: #EF9A9A;
}

/* 进度条 */
QProgressBar {
    background-color: #E8EAED;
    border: none;
    border-radius: 6px;
    height: 10px;
    text-align: center;
    font-size: 11px;
    color: transparent;
}

QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #42A5F5, stop:1 #1976D2);
    border-radius: 6px;
}

/* 文本编辑（日志） */
QTextEdit {
    background-color: #FAFBFC;
    border: 1.5px solid #E8EAED;
    border-radius: 8px;
    padding: 10px;
    color: #37474F;
    font-size: 12px;
    font-family: "Consolas", "Cascadia Code", "Source Code Pro", monospace;
    selection-background-color: #BBDEFB;
}

QTextEdit:focus {
    border-color: #90CAF9;
}

/* 滚动条 */
QScrollBar:vertical {
    background-color: transparent;
    width: 8px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background-color: #C8CDD6;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #90A4AE;
}

QScrollBar::sub-line:vertical, QScrollBar::add-line:vertical {
    height: 0;
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar:horizontal {
    background-color: transparent;
    height: 8px;
}

QScrollBar::handle:horizontal {
    background-color: #C8CDD6;
    border-radius: 4px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #90A4AE;
}

QScrollBar::sub-line:horizontal, QScrollBar::add-line:horizontal {
    width: 0;
}

/* 状态栏标签 */
QLabel#statusLabel {
    background-color: #FFFFFF;
    border: 1px solid #E8EAED;
    border-radius: 8px;
    padding: 6px 14px;
    color: #5A6178;
    font-size: 12px;
}

QListWidget {
    background-color: #FFFFFF;
    border: 1.5px solid #E8EAED;
    border-radius: 8px;
    color: #2C3E50;
    font-size: 13px;
    outline: none;
}

QListWidget::item {
    padding: 4px 8px;
}

QListWidget::item:selected {
    background-color: #E3F2FD;
    color: #1976D2;
}

/* GPU信息帧 */
QFrame#gpuFrame {
    background-color: #FAFBFC;
    border: 1px solid #E8EAED;
    border-radius: 8px;
    padding: 8px;
}
"""


# 编码器映射：UI名称 → FFmpeg encoder 名称（软件）
CODEC_MAP = {
    "H.264": "libx264",
    "H.265/HEVC": "libx265",
    "ProRes": "prores_ks",
    "DNxHD": "dnxhd",
}

# 编码器 → 输出文件扩展名
CODEC_EXT = {
    "H.264": ".mp4",
    "H.265/HEVC": ".mp4",
    "ProRes": ".mov",
    "DNxHD": ".mov",
}

# 硬件编码器后缀映射（覆盖软件编码器时使用）
HW_ENCODER_MAP = {
    "nvidia": {"libx264": "h264_nvenc", "libx265": "hevc_nvenc"},
    "amd":    {"libx264": "h264_amf",   "libx265": "hevc_amf"},
    "intel":  {"libx264": "h264_qsv",   "libx265": "hevc_qsv"},
}

# 默认预设（不可删除）
DEFAULT_PRESETS = {
    "[竖]高质量720P": {
        "resolution_w": "720", "resolution_h": "1280",
        "video_bitrate": "10000", "video_fps": "30",
        "video_codec": "H.265/HEVC", "rate_control": "VBR",
        "filename_prefix": "合并视频",
        "thread_count": "4",
    },
    "[横]高质量720P": {
        "resolution_w": "1280", "resolution_h": "720",
        "video_bitrate": "10000", "video_fps": "30",
        "video_codec": "H.265/HEVC", "rate_control": "VBR",
        "filename_prefix": "合并视频",
        "thread_count": "4",
    },
    "[竖]低质量720P": {
        "resolution_w": "720", "resolution_h": "1280",
        "video_bitrate": "5000", "video_fps": "30",
        "video_codec": "H.264", "rate_control": "VBR",
        "filename_prefix": "合并视频",
        "thread_count": "4",
    },
    "[横]低质量720P": {
        "resolution_w": "1280", "resolution_h": "720",
        "video_bitrate": "5000", "video_fps": "30",
        "video_codec": "H.264", "rate_control": "VBR",
        "filename_prefix": "合并视频",
        "thread_count": "4",
    },
}


class WorkerSignals(QObject):
    """工作线程信号"""
    message = pyqtSignal(str)
    progress = pyqtSignal(int, int)
    finished = pyqtSignal()


class VideoMergerWorker(Thread):
    """后台处理线程"""

    def __init__(self, app_instance, signals):
        super().__init__(daemon=True)
        self.app = app_instance
        self.signals = signals

    def run(self):
        app = self.app
        try:
            folder_a = app.folder_a
            folder_b = app.folder_b
            output_folder = app.output_folder
            filename_prefix = app.filename_prefix
            mode = app.combination_mode
            resolution = app.resolution
            random_count = app.random_count
            thread_count_val = app.thread_count_val
            video_codec = app.video_codec
            video_bitrate = app.video_bitrate
            video_fps = app.video_fps
            rate_control = app.rate_control
            ffmpeg_path = app.ffmpeg_path
            stop_event = app.stop_event

            # 获取视频文件列表
            try:
                videos_a = sorted([f for f in os.listdir(folder_a) if f.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))])
                videos_b = sorted([f for f in os.listdir(folder_b) if f.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))])
            except Exception as e:
                self.signals.message.emit(f"错误: 无法读取视频文件 - {str(e)}")
                self.signals.finished.emit()
                return

            if not videos_a or not videos_b:
                self.signals.message.emit("错误: 至少一个文件夹中没有视频文件!")
                self.signals.finished.emit()
                return

            # 根据模式计算总任务数
            if mode == "all":
                total = len(videos_a) * len(videos_b)
                mode_desc = f"全组合模式 (A×B): {len(videos_a)} × {len(videos_b)} = {total} 个组合"
            elif mode == "a_priority":
                total = len(videos_a)
                mode_desc = f"A优先模式: {len(videos_a)} 个组合 (B可重复使用)"
            elif mode == "b_priority":
                total = len(videos_b)
                mode_desc = f"B优先模式: {len(videos_b)} 个组合 (A可重复使用)"
            elif mode == "random":
                try:
                    total = int(random_count)
                    if total <= 0:
                        raise ValueError("数量必须大于0")
                except ValueError as e:
                    self.signals.message.emit(f"错误: 请输入有效的随机组合数量 - {str(e)}")
                    self.signals.finished.emit()
                    return
                mode_desc = f"随机组合模式: {total} 个随机组合"
            else:
                self.signals.finished.emit()
                return

            app.total_videos = total
            app.processed_videos = 0
            stop_event.clear()

            # ── 自动选择编码器：优先GPU硬件加速，失败降级CPU ──
            sw_encoder = CODEC_MAP.get(video_codec, "libx265")

            # 对于 ProRes/DNxHD，强制软件编码（无硬件支持）
            if video_codec in ("ProRes", "DNxHD"):
                encoder = sw_encoder
                self.signals.message.emit(f"编码器 {video_codec} 不支持硬件加速，使用软件编码")
            else:
                # 简单快速检测 GPU 类型，用于自动选编码器
                gpu_type = self._quick_detect_gpu()
                if gpu_type and gpu_type.lower() in HW_ENCODER_MAP:
                    hw_map = HW_ENCODER_MAP[gpu_type.lower()]
                    encoder = hw_map.get(sw_encoder, sw_encoder)
                    if encoder != sw_encoder:
                        self.signals.message.emit(f"检测到 {gpu_type}，使用硬件编码器: {encoder}")
                    else:
                        encoder = sw_encoder
                        self.signals.message.emit(f"编码器 {video_codec} 无硬件加速版本，使用软件编码")
                else:
                    encoder = sw_encoder

            max_workers = int(thread_count_val)

            self.signals.message.emit(f"找到 {len(videos_a)} 个开头视频和 {len(videos_b)} 个结尾视频")
            self.signals.message.emit(f"组合模式: {mode_desc}")
            self.signals.message.emit(f"输出文件名格式: {filename_prefix}1{CODEC_EXT.get(video_codec, '.mp4')}, ...")
            self.signals.message.emit(f"编码: {video_codec} ({rate_control}) | 编码器: {encoder} | 码率: {video_bitrate} | 帧数: {video_fps} fps")
            self.signals.message.emit(f"并发任务数: {max_workers}")
            self.signals.message.emit("开始组合处理...")

            self.signals.progress.emit(0, total)

            self._process_combinations(
                folder_a, folder_b, output_folder, videos_a, videos_b,
                filename_prefix, mode, encoder, max_workers, resolution,
                random_count, ffmpeg_path, stop_event,
                video_bitrate, video_fps, video_codec, rate_control,
            )

            if not stop_event.is_set():
                self.signals.message.emit("所有视频组合完成!")
                self.signals.progress.emit(total, total)
            else:
                self.signals.message.emit("处理已停止")

        except Exception as e:
            self.signals.message.emit(f"处理过程中发生错误: {str(e)}")
        finally:
            self.signals.finished.emit()

    @staticmethod
    def _probe_video(ffmpeg_path, video_path):
        """探测视频信息，返回 (has_audio, duration_seconds)"""
        import re as _re
        try:
            cmd = [
                ffmpeg_path, '-i', video_path,
                '-f', 'null', '-',
            ]
            result = subprocess.run(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
                timeout=10,
            )
            output = result.stderr.decode('utf-8', errors='ignore')
            has_audio = 'Audio:' in output
            # 提取 Duration: HH:MM:SS.mm
            match = _re.search(r'Duration: (\d+):(\d+):(\d+)\.(\d+)', output)
            duration = 0
            if match:
                h, m, s, ms = map(int, match.groups())
                duration = h * 3600 + m * 60 + s + ms / 100
            return has_audio, duration
        except Exception:
            return True, 0  # 检测失败时默认认为有音频

    @staticmethod
    def _has_audio(ffmpeg_path, video_path):
        """检查视频文件是否包含音频流（使用 _probe_video）"""
        has_audio, _ = VideoMergerWorker._probe_video(ffmpeg_path, video_path)
        return has_audio

    @staticmethod
    def _quick_detect_gpu():
        """快速检测 GPU 类型，仅用于自动选择硬件编码器"""
        try:
            result = subprocess.run(
                ['nvidia-smi', '--query-gpu=name', '--format=csv,noheader'],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
                timeout=3,
            )
            if result.returncode == 0 and result.stdout.strip():
                return "NVIDIA"
        except Exception:
            pass
        # Windows 后备：PowerShell 快速查询
        if os.name == 'nt':
            try:
                ps = subprocess.run(
                    ['powershell', '-NoProfile', '-Command',
                     'Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name'],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    timeout=5, encoding='utf-8', errors='ignore',
                )
                if ps.returncode == 0:
                    for line in ps.stdout.splitlines():
                        l = line.strip().lower()
                        if "nvidia" in l: return "NVIDIA"
                        if "amd" in l or "radeon" in l: return "AMD"
                        if "intel" in l: return "Intel"
            except Exception:
                pass
        return None

    def _process_combinations(self, folder_a, folder_b, output_folder, videos_a, videos_b,
                              filename_prefix, mode, encoder, max_workers, resolution,
                              random_count, ffmpeg_path, stop_event,
                              video_bitrate, video_fps, video_codec, rate_control):
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            if mode == "all":
                combinations = [(a, b) for a in videos_a for b in videos_b]
            elif mode == "a_priority":
                b_cycle = cycle(videos_b)
                combinations = [(a, next(b_cycle)) for a in videos_a]
            elif mode == "b_priority":
                a_cycle = cycle(videos_a)
                combinations = [(next(a_cycle), b) for b in videos_b]
            elif mode == "random":
                try:
                    total_req = int(random_count)
                    all_combinations = [(a, b) for a in videos_a for b in videos_b]
                    if total_req > len(all_combinations):
                        total_req = len(all_combinations)
                        self.signals.message.emit(f"警告: 随机组合数超过最大可能组合数，已调整为 {total_req}")
                    random.seed(time.time())
                    combinations = random.sample(all_combinations, total_req)
                except ValueError:
                    return

            ext = CODEC_EXT.get(video_codec, ".mp4")
            futures = []
            for idx, (video_a, video_b) in enumerate(combinations, 1):
                if stop_event.is_set():
                    break

                input_a = os.path.join(folder_a, video_a)
                input_b = os.path.join(folder_b, video_b)
                base_fn = f"{filename_prefix}{idx}{ext}"
                unique_fn = self._get_unique_filename(output_folder, base_fn)
                output_file = os.path.join(output_folder, unique_fn)

                future = executor.submit(
                    self._merge_videos, input_a, input_b, output_file,
                    idx, encoder, resolution, ffmpeg_path, stop_event,
                    video_bitrate, video_fps, rate_control,
                )
                futures.append(future)
                self.signals.progress.emit(0, len(combinations))

            for i, future in enumerate(as_completed(futures), 1):
                if stop_event.is_set():
                    for f in futures:
                        f.cancel()
                    break
                try:
                    future.result()
                    self.signals.progress.emit(i, len(combinations))
                except Exception as e:
                    if not isinstance(e, subprocess.CalledProcessError):
                        self.signals.message.emit(f"错误: {str(e)}")

    def _merge_videos(self, video_a, video_b, output_file, index, encoder,
                      resolution, ffmpeg_path, stop_event,
                      video_bitrate="7000", video_fps="30", rate_control="VBR"):
        if stop_event.is_set():
            return

        # 码率归一化：纯数字 → 追加 k（Kbps），兼容旧版格式如 7M、8000k
        if video_bitrate.isdigit():
            video_bitrate = f"{video_bitrate}k"

        width, height = resolution.split('x')

        # 探测音频和时长
        has_audio_a, dur_a = VideoMergerWorker._probe_video(ffmpeg_path, video_a)
        has_audio_b, dur_b = VideoMergerWorker._probe_video(ffmpeg_path, video_b)

        # 构建缩放滤镜（共用部分）
        scale_v0 = (
            f'[0:v]scale={width}:{height}:force_original_aspect_ratio=decrease,'
            f'pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1[v0]'
        )
        scale_v1 = (
            f'[1:v]scale={width}:{height}:force_original_aspect_ratio=decrease,'
            f'pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1[v1]'
        )

        if has_audio_a and has_audio_b:
            # ── 都有音频 → 正常合并 ──
            filter_complex = f'{scale_v0};{scale_v1};[v0][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]'
            cmd = [
                ffmpeg_path, '-hide_banner', '-loglevel', 'error',
                '-i', video_a, '-i', video_b,
                '-filter_complex', filter_complex,
                '-map', '[v]', '-map', '[a]',
                '-c:v', encoder, '-r', video_fps,
                '-c:a', 'aac', '-b:a', '192k',
                '-y', output_file
            ]
        elif not has_audio_a and not has_audio_b:
            # ── 都无音频 → 纯画面合并 ──
            filter_complex = f'{scale_v0};{scale_v1};[v0][v1]concat=n=2:v=1:a=0[v]'
            cmd = [
                ffmpeg_path, '-hide_banner', '-loglevel', 'error',
                '-i', video_a, '-i', video_b,
                '-filter_complex', filter_complex,
                '-map', '[v]',
                '-c:v', encoder, '-r', video_fps,
                '-y', output_file
            ]
            self.signals.message.emit(
                f"提示 #{index}: {os.path.basename(video_a)} 和 {os.path.basename(video_b)} "
                f"都无音频信息，仅合并画面"
            )
        elif has_audio_a and not has_audio_b:
            # ── A有音频、B无音频 → 用B的精确时长生成静音 ──
            dur_b = max(dur_b, 1)  # 至少1秒
            filter_complex = (
                f'{scale_v0};{scale_v1};'
                f'aevalsrc=0|0:d={dur_b}:s=44100[silence];'
                '[v0][0:a][v1][silence]concat=n=2:v=1:a=1[v][a]'
            )
            cmd = [
                ffmpeg_path, '-hide_banner', '-loglevel', 'error',
                '-i', video_a, '-i', video_b,
                '-filter_complex', filter_complex,
                '-map', '[v]', '-map', '[a]',
                '-c:v', encoder, '-r', video_fps,
                '-c:a', 'aac', '-b:a', '192k',
                '-y', output_file
            ]
            self.signals.message.emit(
                f"提示 #{index}: {os.path.basename(video_b)} 无音频（时长 {dur_b:.1f}s），已用静音填补"
            )
        else:  # not has_audio_a and has_audio_b
            # ── A无音频、B有音频 → 用A的精确时长生成静音 ──
            dur_a = max(dur_a, 1)  # 至少1秒
            filter_complex = (
                f'{scale_v0};{scale_v1};'
                f'aevalsrc=0|0:d={dur_a}:s=44100[silence];'
                '[v0][silence][v1][1:a]concat=n=2:v=1:a=1[v][a]'
            )
            cmd = [
                ffmpeg_path, '-hide_banner', '-loglevel', 'error',
                '-i', video_a, '-i', video_b,
                '-filter_complex', filter_complex,
                '-map', '[v]', '-map', '[a]',
                '-c:v', encoder, '-r', video_fps,
                '-c:a', 'aac', '-b:a', '192k',
                '-y', output_file
            ]
            self.signals.message.emit(
                f"提示 #{index}: {os.path.basename(video_a)} 无音频（时长 {dur_a:.1f}s），已用静音填补"
            )

        # ── NVIDIA NVENC 编码器 ──
        if encoder in ("hevc_nvenc", "h264_nvenc"):
            if rate_control == "CBR":
                cmd.extend(['-rc', 'cbr', '-b:v', video_bitrate])
            elif rate_control == "CQP":
                cmd.extend(['-rc', 'constqp', '-qp', '18'])
            else:  # VBR
                cmd.extend(['-rc', 'vbr', '-b:v', video_bitrate, '-maxrate', '50M'])
            # NVENC 通用参数
            cmd.extend([
                '-profile:v', 'main',
                '-preset', 'p7',
                '-weighted_pred', '1',
                '-spatial_aq', '1',
                '-temporal_aq', '1',
            ])
            if encoder == "hevc_nvenc":
                cmd.extend(['-cq', '12'])

        # ── AMD AMF 编码器 ──
        elif encoder in ("hevc_amf", "h264_amf"):
            if rate_control == "CBR":
                cmd.extend(['-rc', 'cbr', '-b:v', video_bitrate])
            elif rate_control == "CQP":
                cmd.extend(['-qp_i', '18', '-qp_p', '20', '-qp_b', '22'])
            else:  # VBR
                cmd.extend(['-rc', 'vbr', '-b:v', video_bitrate, '-maxrate', '50M'])
            cmd.extend(['-quality', 'balanced'])

        # ── Intel QSV 编码器 ──
        elif encoder in ("hevc_qsv", "h264_qsv"):
            if rate_control == "CBR":
                cmd.extend(['-b:v', video_bitrate, '-maxrate', video_bitrate])
            elif rate_control == "CQP":
                cmd.extend(['-global_quality', '16'])
            else:  # VBR
                cmd.extend(['-b:v', video_bitrate])
            cmd.extend(['-preset', 'medium'])

        # ── ProRes ──
        elif encoder == "prores_ks":
            cmd.extend([
                '-profile:v', '3',
                '-vendor', 'apl0',
                '-pix_fmt', 'yuv422p10le',
                '-b:v', video_bitrate if video_bitrate else "50M",
            ])

        # ── DNxHD ──
        elif encoder == "dnxhd":
            cmd.extend([
                '-b:v', video_bitrate if video_bitrate else "36M",
                '-profile:v', 'dnxhr_hq',
                '-pix_fmt', 'yuv422p',
            ])

        # ── libx264 / libx265 等 CPU 软件编码 ──
        else:
            if rate_control == "CBR":
                cmd.extend([
                    '-b:v', video_bitrate,
                    '-minrate', video_bitrate,
                    '-maxrate', video_bitrate,
                    '-bufsize', video_bitrate,
                ])
            elif rate_control == "CQP":
                cmd.extend(['-qp', '18'])
            else:  # VBR (CRF mode)
                cmd.extend(['-crf', '18', '-b:v', video_bitrate])
            cmd.extend(['-preset', 'medium'])

        try:
            startupinfo = None
            creationflags = 0
            if os.name == 'nt':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                creationflags = subprocess.CREATE_NO_WINDOW

            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                encoding='utf-8',
                errors='ignore',
                startupinfo=startupinfo,
                creationflags=creationflags
            )

            stdout, stderr = process.communicate()
            return_code = process.returncode

            if return_code == 0:
                self.signals.message.emit(f"成功: 已生成 {os.path.basename(output_file)}")
            else:
                error_msg = stderr.strip() if stderr else f"返回码: {return_code}"
                error_log = f"错误处理 #{index}:\n命令: {' '.join(cmd)}\n错误信息: {error_msg}"
                self.signals.message.emit(error_log)

                if "Nvenc" in error_msg or "AMF" in error_msg or "QSV" in error_msg or "GPU" in error_msg:
                    self.signals.message.emit(f"GPU编码失败 (#{index}), 尝试使用CPU编码...")
                    self._merge_videos(video_a, video_b, output_file, index, "libx265",
                                       resolution, ffmpeg_path, stop_event,
                                       video_bitrate, video_fps, rate_control)
                else:
                    self.signals.message.emit(f"尝试使用更简单的CPU编码 (#{index})...")
                    self._merge_videos(video_a, video_b, output_file, index, "libx265",
                                       resolution, ffmpeg_path, stop_event,
                                       video_bitrate, video_fps, rate_control)

        except Exception as e:
            if not stop_event.is_set():
                self.signals.message.emit(f"严重错误处理 #{index}: {str(e)}, 尝试使用CPU编码...")
                self._merge_videos(video_a, video_b, output_file, index, "libx265",
                                   resolution, ffmpeg_path, stop_event,
                                   video_bitrate, video_fps, rate_control)

    @staticmethod
    def _get_unique_filename(folder, base_filename):
        name, ext = os.path.splitext(base_filename)
        counter = 1
        new_filename = base_filename
        while os.path.exists(os.path.join(folder, new_filename)):
            new_filename = f"{name}_{counter}{ext}"
            counter += 1
        return new_filename


class VideoMergerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # 变量初始化
        self.folder_a = ""
        self.folder_b = ""
        self.output_folder = ""
        self.resolution = "720x1280"
        self.filename_prefix = "合并视频"
        self.combination_mode = "all"
        self.random_count = "10"
        self.thread_count_val = "1"
        self.video_codec = "H.265/HEVC"
        self.video_bitrate = "7000"
        self.video_fps = "30"
        self.rate_control = "VBR"

        self.ffmpeg_path = self.find_ffmpeg()

        self.total_videos = 0
        self.processed_videos = 0
        self.stop_event = Event()
        self.worker = None
        self.signals = WorkerSignals()
        self.start_time = 0
        self.continue_no_audio = False

        # 实时计时器（每秒更新状态栏）
        self._elapsed_timer = QTimer()
        self._elapsed_timer.timeout.connect(self._update_elapsed_time)

        self._init_ui()
        # 安装拖拽事件过滤器
        for edit in (self.edit_folder_a, self.edit_folder_b, self.edit_output):
            edit.installEventFilter(self)

        # 连接信号
        self.signals.message.connect(self._on_message)
        self.signals.progress.connect(self._on_progress)
        self.signals.finished.connect(self._on_finished)

    # ==================== UI 构建 ====================

    def _init_ui(self):
        self.setWindowTitle("视频组合工具 v1.2 — PyQt5")
        self.resize(1280, 720)
        self.setMinimumSize(960, 540)
        self.setStyleSheet(MODERN_STYLE)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(8, 6, 8, 6)
        main_layout.setSpacing(4)

        # ==================== 中间区域：左列 + 右列 ====================
        mid_row = QHBoxLayout()
        mid_row.setSpacing(6)

        # ---- 左列：文件夹设置 + 组合模式 ----
        left_col = QVBoxLayout()
        left_col.setSpacing(4)

        # 文件夹设置
        grp_folders = QGroupBox("文件夹设置")
        grid_folders = QGridLayout(grp_folders)
        grid_folders.setSpacing(4)

        grid_folders.addWidget(QLabel("A面文件夹:"), 0, 0)
        self.edit_folder_a = QLineEdit()
        self.edit_folder_a.setPlaceholderText("选择A面视频文件夹...")
        self.edit_folder_a.setAcceptDrops(True)
        self.edit_folder_a.textChanged.connect(self._update_combo_count)
        grid_folders.addWidget(self.edit_folder_a, 0, 1)
        btn_a = QPushButton("浏览...")
        btn_a.setProperty("class", "secondary")
        btn_a.clicked.connect(lambda: self._select_folder("a"))
        grid_folders.addWidget(btn_a, 0, 2)

        grid_folders.addWidget(QLabel("B面文件夹:"), 1, 0)
        self.edit_folder_b = QLineEdit()
        self.edit_folder_b.setPlaceholderText("选择B面视频文件夹...")
        self.edit_folder_b.setAcceptDrops(True)
        self.edit_folder_b.textChanged.connect(self._update_combo_count)
        grid_folders.addWidget(self.edit_folder_b, 1, 1)
        btn_b = QPushButton("浏览...")
        btn_b.setProperty("class", "secondary")
        btn_b.clicked.connect(lambda: self._select_folder("b"))
        grid_folders.addWidget(btn_b, 1, 2)

        grid_folders.addWidget(QLabel("输出文件夹:"), 2, 0)
        self.edit_output = QLineEdit()
        self.edit_output.setPlaceholderText("选择输出文件夹...")
        self.edit_output.setAcceptDrops(True)
        grid_folders.addWidget(self.edit_output, 2, 1)
        btn_out = QPushButton("浏览...")
        btn_out.setProperty("class", "secondary")
        btn_out.clicked.connect(lambda: self._select_folder("output"))
        grid_folders.addWidget(btn_out, 2, 2)

        left_col.addWidget(grp_folders)

        # 组合模式
        grp_mode = QGroupBox("组合模式")
        mode_layout = QVBoxLayout(grp_mode)
        mode_layout.setSpacing(4)

        self.mode_group = QButtonGroup(self)

        rb_all = QRadioButton("全组合模式 (A×B)")
        rb_all.setChecked(True)
        rb_all.setToolTip("A面每个视频×B面每个视频，生成所有可能的配对组合")
        self.mode_group.addButton(rb_all, 0)
        mode_layout.addWidget(rb_all)

        rb_a = QRadioButton("A优先模式 (A数量)")
        rb_a.setToolTip("以A面视频数量为准，B面视频不够时从头循环")
        self.mode_group.addButton(rb_a, 1)
        mode_layout.addWidget(rb_a)

        rb_b = QRadioButton("B优先模式 (B数量)")
        rb_b.setToolTip("以B面视频数量为准，A面视频不够时从头循环")
        self.mode_group.addButton(rb_b, 2)
        mode_layout.addWidget(rb_b)

        random_row = QHBoxLayout()
        rb_random = QRadioButton("随机组合模式:")
        rb_random.setToolTip("从所有可能的组合中随机抽取指定数量")
        self.mode_group.addButton(rb_random, 3)
        random_row.addWidget(rb_random)
        self.edit_random_count = QLineEdit("10")
        self.edit_random_count.setMaximumWidth(56)
        self.edit_random_count.textChanged.connect(self._update_combo_count)
        random_row.addWidget(self.edit_random_count)
        random_row.addWidget(QLabel("个"))
        random_row.addStretch()
        mode_layout.addLayout(random_row)

        # 组合数量显示
        self.lbl_combo_count = QLabel("")
        self.lbl_combo_count.setStyleSheet("color: #1976D2; font-weight: 600; font-size: 12px; padding: 4px 0;")
        mode_layout.addWidget(self.lbl_combo_count)

        self.mode_group.buttonClicked.connect(self._on_mode_changed)

        left_col.addWidget(grp_mode)
        mid_row.addLayout(left_col, 1)

        # ---- 右列：合并设置（含预设方案在最顶部） ----
        grp_settings = QGroupBox("合并设置")
        grp_settings.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        grid_settings = QGridLayout(grp_settings)
        grid_settings.setSpacing(4)
        grid_settings.setColumnStretch(1, 1)

        # 第0行：预设方案
        self.combo_preset = QComboBox()
        self.combo_preset.setMinimumWidth(200)
        self.combo_preset.currentIndexChanged.connect(self._on_preset_changed)
        preset_layout = QHBoxLayout()
        preset_layout.setSpacing(4)
        preset_layout.addWidget(QLabel("预设:"))
        preset_layout.addWidget(self.combo_preset)
        btn_save_preset = QPushButton("保存")
        btn_save_preset.setProperty("class", "secondary")
        btn_save_preset.clicked.connect(self._save_current_preset)
        preset_layout.addWidget(btn_save_preset)
        btn_del_preset = QPushButton("删除")
        btn_del_preset.setProperty("class", "secondary")
        btn_del_preset.clicked.connect(self._delete_preset)
        preset_layout.addWidget(btn_del_preset)

        # FFmpeg 状态
        ffmpeg_status_text = "✓ FFmpeg" if self.ffmpeg_path else "✗ FFmpeg"
        self.lbl_ffmpeg_status = QLabel(ffmpeg_status_text)
        self.lbl_ffmpeg_status.setStyleSheet(f"color: {'#43A047' if self.ffmpeg_path else '#E53935'}; font-weight: 600; font-size: 12px;")
        self.lbl_ffmpeg_status.setToolTip("GPU加速已默认启用，失败自动降级CPU")
        preset_layout.addWidget(self.lbl_ffmpeg_status)

        if not self.ffmpeg_path:
            btn_dl = QPushButton("下载")
            btn_dl.setProperty("class", "secondary")
            btn_dl.setMaximumWidth(60)
            btn_dl.clicked.connect(self._open_ffmpeg_download)
            preset_layout.addWidget(btn_dl)

        preset_layout.addStretch()
        grid_settings.addLayout(preset_layout, 0, 0, 1, 2)

        # 第1行：分辨率
        grid_settings.addWidget(QLabel("输出分辨率:"), 1, 0)
        res_row = QHBoxLayout()
        res_row.setSpacing(4)
        self.edit_width = QLineEdit("720")
        self.edit_width.setMaximumWidth(64)
        self.edit_width.setAlignment(Qt.AlignCenter)
        self.edit_width.textChanged.connect(self._update_resolution)
        res_row.addWidget(self.edit_width)
        res_row.addWidget(QLabel("×"))
        self.edit_height = QLineEdit("1280")
        self.edit_height.setMaximumWidth(64)
        self.edit_height.setAlignment(Qt.AlignCenter)
        self.edit_height.textChanged.connect(self._update_resolution)
        res_row.addWidget(self.edit_height)
        res_row.addWidget(QLabel("(宽×高)"))
        res_row.addStretch()
        grid_settings.addLayout(res_row, 1, 1)

        # 第2行：视频码率 + 帧数
        grid_settings.addWidget(QLabel("视频码率:"), 2, 0)
        bitrate_row = QHBoxLayout()
        bitrate_row.setSpacing(4)
        self.edit_bitrate = QLineEdit("7000")
        self.edit_bitrate.setMaximumWidth(80)
        self.edit_bitrate.setAlignment(Qt.AlignCenter)
        self.edit_bitrate.setToolTip(
            "码率单位 Kbps，数值越高画质越好体积越大。建议值：\n\n"
            "H.264  — 高质量: 15000~25000  中质量: 8000~12000  低质量: 3000~6000\n"
            "H.265  — 高质量: 10000~15000  中质量: 5000~8000   低质量: 2000~4000"
        )
        self.edit_bitrate.textChanged.connect(lambda: setattr(self, 'video_bitrate', self.edit_bitrate.text().strip() or "7000"))
        bitrate_row.addWidget(self.edit_bitrate)
        bitrate_row.addWidget(QLabel("Kbps"))

        bitrate_row.addWidget(QLabel("  帧数:"))
        self.edit_fps = QLineEdit("30")
        self.edit_fps.setMaximumWidth(56)
        self.edit_fps.setAlignment(Qt.AlignCenter)
        self.edit_fps.textChanged.connect(lambda: setattr(self, 'video_fps', self.edit_fps.text().strip() or "30"))
        bitrate_row.addWidget(self.edit_fps)
        bitrate_row.addWidget(QLabel("fps"))
        bitrate_row.addStretch()
        grid_settings.addLayout(bitrate_row, 2, 1)

        # 第3行：编码格式 + 码率类型
        codec_container = QHBoxLayout()
        codec_container.setSpacing(4)

        grid_settings.addWidget(QLabel("编码格式:"), 3, 0)
        self.combo_codec = QComboBox()
        codec_list = list(CODEC_MAP.keys())
        self.combo_codec.addItems(codec_list)
        self.combo_codec.setCurrentText("H.265/HEVC")
        self.combo_codec.setToolTip("H.264 → 兼容性好，体积较大\nH.265/HEVC → 高压缩率，质量最佳\nProRes → 后期剪辑用.mov\nDNxHD → 后期剪辑用.mov")
        self.combo_codec.currentTextChanged.connect(lambda v: setattr(self, 'video_codec', v))
        self.combo_codec.setMaximumWidth(130)
        codec_container.addWidget(self.combo_codec)

        codec_container.addWidget(QLabel("  码率类型:"))
        self.combo_rate_control = QComboBox()
        self.combo_rate_control.addItems(["VBR", "CBR", "CQP"])
        self.combo_rate_control.setCurrentText("VBR")
        self.combo_rate_control.setToolTip(
            "VBR → 可变码率，画质优先（推荐）\n"
            "CBR → 恒定码率，文件大小可控\n"
            "CQP → 恒定质量，专业调优用"
        )
        self.combo_rate_control.currentTextChanged.connect(lambda v: setattr(self, 'rate_control', v))
        self.combo_rate_control.setMaximumWidth(70)
        codec_container.addWidget(self.combo_rate_control)
        codec_container.addStretch()
        grid_settings.addLayout(codec_container, 3, 1)

        # 第4行：文件名前缀 + 并发
        grid_settings.addWidget(QLabel("文件名前缀:"), 4, 0)
        prefix_row = QHBoxLayout()
        prefix_row.setSpacing(4)
        self.edit_prefix = QLineEdit("合并视频")
        self.edit_prefix.setMaximumWidth(140)
        prefix_row.addWidget(self.edit_prefix)

        prefix_row.addWidget(QLabel("  并发:"))
        self.combo_threads = QComboBox()
        self.combo_threads.addItems(["1", "2", "4", "8"])
        self.combo_threads.setCurrentText("1")
        self.combo_threads.setToolTip(
            "并发任务数，建议根据CPU/GPU核心数设置：\n"
            "GPU编码 → 4~8个均可\n"
            "数值越高内存占用越大"
        )
        self.combo_threads.currentTextChanged.connect(lambda v: setattr(self, 'thread_count_val', v))
        self.combo_threads.setMaximumWidth(56)
        prefix_row.addWidget(self.combo_threads)
        prefix_row.addWidget(QLabel("任务"))
        prefix_row.addStretch()
        grid_settings.addLayout(prefix_row, 4, 1)

        # ---- 右列：合并设置 ----
        right_col = QVBoxLayout()
        right_col.setSpacing(4)
        right_col.addWidget(grp_settings, 1)

        mid_row.addLayout(right_col, 1)

        main_layout.addLayout(mid_row, 1)

        # ==================== 处理日志 ====================
        grp_log = QGroupBox("处理日志")
        log_layout = QVBoxLayout(grp_log)
        log_layout.setContentsMargins(0, 0, 0, 0)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        log_layout.addWidget(self.log_text)
        main_layout.addWidget(grp_log, 2)

        # ==================== 进度条 ====================
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(10)
        main_layout.addWidget(self.progress_bar)

        # ==================== 底部：状态 + 按钮 ====================
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(6)

        self.lbl_status = QLabel("准备就绪")
        self.lbl_status.setObjectName("statusLabel")
        self.lbl_status.setFrameStyle(QFrame.StyledPanel | QFrame.Sunken)
        bottom_row.addWidget(self.lbl_status, 1)

        self.btn_start = QPushButton("开始合并")
        self.btn_start.clicked.connect(self.start_merging)
        bottom_row.addWidget(self.btn_start)

        self.btn_stop = QPushButton("停止")
        self.btn_stop.setProperty("class", "danger")
        self.btn_stop.clicked.connect(self.stop_merging)
        self.btn_stop.setEnabled(False)
        bottom_row.addWidget(self.btn_stop)

        btn_clear = QPushButton("清空日志")
        btn_clear.setProperty("class", "secondary")
        btn_clear.clicked.connect(self.clear_log)
        bottom_row.addWidget(btn_clear)

        btn_exit = QPushButton("退出")
        btn_exit.setProperty("class", "secondary")
        btn_exit.clicked.connect(self.close)
        bottom_row.addWidget(btn_exit)

        main_layout.addLayout(bottom_row)

        # 最后加载预设（需要UI就绪后才能填充）
        self._load_presets()

    # ==================== 槽函数 ====================

    def eventFilter(self, obj, event):
        """处理拖拽文件夹到 QLineEdit"""
        if obj in (self.edit_folder_a, self.edit_folder_b, self.edit_output):
            if event.type() == QDragEnterEvent.DragEnter:
                if event.mimeData().hasUrls():
                    event.acceptProposedAction()
                    return True
            elif event.type() == QDropEvent.Drop:
                urls = event.mimeData().urls()
                if urls:
                    path = urls[0].toLocalFile()
                    if os.path.isdir(path):
                        obj.setText(path)
                        # 同步更新对应的变量
                        if obj == self.edit_folder_a:
                            self.folder_a = path
                        elif obj == self.edit_folder_b:
                            self.folder_b = path
                        elif obj == self.edit_output:
                            self.output_folder = path
                return True
        return super().eventFilter(obj, event)

    def _select_folder(self, target):
        folder = QFileDialog.getExistingDirectory(self, "选择文件夹")
        if folder:
            if target == "a":
                self.edit_folder_a.setText(folder)
                self.folder_a = folder
            elif target == "b":
                self.edit_folder_b.setText(folder)
                self.folder_b = folder
            elif target == "output":
                self.edit_output.setText(folder)
                self.output_folder = folder

    def _on_mode_changed(self, btn):
        idx = self.mode_group.id(btn)
        mapping = {0: "all", 1: "a_priority", 2: "b_priority", 3: "random"}
        self.combination_mode = mapping.get(idx, "all")
        self._update_combo_count()

    def _update_resolution(self):
        w = self.edit_width.text().strip()
        h = self.edit_height.text().strip()
        if w.isdigit() and h.isdigit():
            self.resolution = f"{w}x{h}"

    def _update_combo_count(self):
        """根据选择的文件夹和模式，计算并显示组合数量"""
        path_a = self.edit_folder_a.text().strip()
        path_b = self.edit_folder_b.text().strip()

        if not path_a or not path_b or not os.path.isdir(path_a) or not os.path.isdir(path_b):
            self.lbl_combo_count.setText("")
            return

        try:
            videos_a = [f for f in os.listdir(path_a) if f.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))]
            videos_b = [f for f in os.listdir(path_b) if f.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))]
        except Exception:
            self.lbl_combo_count.setText("")
            return

        if not videos_a or not videos_b:
            self.lbl_combo_count.setText("文件夹中无视频文件")
            return

        mode = self.combination_mode
        if mode == "all":
            total = len(videos_a) * len(videos_b)
            text = f"共 {total} 个组合 ({len(videos_a)}A × {len(videos_b)}B)"
        elif mode == "a_priority":
            text = f"共 {len(videos_a)} 个组合 (A优先, B循环)"
        elif mode == "b_priority":
            text = f"共 {len(videos_b)} 个组合 (B优先, A循环)"
        elif mode == "random":
            try:
                total = int(self.edit_random_count.text().strip())
                max_possible = len(videos_a) * len(videos_b)
                if total > max_possible:
                    total = max_possible
                text = f"共 {total} 个随机组合 (总可能 {max_possible})"
            except ValueError:
                text = f"A面 {len(videos_a)} 个, B面 {len(videos_b)} 个视频"
        else:
            text = ""

        self.lbl_combo_count.setText(text)

    # ==================== 预设系统 ====================

    def _presets_file_path(self):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "presets.json")

    def _load_presets(self):
        """加载预设：默认预设 + presets.json 用户预设"""
        self.combo_preset.blockSignals(True)
        self.combo_preset.clear()
        self.combo_preset.addItem("▼ 选择预设方案...")
        self._presets_data = {}
        self._default_preset_names = set(DEFAULT_PRESETS.keys())

        # 1. 添加默认预设
        for name, settings in DEFAULT_PRESETS.items():
            self._presets_data[name] = dict(settings)
            self.combo_preset.addItem(name)

        # 2. 加载用户预设（可覆盖同名的默认预设）
        path = self._presets_file_path()
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    user_presets = data.get("presets", {})
                    for name, settings in user_presets.items():
                        self._presets_data[name] = settings
                        # 如果在 combo 中还没有（不是默认预设名），添加
                        if self.combo_preset.findText(name) == -1:
                            self.combo_preset.addItem(name)
            except Exception:
                pass
        self.combo_preset.blockSignals(False)

    def _save_presets_to_disk(self):
        """仅将用户自定义预设写入 presets.json"""
        user_presets = {
            k: v for k, v in self._presets_data.items()
            if k not in self._default_preset_names
        }
        path = self._presets_file_path()
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump({"presets": user_presets}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            QMessageBox.warning(self, "保存预设失败", str(e))

    def _collect_current_settings(self):
        """收集当前合并设置卡片内的所有设置（不含组合模式等）"""
        return {
            "resolution_w": self.edit_width.text().strip(),
            "resolution_h": self.edit_height.text().strip(),
            "video_bitrate": self.edit_bitrate.text().strip(),
            "video_fps": self.edit_fps.text().strip(),
            "video_codec": self.combo_codec.currentText(),
            "rate_control": self.combo_rate_control.currentText(),
            "filename_prefix": self.edit_prefix.text().strip(),
            "thread_count": self.combo_threads.currentText(),
        }

    def _apply_settings(self, settings):
        """将 settings dict 应用到合并设置卡片内的所有控件（不改动组合模式等）"""
        self.edit_width.setText(settings.get("resolution_w", "720"))
        self.edit_height.setText(settings.get("resolution_h", "1280"))
        self.edit_bitrate.setText(settings.get("video_bitrate", "7000"))
        self.edit_fps.setText(settings.get("video_fps", "30"))
        codec = settings.get("video_codec", "H.265/HEVC")
        if codec in CODEC_MAP:
            self.combo_codec.setCurrentText(codec)
        rc = settings.get("rate_control", "VBR")
        if rc in ("VBR", "CBR", "CQP"):
            self.combo_rate_control.setCurrentText(rc)
        self.edit_prefix.setText(settings.get("filename_prefix", "合并视频"))
        self.combo_threads.setCurrentText(settings.get("thread_count", "1"))

    def _on_preset_changed(self, index):
        """选择预设时自动应用"""
        if index <= 0:
            return
        name = self.combo_preset.currentText()
        if name in self._presets_data:
            self._apply_settings(self._presets_data[name])

    def _save_current_preset(self):
        """保存当前设置为预设"""
        from PyQt5.QtWidgets import QInputDialog
        name, ok = QInputDialog.getText(self, "保存预设", "请输入预设名称:", text="")
        if not ok or not name.strip():
            return
        name = name.strip()
        if name in self._default_preset_names:
            QMessageBox.information(self, "保存预设", "默认预设名称不可用，请使用其他名称")
            return
        if name in self._presets_data:
            reply = QMessageBox.question(self, "覆盖预设", f"预设「{name}」已存在，是否覆盖？",
                                         QMessageBox.Yes | QMessageBox.No)
            if reply != QMessageBox.Yes:
                return
        self._presets_data[name] = self._collect_current_settings()
        self._save_presets_to_disk()
        self._load_presets()
        # 选中刚保存的项
        idx = self.combo_preset.findText(name)
        if idx >= 0:
            self.combo_preset.setCurrentIndex(idx)

    def _delete_preset(self):
        """删除选中的预设（默认预设不可删除）"""
        name = self.combo_preset.currentText()
        if not name or name == "▼ 选择预设方案...":
            QMessageBox.information(self, "删除预设", "请先选择一个预设方案")
            return
        if name in self._default_preset_names:
            QMessageBox.information(self, "删除预设", "默认预设不可删除")
            return
        reply = QMessageBox.question(self, "删除预设", f"确定删除预设「{name}」？",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return
        self._presets_data.pop(name, None)
        self._save_presets_to_disk()
        self._load_presets()

    def _on_message(self, msg):
        self.log_text.append(msg)
        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.log_text.setTextCursor(cursor)

    def _on_progress(self, processed, total):
        self.processed_videos = processed
        self.progress_bar.setMaximum(max(total, 1))
        self.progress_bar.setValue(processed)
        percent = (processed / total * 100) if total > 0 else 0
        if processed == total:
            self.lbl_status.setText(f"完成: {processed} 个视频已生成")
        else:
            self.lbl_status.setText(f"处理中: {processed}/{total} ({percent:.1f}%)")

    def _update_elapsed_time(self):
        """每秒更新状态栏显示实时用时"""
        if self.start_time == 0:
            return
        elapsed = time.time() - self.start_time
        if elapsed < 60:
            time_str = f"{elapsed:.1f}秒"
        else:
            time_str = f"{int(elapsed // 60)}分{int(elapsed % 60)}秒"
        # 保留当前进度前缀
        current = self.lbl_status.text()
        if "用时" in current:
            base = current.rsplit("（", 1)[0]
        else:
            base = current
        self.lbl_status.setText(f"{base}（用时 {time_str}）")

    def _on_finished(self):
        self._elapsed_timer.stop()
        elapsed = time.time() - self.start_time
        if elapsed < 60:
            time_str = f"{elapsed:.1f}秒"
        else:
            time_str = f"{int(elapsed // 60)}分{int(elapsed % 60)}秒"
        self.lbl_status.setText(f"处理完成，共耗时 {time_str}")
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.stop_event.clear()

        # 自动打开输出文件夹
        output_path = self.edit_output.text().strip()
        if output_path and os.path.isdir(output_path):
            try:
                os.startfile(output_path)
            except Exception:
                pass

    # ==================== 业务逻辑 ====================

    def find_ffmpeg(self):
        """查找 FFmpeg：优先 exe 同级的 bin 目录，其次系统 PATH"""
        # 打包后的 exe 同级目录
        base = os.path.dirname(sys.executable)
        local = os.path.join(base, "bin", "ffmpeg.exe")
        if os.path.exists(local):
            return local
        # 开发环境：脚本目录下的 bin
        local2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bin", "ffmpeg.exe")
        if os.path.exists(local2):
            return local2
        # 系统 PATH
        try:
            subprocess.run(
                ['ffmpeg', '-version'],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            return 'ffmpeg'
        except FileNotFoundError:
            pass
        return None

    def _open_ffmpeg_download(self):
        import webbrowser
        webbrowser.open("https://ffmpeg.org/download.html")
        QMessageBox.information(self, "下载FFmpeg", "请下载FFmpeg并解压到程序目录下的bin文件夹中")

    def clear_log(self):
        self.log_text.clear()

    def _find_no_audio_videos(self):
        """扫描A/B文件夹，找出所有无音频的视频文件路径"""
        no_audio_list = []
        for folder in [self.folder_a, self.folder_b]:
            if not folder or not os.path.isdir(folder):
                continue
            for f in sorted(os.listdir(folder)):
                if f.lower().endswith(('.mp4', '.mov', '.avi', '.mkv')):
                    path = os.path.join(folder, f)
                    if not VideoMergerWorker._has_audio(self.ffmpeg_path, path):
                        no_audio_list.append(f"  • {os.path.basename(folder)}/{f}")
        return no_audio_list

    def start_merging(self):
        if not self.ffmpeg_path:
            QMessageBox.critical(
                self, "错误",
                "未找到FFmpeg！请先安装FFmpeg并添加到系统PATH或程序目录下的bin文件夹中。"
            )
            return

        # 记录开始时间（仅首次）
        self.start_time = time.time()

        self.folder_a = self.edit_folder_a.text().strip()
        self.folder_b = self.edit_folder_b.text().strip()
        self.output_folder = self.edit_output.text().strip()
        self.filename_prefix = self.edit_prefix.text().strip()
        self.video_codec = self.combo_codec.currentText()
        self.video_bitrate = self.edit_bitrate.text().strip() or "7000"
        self.video_fps = self.edit_fps.text().strip() or "30"
        self.rate_control = self.combo_rate_control.currentText()

        if not all([self.folder_a, self.folder_b, self.output_folder]):
            QMessageBox.critical(self, "错误", "请选择所有必需的文件夹!")
            return

        if not self.filename_prefix:
            QMessageBox.critical(self, "错误", "请输入输出文件名前缀!")
            return

        try:
            os.makedirs(self.output_folder, exist_ok=True)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"无法创建输出文件夹: {str(e)}")
            return

        if self.combination_mode == "random":
            try:
                val = int(self.edit_random_count.text().strip())
                if val <= 0:
                    raise ValueError
                self.random_count = str(val)
            except ValueError:
                QMessageBox.critical(self, "错误", "请输入有效的随机组合数量（正整数）!")
                return

        # ── 预检查视频音频 ──
        self.continue_no_audio = False
        no_audio_list = self._find_no_audio_videos()
        if no_audio_list:
            msg = (
                "检测到以下视频文件没有音频信息：\n\n"
                + "\n".join(no_audio_list[:10])
                + ("\n  ...及其他" if len(no_audio_list) > 10 else "")
                + "\n\n是否继续合并？\n"
                "  • 点击「是」→ 继续合并，无音频的视频将仅合并画面\n"
                "  • 点击「否」→ 取消本次操作"
            )
            reply = QMessageBox.question(
                self, "检测到无音频视频", msg,
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply != QMessageBox.Yes:
                self.lbl_status.setText("用户取消了合并")
                return
            self.continue_no_audio = True

        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.log_text.clear()
        self.progress_bar.setValue(0)
        self.lbl_status.setText("正在启动...")
        self._elapsed_timer.start(1000)  # 每秒更新用时
        self.stop_event.clear()

        self.worker = VideoMergerWorker(self, self.signals)
        self.worker.start()

    def stop_merging(self):
        self._elapsed_timer.stop()
        self.stop_event.set()
        self._on_message("正在停止处理，请稍候...")
        self.btn_stop.setEnabled(False)


# ==================== 入口 ====================

if __name__ == "__main__":
    try:
        app = QApplication(sys.argv)
        app.setStyle("Fusion")  # 使用Fusion作为基础样式
        window = VideoMergerApp()
        window.show()
        sys.exit(app.exec_())
    except Exception as e:
        with open("error.log", "w") as f:
            f.write(traceback.format_exc())
        # 此时可能还没初始化GUI，用tk后备
        try:
            import tkinter.messagebox
            tkinter.messagebox.showerror("崩溃报告", f"程序崩溃:\n{str(e)}\n详细信息已保存到error.log")
        except Exception:
            print(f"程序崩溃: {str(e)}")
