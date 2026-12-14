# 风铃村的小信使 · Windbell Village

<img align="right" width="210" src="assets/windbell-village.gif" alt="电脑模拟动画。红帽小信使穿过村庄，晃动后摔了一跤，又自己站了起来。">

一个为 **FoloToy AI Passport** 做的离线像素小世界。红帽子的小信使从木屋前出发，绕过啄食的小鸡，沿着溪边的小路走上木桥。

试着在他过桥的时候轻轻晃一下设备。他会张开双臂找平衡。晃得快一点，他就会扑通摔倒，扬起一小团尘土。等头顶的星星散去，他又会拍拍衣服继续赶路。

### 怎么玩

开机后小信使会自动出发。先把设备拿稳，等他走上几步再晃动。无需配网。

| 操作 | 效果 |
| --- | --- |
| 轻晃 / 快速晃动 | 踉跄 / 摔倒后自行爬起 |
| 上键 | 循环切换三档步速 |
| 短按下键 | 沿原路折返 |
| 短按确定键 | 停下看风景，再按继续 |
| 长按确定键 | 演示摔倒，无体感芯片也能体验 |

<br clear="right">

体感操作需要带 QMI8658A 的 Motion 版。普通版可用按键。上方 GIF 由固件的绘图代码在电脑上生成，晃动信号来自模拟输入。

## 游戏设置

在村庄中**长按下键约半秒**打开设置。短按确定切换项目，按上键增加、下键减少。**长按确定**保存并返回，重启后沿用已保存的设置。

- 屏幕亮度可调至 10%–100%，默认 80%，调整时即时预览。
- 游戏音量可调至 0%–100%，默认 70%，调整时会试听。选 0% 静音。
- 无操作 15 秒、30 秒、1 分钟、2 分钟或 5 分钟后自动息屏，默认 1 分钟，也可选常亮。按键操作会响起短提示音。有效晃动也能延后息屏，想持续看动画可选常亮。

息屏后按上、下或确定键唤醒，第一次按键只负责亮屏。保存失败时可再次长按确定重试。如果仍然失败，将返回游戏，本次更改仅在当前运行期间生效。

运行 `./tools/preview_settings.sh` 可用 C 编译器和 FFmpeg 在 `build/settings/` 生成设置页预览。

## 在电脑上预览

在 macOS 或 Linux 上安装 Bash、Python 3.9+ 和支持 C11 的编译器。生成动画还需要支持 AddressSanitizer、UBSan 的编译器以及带 libx264 的 FFmpeg。

```sh
git clone https://github.com/lewangdev/windbell-village.git
cd windbell-village
./tools/validate.sh --static
./tools/preview_village.sh
```

打开 `build/village.mp4` 查看 15 秒动画，或查看 `build/contact.png` 对比动作。预览脚本会先对照 7,000 帧局部刷新与整屏重绘的像素结果。主机测试和预览均可在没有设备的情况下运行。

## 构建与刷入

目标为 ESP32-C3，8 MB Flash。使用 ESP-IDF **5.5.3**。可先激活 IDF 环境，或用 `AI_PASSPORT_IDF_ROOT` 指定安装目录。默认目录是 `$HOME/esp/esp-idf-v5.5.3`。

```sh
./tools/build_village.sh
```

脚本会运行主机测试，按 `sdkconfig.defaults` 和 `partitions.csv` 编译，校验分区和合并镜像。完整固件位于 `build/FoloToy-AI-Passport-full.bin`，配套 ELF、MAP 和校验清单位于 `build/firmware/<sha256>/`。

**写入完整镜像会替换设备上的玩法，并可能重置已有设置。** 请先确认目标设备和数据保留需求。在已激活 ESP-IDF 的终端中查看串口，把下方的 `PORT` 替换成目标串口名后再运行写入命令。

```sh
python -m serial.tools.list_ports -v
python -m esptool --chip esp32c3 --port PORT --baud 460800 write_flash 0x0 build/FoloToy-AI-Passport-full.bin
```

## 动画与体感

- [绘制与刷新](main/paint.c) · 将 240 × 320 的画面按 16 行分块。角色移动时，同时更新新旧位置。两块 DMA 缓冲区合计 15 KiB，直接向屏幕传送 RGB565 像素，无需 LVGL 或 PSRAM。
- [散步与失衡](main/village.c) · 用三轴加速度和角速度区分轻晃与快速晃动。过滤孤立的尖峰，设备重新平稳后才接受下一次触发。
- [传感器驱动](components/bsp/src/bsp_motion.c) · 与电量计共用 I²C 总线，在后台采样。启动日志中出现 `Motion: QMI8658A` 表示已识别传感器。
- [村庄](tools/village_art.py) 和 [人物](tools/villager.py) · 修改素材后，在仓库根目录运行 `python3 -B tools/village_art.py`，重新生成 [像素数据](main/village_art.inc)。

## 验证记录

开发版曾在一台 Motion 设备上连续观察 42 秒。四个 10 秒统计窗口均为 **50.0 FPS**，没有记录到超时帧。该次观察确认了芯片识别，未捕捉到实体晃动事件。动作反应另用模拟输入验证。

## 来源与许可

基于 [FoloToy AI Passport](https://github.com/FoloToy/ai-passport) 的板级支持包和 [Pelican Bike Challenge](https://github.com/FoloToy/pelican-bike-challenge) 的直接绘屏实现。保留上游 [MIT 许可](LICENSE)。
