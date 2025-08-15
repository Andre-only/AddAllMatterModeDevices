#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
该脚本适用于matter灯泡、matter插座、matter开关-安卓app配网压力测试，需实时抓取模组打印log，需用到继电器控制设备进入配网状态，
目前不适用于非matter灯、非matter插座、非matter开关，因为目前app解绑设备，设备不会进入配网状态，等合并wifi新基线后可用

1. USB线连接Matter设备、App到电脑的USB口
2. 通过python-serial一直抓取设备端日志并且按天保存txt文件，并保存在该执行脚本目录下-COMLogs/{dk}/COM{num}
3.通过python-os.system-执行adb logcat抓取App端日志，并且按照分钟保存txt文件，并保存在该执行脚本目录下-applog/{uuid}
4.将设备的二维码存放在手机相册中，且要显示排序在第一张图片的位置
5.通过UI自动化脚本执行安卓App扫描配网流程
6.配网时长统计
  6.1 Android统计输入密码后点击下一步到配网完成的时间做为配网时长
7.配网后操作
  7.1 配网成功，通过App端移除设备，使设备再次进入配网状态，通过读取模组log判断设备是否处于配网状态
  7.2 配网失败，记录App端提示的报错信息，，把app截图保存在该执行脚本目录下-测试设备截图/{uuid}，在进行错误记录，并重启设备使设备再次进入配网状态
配网失败后，通过继电器对设备进行重置，继续配网-灯泡；上下电次数；插座-GPIO脚拉低；开关-GPIO脚拉低
8. 将测试结果记录在excel表格中（执行开始时间，APP出现提示文字的时间点，执行时长，执行结果），并且按天保存Excel文件，并保存在该执行脚本目录下-数据/{dk}
9.建议部署到本地电脑Jenkins上执行脚本
"""
"""
1.执行脚本-只需修改下面这些参数，按照自己实际情况修改即可
2.不同的手机类型，脚本初始化时的页面元素定位不一样，需按照使用文档修改两个地方的元素定位即可
3.在Jenkins上执行-需把本地电脑python第三方包的路径添加进来-找到client_base.py文件，sys.path.append('python第三方包的路径\\site-packages')
4.执行该文件即可
5.若想同时执行多个其他类型设备，可在该脚本目录新建一个.py文件，文件名称自定，把该脚本复制粘贴到新建的.py文件，修改实际参数即可使用
"""
from base import do_base
import unittest


class AddDevices(do_base.DoBase):
    # 返回driver设置
    def setup_init(self):
        self.user_name = ""  # app登录账号
        self.word_pass = ""  # app登录账号的密码
        self.name_mace = '免开发插座归档-002_8016'  # app搜索显示的设备名称  免开发插座归档-002_E045  免开发插座归档-002_E0A0
        self.dk = '80FBF0818016'  # 设备dk
        self.wifiword='123456789'  # 需连接的WiFi密码
        self.JD_com_port = '19'  # 继电器com口  6
        self.device_com = '28'  # 模组log的com口 8
        self.delay_check=32 #模组日志检查最长时间/秒
        self.file_name = 'WiFi新基线免开发非计量插座配网'  # Excel文件名称
        self.product_type = '插座'  # 继电器控制设备供电，则写灯泡，否则都写插座or开关
        self.order_devices = {'配网': ['', 'scan']}  # 模组打印的命令-设备进入配网状态时打印的标志信息  get work state :1  wpa_driver_scan_start_cb
        self.APP_add_way='近场发现'#app添加设备的方式：扫码添加or近场发现，扫码添加-需提前把配网二维码放到手机相册里面
        self.lists_run = ['正常']  # 执行场景 继电器控制灯泡供电才能配置断电场景 ['断电','正常']
        self.EV_wait_time_list=[15, 25]#self.lists_run包含断电时，该参数是配网过程中，在这时间范围内随机断电后通电-输入密码，点击下一步，开始计时；不包含断电时，则不需关注该参数
        self.driver_uuid = '31026783440021V'  # 执行adb devices 后uuid
        self.appName='移联万物'#APP名称：移联万物or wonderfree or
        self.EV_nums=1#进入配网控制次数
        self.check_add_sta = False  # 是否通过模组log判断设备是否处于配网状态，若是，则填写True，否则填False
        self.AddConFailNumsMax=3#连续配网失败超过多少次后去控制手机关闭后开启手机蓝牙


if __name__ == '__main__':
    unittest.main()