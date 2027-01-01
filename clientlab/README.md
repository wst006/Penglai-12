# 隔离摄影

使用本机已安装的 Minecraft Java 26.4 客户端、JDK 25 与 Python 3.12。在工程根目录执行，最后一个目录名须是新的。

```powershell
python clientlab/capture.py Penglai_12 tools/album.json work/MyAlbum --distance 26 --width 1920 --height 1080 --gamma 0.9 --fabric
python clientlab/capture.py Penglai_12 tools/verify.json work/MyTest --distance 24 --width 1920 --height 1080 --gamma 0.9 --fabric --reopen
python clientlab/stats.py work/MyAlbum/client.csv
```

工具读取 APPDATA 下 .minecraft 的版本清单，核对本地游戏 jar 与已安装依赖。启用 --fabric 时按本机 fabric-loader-0.20.1-26.4 的依赖启动，打包一个临时摄影客户端入口。去掉该选项使用原版。客户端采用离线开发模式，禁用多人，不读账号，不复制个人模组或游戏设置。仅对工作目录下的临时世界副本运行，退出后清理副本。不含游戏程序与资源。

Offscreen 在本次 JVM 里取消窗口显示与鼠标接管。Capture 在游戏主线程隐藏 HUD、关闭游戏自带云层，调用 Screenshot.grab，直接保存主渲染目标的 PNG。首镜头省略 pos 时观察出生位置。指定 pos 会在副本中进入旁观模式，后面依次是脚底 X Y Z、水平角、俯仰角，fov 为游戏视野值。wait 和 after 以秒计，前者配合区块稳定和区段渲染检查，后者在调用本地导览函数后等待。超时保底 42 秒后仍会取景，须复查日志和图像。--reopen 用相同副本保存退出、再次打开。每半秒记录一次加载和性能样本，写图时暂停。

