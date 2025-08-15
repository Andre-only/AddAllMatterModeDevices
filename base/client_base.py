#!/usr/bin/python
# -*- coding: utf-8 -*-
import os,sys
sys.path.append('C:\\Users\\DELL\\PycharmProjects\\pythonProject2\\venv\\Lib\\site-packages')#本地电脑python第三方包的路径添加进来
import time
import uiautomator2
from base.test_base import TestBase
import setting.driver_setting as driver_setting
import atx
import inspect
import datetime
import serial

class ClientBase(TestBase):

    # 开始测试前会调用，根据子类对象的setup_init()返回的 attribute 生成相应driver list
    def setUp(self):
        self.open_hex = 'A0 01 01 A2'  # 继电器开命令
        self.close_hex = 'A0 01 00 A1'  # 继电器关命令
        self.light_send=[self.close_hex,self.open_hex]#灯泡-脚本给继电器发送的命令顺序
        self.Notlight_send = [self.open_hex,self.close_hex]  # 插座、开关-脚本给继电器发送的命令顺序
        super().setUp()
        self.setup_init()
        self.driver0 = uiautomator2.connect(self.driver_uuid)
        self.driver0.healthcheck()
        ##连接手机,手机的udid放在driver首位
        self.driver1 = atx.connect(self.driver_uuid)##连接手机
        self.width, self.height = self.driver0.window_size()
        self.add_app_start_list = {
            '31026783440021V': [
                '//*[@resource-id="com.bbk.launcher2:id/overview_panel"]/android.widget.FrameLayout[2]/android.widget.FrameLayout[1]','',
                '//*[@resource-id="com.android.systemui:id/vivo_super_qs_tile_layout"]/android.widget.Switch[3]/android.widget.FrameLayout[1]/android.view.ViewGroup[1]/android.widget.ImageView[1]',
                '//*[@resource-id="com.android.systemui:id/qs_bluetooth_settings"]',
                ['//*[@resource-id="android:id/list"]/android.widget.LinearLayout[1]/android.widget.RelativeLayout[1]/android.widget.LinearLayout[1]',
                 '//*[@resource-id="com.android.settings:id/scanning_text"]']
            ],
            'WK69FQDEYLMFRCUC': ['//*[@resource-id="com.oppo.launcher:id/snapshot"]','com.oppo.launcher:id/clear_all_panel',
                                 '//*[@resource-id="com.android.systemui:id/quick_qs_panel"]/android.view.ViewGroup[1]/android.widget.Switch[4]/android.widget.FrameLayout[1]/android.view.ViewGroup[1]/android.widget.ImageView[1]',
                                 '','//*[@resource-id="com.coloros.wirelesssettings:id/switchWidget"]'],
            'OF6LMFYHWK6XWGOR': [
                '//*[@resource-id="com.oppo.launcher:id/overview_panel"]/android.widget.FrameLayout[2]/android.view.View[1]',
                'com.oppo.launcher:id/clear_all_panel',
                '//*[@resource-id="com.android.systemui:id/quick_qs_panel"]/android.view.ViewGroup[1]/android.widget.Switch[3]/android.widget.FrameLayout[1]/android.view.ViewGroup[1]/android.widget.ImageView[1]',
                '','//*[@resource-id="com.coloros.wirelesssettings:id/switchWidget"]']
        }#uuid：[xpath定位(手机后台卡片定位)，resourceId（删除按钮）[若删除按钮不能把手机后台运行的软件杀掉，可尝试向上滑动，填写空字符即可],手机下拉-蓝牙图标按钮，更多蓝牙设置[无该操作，该位置填写空字符即可]，手机蓝牙设置界面-蓝牙开关按钮]
        self.all_and = False  # 代码执行结束标志
        self.check_order = False  # 模组日志线程进入对比日志的标志
        self.device_flag = False  # 模组此时是否处于配网状态
        self.app_del_device_falg = False  # app成功解绑设备的标志
        self.do_one = '配网'#self.order_devices字典里面的key,用来匹配模组日志信息
        self.device_log_store=[]#存储模组部分log
        self.run_appPackage=driver_setting.all_appPackage.get(self.appName).get('appPackage')
        self.AddContinuousFailNums = 0  # 连续配网失败次数初始化为0
        self.ser = serial.Serial(port='COM' + self.JD_com_port, baudrate=9600, timeout=0.5)#连接继电器
        if '灯泡' in self.product_type:
            self.get_com_log(self.open_hex)  # 先开启继电器给灯泡供电
        else:
            self.get_com_log(self.close_hex)  # 先关闭继电器

    def tearDown(self):
        # self.driver0.app_stop_all()
        super().tearDown()


    def open_uiautomator2(self):##初始化，手机开启uiautomator2服务器
        os.system("python3 -m uiautomator2 init --serial %s" %(driver_setting.udids[0]))

    def get_scrreen(self,s_driver,s_file,s_name):
        #手机截图
        file_one=s_file+ '/'
        if not os.path.exists(file_one):
            print(f'{file_one}文件夹不存在，需创建文件夹')
            os.makedirs(file_one)
        file = file_one + s_name + str(int(time.time())) + '.png'
        s_driver.screenshot(file)
        return file

    def control_nums(self):
        print(str(inspect.stack()[0][3]).center(80,'='))
        if '灯泡' in self.product_type:
            send_list=self.light_send
        else:
            send_list = self.Notlight_send
        for send_one in range(len(send_list)):
            self.get_com_log(send_list[send_one])
            if send_one == 0:
                time.sleep(9)
        time.sleep(4)


    def get_com_log(self,send_order):
        #控制继电器开、关
        print(str(inspect.stack()[0][3]).center(80, '='))
        ser = self.ser
        ser.write(bytes.fromhex(send_order))

    def run_get_app_log(self,uuid,a):
        # 执行命令
        log_file = f'./applog/{uuid}'
        if not os.path.exists(log_file):
            print('文件夹不存在，需创建文件夹')
            os.makedirs(log_file)
        # now_time = date.today().strftime("%Y%m%d%H%M")
        now_time =datetime.datetime.now().strftime('%Y%m%d%H%M')
        log_app_file = log_file + '/' + now_time + '.txt'
        if not os.path.exists(log_app_file):
            print(now_time + '.txt文件不存在，需创建文件')
            file_txt = open(log_app_file, 'w')
            file_txt.close()
        print(os.system(f'adb -s  {uuid} logcat >{log_app_file}'))