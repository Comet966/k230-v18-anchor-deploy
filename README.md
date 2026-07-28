# K230 v1.8 新钢珠模型部署包

该目录对应 `steel_ball.zip` 中的新模型：`AnchorBaseDet`、单类别 `ball`、
输入 320×320、nncase 2.11.0。它使用 CanMV v1.8 固件提供的
`libs.PlatTasks.DetectionApp` 和 `libs.PipeLine`。

## SD 卡文件

在板上创建目录 `/sdcard/steel_ball/`，复制：

```text
main.py
best_AnchorBaseDet_can2_5_s_20260724202407.kmodel
```

最终路径必须是：

```text
/sdcard/steel_ball/main.py
/sdcard/steel_ball/best_AnchorBaseDet_can2_5_s_20260724202407.kmodel
```

如果需要上电自启动，将同一个 `main.py` 另存为 `/sdcard/main.py`；模型仍放在
`/sdcard/steel_ball/`，不要修改脚本中的 `MODEL_ROOT`。

## 固件要求

v1.8 固件必须提供：

```text
/sdcard/libs/PlatTasks.py
/sdcard/libs/PipeLine.py
/sdcard/libs/Utils.py
```

如果提示 `No module named 'libs'`，说明当前镜像不是带 AI Demo 封装的 CanMV v1.8
镜像。

## 运行效果

程序使用 ST7701 LCD 显示检测结果，默认摄像头推理流为 640×360。串口每 10 帧
输出一次所有钢珠的中心坐标和置信度。新模型的 Anchor 已写入 `main.py`，不能
替换成旧 AnchorBaseDet 模型的配置。
