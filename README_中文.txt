马来西亚 JPJ 车牌追踪器（网页 + Excel）
========================================
文件：
- tracker.xlsx：全马车牌表、号码变化历史、使用说明
- dashboard.html：可用手机/电脑浏览器打开的网页看板
- update_tracker.py：抓取公开页面并更新 Excel 和网页
- latest_data.json / update_log.txt：首次成功更新后自动产生

初始快照：2026-12-27 06:40 MYT，来自 Paul Tan 公共追踪页面。
这不是 JPJ 官方实时 API。

使用：
1. 安装 Python 3：https://www.python.org/downloads/
2. 在本文件夹打开终端，执行：
   pip install requests pandas openpyxl lxml
3. 执行：
   python update_tracker.py
4. 成功后打开 dashboard.html 或 tracker.xlsx。

每小时自动更新：
Windows：打开任务计划程序，创建基本任务；每天触发并设定每隔 1 小时重复；操作为启动程序 python.exe，参数填 update_tracker.py 完整路径，起始位置填本文件夹。电脑需开机联网。
Mac：使用 crontab -e，加入：
0 * * * * cd /你的文件夹路径 && /usr/bin/python3 update_tracker.py

注意：
- 网页是本机 HTML，不是已经发布到互联网的公开网站。
- 自动更新依赖电脑/服务器每小时运行脚本；单独打开 HTML 不会自动联网。
- 网站可能改版、限流或阻止自动抓取；失败会记录在 update_log.txt，保留旧数据。
- JPJ 官方查询有验证码；此工具不会绕过验证码。重要注册/预订以 JPJ 官方记录为准。
- Running number 不代表某号码可购买或预留；竞标请另查 JPJeBid。
官方查询：https://www.jpj.gov.my/en/inquiry-of-latest-registration-number/
数据来源：https://www.paultan.org/jpj-running-number/
