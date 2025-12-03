# dji-rtmp-ros2-bridge

ROS 2 Python 節點，把 DJI RC 2 / DJI Fly 推送的 RTMP 影像解碼並發布到 `dji_mini4_pro/image_raw`。預設不需 stream key，最短 URL `rtmp://<IP>:1935/live`。

## 快速開始
1) 載入 ROS 環境並建置  
```bash
source /opt/ros/<distro>/setup.bash   # 例：humble、foxy
colcon build --packages-select rtmp_image_bridge --symlink-install
source install/setup.bash
```

2) 一鍵啟動（需 Docker daemon）  
```bash
./run_rtmp_bridge.sh
```
- 會啟動 MediaMTX 並印出 RTMP URL（預設無 key，最短 URL）。  
- 若 RTMP 在別台：`HOST_IP=<那台IP> ./run_rtmp_bridge.sh`  
- 若需 key：`STREAM_KEY=mykey ./run_rtmp_bridge.sh`

3) 在 DJI Fly (RC 2) RTMP 設定貼上腳本印出的 URL；推流後 ROS topic：`dji_mini4_pro/image_raw`。

更多細節（參數、故障排除）請見 `rtmp_image_bridge/README.md`。
