# rtmp_image_bridge

ROS 2 Python 節點：提供一個本地 RTMP 推流入口，並將 RC 2 / DJI Fly 推送的影像解碼後發布為 `dji_mini4_pro/image_raw`。

## 架構
- RTMP 伺服器：預設走 `rtmp-simple-server`/`MediaMTX`。你可以用 Docker 或直接執行二進位檔。
- ROS 2 節點：訂閱 RTMP 入口 URL，從 RTMP 拉流（OpenCV `VideoCapture`），轉成 `sensor_msgs/Image` 並發布。
- 預設不需要 stream key，最短 URL：`rtmp://<本機IP>:1935/live`。如需 key，可自行指定。

## 依賴
- ROS 2 (rclpy, sensor_msgs)
- `cv_bridge`、`python3-opencv`
- RTMP 伺服器（建議 `mediamtx`/`rtsp-simple-server` 或 Docker 版）
- Docker（若使用一鍵腳本）

## 快速使用
0. 前置  
   ```bash
   source /opt/ros/<distro>/setup.bash   # 例：humble、foxy
   ```

1. 建置  
   ```bash
   colcon build --packages-select rtmp_image_bridge --symlink-install
   source install/setup.bash
   ```

2. 一鍵啟動（需 Docker daemon 已啟動）  
   ```bash
   ./run_rtmp_bridge.sh
   ```
   - 預設不帶 key，URL 最短：`rtmp://<本機IP>:1935/live`
   - RTMP 伺服器在別台：`HOST_IP=<那台IP> ./run_rtmp_bridge.sh`
   - 若需自訂 key：`STREAM_KEY=mykey ./run_rtmp_bridge.sh` → URL 變 `rtmp://<IP>:1935/live/mykey`

3. DJI RC 2 填入步驟 2 印出的 RTMP URL；推流成功後，節點會發布：
   - Topic: `dji_mini4_pro/image_raw`
   - Frame ID: `dji_mini4_pro_optical_frame`

4. 若不用腳本、手動啟動  
   - RTMP 伺服器（Docker）：
     ```bash
     docker run --rm -p 1935:1935 -p 8554:8554 \
       -v $(pwd)/rtmp_image_bridge/config/mediamtx.yml:/mediamtx.yml \
       bluenviron/mediamtx:latest
     ```
   - ROS 2 節點：
     ```bash
     ros2 run rtmp_image_bridge rtmp_receiver --ros-args -p rtmp_base_url:=rtmp://127.0.0.1:1935/live
     # 自訂 key：
     # ros2 run rtmp_image_bridge rtmp_receiver --ros-args -p rtmp_base_url:=rtmp://127.0.0.1:1935/live -p stream_key:=mykey
     ```
   終端會印出 RTMP URL，貼到 DJI Fly 即可。

## 參數
- `rtmp_base_url` (string, default `rtmp://127.0.0.1:1935/live`): RTMP 伺服器入口。
- `stream_key` (string, default 空字串): 預設不需要 key；若設定則會附加在 URL 後段。
- `frame_id` (string, default `dji_mini4_pro_optical_frame`)
- `fps` (int, default `30`): 用於節流發布。

## 驗證
```bash
ros2 topic echo /dji_mini4_pro/image_raw
```

## 故障排除
- `Package 'rtmp_image_bridge' not found`: 已 `colcon build` 並 `source install/setup.bash` 嗎？先 `source /opt/ros/<distro>/setup.bash` 再 build。
- 無法連線：確認 Docker 在跑、RTMP 伺服器有聽 1935（`docker ps`、`nc -vz <IP> 1935`）。
- 卡在等待畫面：確定 RC 2 正在推流且 URL 輸入正確；若改了 IP，記得同步更新 RC 2 的 URL。
- CPU 偏高：調低 `fps` 或在 RTMP 伺服器端壓縮。
