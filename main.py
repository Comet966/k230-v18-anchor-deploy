# -*- coding: utf-8 -*-
"""CanMV v1.8 K230 钢珠 AnchorBaseDet 部署程序。

SD 卡部署目录：
    /sdcard/steel_ball/main.py
    /sdcard/steel_ball/best_AnchorBaseDet_can2_5_s_20260724202407.kmodel

本程序使用 CanMV v1.8 固件自带的 libs.PlatTasks.DetectionApp，
新模型的 Anchor 必须与下面的配置一致，不能与旧模型混用。
"""

import os
import gc

from libs.PlatTasks import DetectionApp
from libs.PipeLine import PipeLine
from libs.Utils import ScopedTiming


MODEL_ROOT = "/sdcard/steel_ball"
MODEL_PATH = MODEL_ROOT + "/best_AnchorBaseDet_can2_5_s_20260724202407.kmodel"

LABELS = ["ball"]
MODEL_INPUT_SIZE = [320, 320]
RGB888P_SIZE = [640, 360]
DISPLAY_MODE = "lcd"
DISPLAY_SIZE = None

CONFIDENCE_THRESHOLD = 0.40
NMS_THRESHOLD = 0.50
NMS_OPTION = False
MODEL_TYPE = "AnchorBaseDet"
STRIDES = [8, 16, 32]
ANCHORS = [
    8, 9, 14, 14, 19, 17,
    22, 23, 26, 25, 32, 31,
    32, 36, 38, 36, 42, 46,
]
PRINT_EVERY_N_FRAMES = 10


def print_centers(result, frame_index):
    """按 Canaan AnchorBaseDet 结果格式输出每个目标的中心坐标。"""
    if frame_index % PRINT_EVERY_N_FRAMES != 0:
        return

    centers = []
    if result:
        for det in result:
            try:
                class_id = int(det[0])
                score = float(det[1])
                x1 = float(det[2])
                y1 = float(det[3])
                x2 = float(det[4])
                y2 = float(det[5])
                centers.append(
                    (class_id, int((x1 + x2) / 2), int((y1 + y2) / 2), score)
                )
            except (TypeError, ValueError, IndexError):
                # 只输出已确认的 AnchorBaseDet 记录，不让调试输出影响主循环。
                break

    print("[ball] count=%d centers(class,x,y,score)=%s" % (len(centers), centers))


def main():
    pipeline = None
    detector = None

    try:
        # MicroPython 固件可能没有 os.path，使用 open() 检查模型文件。
        try:
            model_file = open(MODEL_PATH, "rb")
            model_file.close()
        except OSError:
            raise RuntimeError("找不到模型：" + MODEL_PATH)

        pipeline = PipeLine(
            rgb888p_size=RGB888P_SIZE,
            display_mode=DISPLAY_MODE,
            display_size=DISPLAY_SIZE,
        )
        pipeline.create()
        display_size = pipeline.get_display_size()

        detector = DetectionApp(
            "video",
            MODEL_PATH,
            LABELS,
            MODEL_INPUT_SIZE,
            ANCHORS,
            MODEL_TYPE,
            CONFIDENCE_THRESHOLD,
            NMS_THRESHOLD,
            RGB888P_SIZE,
            display_size,
            debug_mode=0,
        )
        detector.config_preprocess()
        print("[ball] CanMV v1.8 AnchorBaseDet model started")
        print("[ball] input=%s display=%s" % (MODEL_INPUT_SIZE, display_size))

        frame_index = 0
        while True:
            os.exitpoint()
            with ScopedTiming("total", 1):
                frame = pipeline.get_frame()
                result = detector.run(frame)
                detector.draw_result(pipeline.osd_img, result)
                print_centers(result, frame_index)
                pipeline.show_image()
                frame_index += 1
                gc.collect()

    except KeyboardInterrupt:
        print("[ball] stopped by user")
    except BaseException as error:
        print("[ball] error:", error)
        raise
    finally:
        if detector is not None:
            try:
                detector.deinit()
            except BaseException as error:
                print("[ball] detector cleanup error:", error)

        if pipeline is not None:
            try:
                pipeline.destroy()
            except BaseException as error:
                print("[ball] pipeline cleanup error:", error)

        gc.collect()


main()
