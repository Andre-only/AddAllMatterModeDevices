#!/usr/bin/env python
# -*- coding:utf-8 -*-
#自动化操作app——UI进行配网
from base import client_base
import time
import threading
import random
from utils.Writer_Excel import writeXlsx
import inspect

class DoBase(client_base.ClientBase):
    def test_all(self):
        print(str(inspect.stack()[0][3]).center(80, '='))
        T_nums=[]
        t = threading.Thread(target=self.app_one)
        T_nums.append(t)
        for t_num in range(len(T_nums)):
            T_nums[t_num].start()
        for t_num in range(len(T_nums)):
            T_nums[t_num].join()

    def app_one(self):
        print(str(inspect.stack()[0][3]).center(80, '='))
        T_nums = []
        T_fu_nums=[]
        # app_one_list=[[self.get_com_device_log,(self.device_com, 115200)],[self.app_th_one],[self.run_get_app_log,(self.driver_uuid, '')],[self.check_devices_log,('', '')]]
        app_one_list = [[self.get_com_device_log, (self.device_com, 115200)], [self.app_th_one],
                        [self.run_get_app_log, (self.driver_uuid, '')]]

        for app_one_list_one in app_one_list:
            if len(app_one_list_one)>1:
                t1 = threading.Thread(target=app_one_list_one[0], args=app_one_list_one[1])#读取模组打印日志
                t1.setDaemon(True)
                T_fu_nums.append(t1)
            else:
                t1 = threading.Thread(target=app_one_list_one[0])
                T_nums.append(t1)
        for t_fu_num in range(len(T_fu_nums)):
            T_fu_nums[t_fu_num].start()
        for t_num in range(len(T_nums)):
            T_nums[t_num].start()
        for t_num in range(len(T_nums)):
            T_nums[t_num].join()

    def app_th_one(self):
        print(str(inspect.stack()[0][3]).center(80,'='))
        self.first_one_list = [
            [[self.check_things_app, (self.driver0, self.driver_uuid,self.run_appPackage)]],
            [[self.login_more]]]  # 初始化操作
        if self.first_one(self.first_one_list):
            if not self.device_flag:
                for fnum in range(self.EV_nums):
                    self.control_nums()
                time.sleep(5)
            if self.check_add_sta:
                self.check_order =True
                self.app_del_device_falg = True
                self.do_check_time=time.time()
                start_wait_device_flag=time.time()
                while True:
                    if self.device_flag:
                        break
                    if time.time()-start_wait_device_flag>self.delay_check:
                        print('设备没处于配网状态，结束运行')
                        print(self.device_flag)
                        self.all_and=True
                        return
                self.device_flag=False
            for aa in range(100):
                print(('------开始第'+str(aa+1)+'轮-----'))
                self.all_run_threah()
                if self.all_and:
                    break

    def all_run_threah(self):
        print(str(inspect.stack()[0][3]).center(80, '='))
        run_list=[self.add_threah]
        T_nums=[]
        for yeshen_th_one in run_list:
            t = threading.Thread(target=yeshen_th_one)
            T_nums.append(t)
        for t_num in range(len(T_nums)):
            T_nums[t_num].start()
        for t_num in range(len(T_nums)):
            T_nums[t_num].join()

    def add_threah(self):
        print(str(inspect.stack()[0][3]).center(80, '='))
        for run_one in self.lists_run:
            wait_time = random.randint(1, 300)
            print(f'==={run_one}===此时配网设备mac：{self.name_mace}')
            add_falg=self.add_flag_target(wait_time,run_one)
            if '异常' in add_falg:
                self.all_and = True
                return
            if '断电' in self.lists_run:
                if '成功' not in add_falg and '正常' in run_one:
                    while True:
                        last_falg=self.add_flag_target(wait_time,run_one)
                        if '成功' in last_falg:
                            break
        # self.all_and = True


    def add_flag_target(self,wait_time,run_one):
        print(str(inspect.stack()[0][3]).center(80, '='))
        add_falg = self.add_ble_devices(time.time(), str(wait_time), self.name_mace, run_one)
        try:
            print('add_ble_devices结果：' + add_falg)
            if '异常' in add_falg:
                print('添加设备异常--结束'.center(80, '='))
                # self.all_and = True
                return '异常'
            elif '失败' in add_falg or '超时' in add_falg:
                for nn in range(2):
                    self.driver0.press('back')
                    time.sleep(2)
                    add_out_yes_xpath='//*[@resource-id="'+self.run_appPackage+':id/yes"]'#退出配网时，温馨提示的弹窗
                    add_out_yes_num=len(self.driver0.xpath(add_out_yes_xpath).all())
                    if add_out_yes_num !=0:
                        self.driver0.xpath(add_out_yes_xpath).click()
                for c_one in range(self.EV_nums):
                    self.control_nums()
                if self.check_add_sta:
                    time.sleep(5)
                    self.check_order = True
                    self.app_del_device_falg = True
                    self.do_check_time = time.time()
                    start_wait_device_flag = time.time()
                    while True:
                        if self.device_flag:
                            break
                        if time.time() - start_wait_device_flag > self.delay_check:
                            print('设备没处于配网状态，结束运行')
                            print(self.device_flag)
                            return '异常'
                    self.device_flag = False
            else:
                print('不需要操作')
            if not self.delete_devices_outside(time.time()):
                print('删除设备失败，结束运行')
                self.all_and = True
                return '异常'

        except:
            return '异常'
        return add_falg

    def first_one(self,first_list):
        print(str(inspect.stack()[0][3]).center(80,'='))
        flag = False
        if self.yeshen_th(first_list[0]):
            if self.yeshen_two(first_list[1]):
                flag = True
        return flag

    def yeshen_th(self,yeshen_th_list):
        # 控制线程
        print(str(inspect.stack()[0][3]).center(80,'='))
        self.check_flag = []
        T_nums = []
        flag = False
        for yeshen_th_one in yeshen_th_list:
            t = threading.Thread(target=yeshen_th_one[0], args=yeshen_th_one[1])#首页
            T_nums.append(t)
        for t_num in range(len(T_nums)):
            T_nums[t_num].start()
        for t_num in range(len(T_nums)):
            T_nums[t_num].join()
        if len(self.check_flag) == len(yeshen_th_list):
            flag = True
        return flag

    def check_things_app(self,app_driver,uuid,appPackage):
        #清理手机后台应用，指定APP运行是否正常
        print(str(inspect.stack()[0][3]).center(80,'='))
        check_flag = '成功'
        while True:
            try:
                app_driver.press('home')
                time.sleep(2)
                app_driver.press('recent')
                time.sleep(2)
                clear_xpath=self.add_app_start_list[uuid][0]#后台卡片定位
                clear_list=app_driver.xpath(clear_xpath).all()
                print(clear_list)
                clear_nums=len(clear_list)
                print(clear_nums)
                if clear_nums != 0:
                    if len(self.add_app_start_list[uuid][1]) > 0:
                        app_driver(resourceId=self.add_app_start_list[uuid][1]).click()
                        time.sleep(1)
                    else:
                        print('开始上滑')
                        app_driver.swipe(0.503 * self.width, 0.726 * self.height, 0.503 * self.width,0.009 * self.height)  # 上滑
                        time.sleep(1)
                else:
                    print(f"此时后台无运行应用-{uuid}")
                    app_driver.press('back')
                    break
            except:
                print(f"此时后台异常-{uuid}")
                app_start_first = time.time()
                while True:
                    try:
                        app_driver.press('back')
                        time.sleep(2)
                        app_driver(text='仅充电').click()
                        print('——————已点击-仅充电按钮————')
                    except:
                        if time.time() - app_start_first > 5:
                            print('——————不出现确定按钮————')
                            break
                return
        app_driver.app_start(appPackage)
        app_start = time.time()
        while True:
            try:
                add_out_yes_xpath = '//*[@resource-id="' + self.run_appPackage + ':id/yes"]'  # 退出配网时，温馨提示的弹窗
                add_out_yes_num = len(self.driver0.xpath(add_out_yes_xpath).all())
                if add_out_yes_num != 0:
                    self.driver0.xpath(add_out_yes_xpath).click()
                logined_nums,logining_nums=self.get_login_target(app_driver)
                if logined_nums == 1 or logining_nums == 1:
                    print(f"{uuid}-app正常启动，继续运行:")
                    break
                else:
                    if logined_nums == 0 and logining_nums == 0:
                        app_driver.press('back')
                        time.sleep(2)
                    if time.time() - app_start > 60:
                        print(f"{uuid}-app启动超过10s，结束运行")
                        check_flag = '失败'
                        break
            except:
                self.click_fisrt_me(app_driver)
                if time.time() - app_start > 60:
                    print(f"{uuid}-app启动超过10s，结束运行")
                    check_flag = '失败'
                    app_start_first = time.time()
                    while True:
                        try:
                            app_driver.press('back')
                            time.sleep(2)
                            app_driver(text='仅充电').click()
                            print(f'——{uuid}————已点击-仅充电按钮————')
                        except:
                            if time.time() - app_start_first > 5:
                                print(f'———{uuid}———不出现确定按钮————')
                                break
                    break
        if check_flag != '失败':
            self.check_flag.append(check_flag)

    def get_login_target(self,app_driver):
        #获取APP是否正常打开
        print(str(inspect.stack()[0][3]).center(80, '='))
        logined_xpath = '//*[@resource-id="'+self.run_appPackage+':id/txt_device_list_name"]'
        logined_list = app_driver.xpath(logined_xpath).all()
        print(logined_list)
        logined_nums = len(logined_list)
        print(logined_nums)
        logining_xpath = '//*[@resource-id="'+self.run_appPackage+':id/tvWel"]'
        logining_list = app_driver.xpath(logining_xpath).all()
        print(logining_list)
        logining_nums = len(logining_list)
        print(logining_nums)
        return logined_nums,logining_nums

    def yeshen_two(self,yeshen_two_list):
        #控制线程
        print(str(inspect.stack()[0][3]).center(80,'='))
        self.check_two = []
        T_nums = []
        flag = False
        for yeshen_two_list_one in yeshen_two_list:
            if len(yeshen_two_list_one) >1:
                t2 = threading.Thread(target=yeshen_two_list_one[0],args=yeshen_two_list_one[1])
            else:
                t2 = threading.Thread(target=yeshen_two_list_one[0])
            T_nums.append(t2)
        for t_num in range(len(T_nums)):
            T_nums[t_num].start()
        for t_num in range(len(T_nums)):
            T_nums[t_num].join()
        if len(self.check_two) == len(yeshen_two_list):
            flag = True
        return flag

    def login_more(self):
        #登录APP
        print(str(inspect.stack()[0][3]).center(80,'='))
        user_name = self.user_name
        t_name='设备列表'
        flag = True
        time.sleep(1)
        start_login_time=time.time()
        try:
            logined_nums, logining_nums = self.get_login_target(self.driver0)
            if logined_nums == 0 and logining_nums == 1:
                now_name=self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/btLogin"]').get_text()
                print(now_name)
                if now_name in "登 录":
                    self.driver0(text='密码').clear_text()
                    time.sleep(2)
                    self.driver0(text='密码').send_keys(self.word_pass)
                    print('已输入密码')
                    time.sleep(2)
                    self.driver0(text='请输入账号').clear_text()
                    time.sleep(2)
                    self.driver0(text='请输入账号').send_keys(user_name)
                    print(user_name)
                    self.driver0(text="密码登录").click()
                    time.sleep(2)
                    self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/ivArgee"]').click()#勾选协议
                    time.sleep(2)
                    self.driver0(text="登 录").click()
                start_time = time.time()
                print('已点击登录')
                while True:
                    try:
                        self.driver0(text=t_name).click()#首页
                        print('登录成功1')
                        break
                    except:
                        if time.time() - start_time > 20:
                            print('登录失败')
                            break
            else:
                if time.time()-start_login_time >120:
                    return
        except:
            pass
        start_time = time.time()
        while True:
            try:
                self.driver0(text=t_name).click()
                print('登录成功2')
                break
            except:
                if time.time() - start_time > 20:
                    print('登录失败')
                    flag = False
                    break
        if flag:
            if self.delete_devices_outside(time.time(),True):
                self.check_two.append('成功')

    def add_ble_devices(self,one_time,add_wait_time,add_mac,run_one):
        print(str(inspect.stack()[0][3]).center(80,'='))
        # APP蓝牙配网
        self.AddContinuousFailFlag = True  # 连续配网失败的标志
        wifi_word=self.wifiword#需连接的WiFi密码
        add_time=-1
        add_falg_one = '异常'
        remark =''
        ble_open_flag = ''
        do_name='APP蓝牙配网设备'
        add_falg_name = 'fail'
        start_time_s=one_time
        APP_time = '-1'
        num_i=0
        self.AppAddTimeOutClick(self.driver0)
        if time.time()-one_time > 250:
            print('提前判断add_ble_devices超时250秒，结束循环'.center(70,'+'))
            return add_falg_one
        while True:
            try:
                self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/img_more"]').click()  # 点击右上角添加按钮
                self.driver0(text=self.APP_add_way).click()
                if '扫码' in self.APP_add_way:
                    self.driver0(resourceId=''+self.run_appPackage+':id/img_album').click()#相册
                    self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/recycler"]/android.widget.RelativeLayout[2]/android.widget.TextView[1]').click()#勾选照片
                    time.sleep(2)
                    self.driver0(text='已完成').click()
                time.sleep(2)
                break
            except:
                if time.time()- start_time_s>60:
                    return False
        start_time=start_time_s
        while True:
            try:
                self.driver0(text=add_mac).click()
                time.sleep(1)
                num_text=self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/tv_search_tip"]').get_text()
                num=int(num_text[4:5])#已扫描到2个设备
                for num_i in range(num):
                    d_name = self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/rv_devices"]/android.view.ViewGroup['+ str(num_i+1)+']/android.widget.TextView[1]').get_text()
                    print(d_name)
                    if add_mac in d_name:
                        self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/rv_devices"]/android.view.ViewGroup[' + str(num_i + 1) + ']/android.widget.ImageView[2]').click()
                        break
                self.driver0(resourceId=''+self.run_appPackage+':id/et_wifi_pwd').clear_text()
                time.sleep(2)
                self.driver0(resourceId=''+self.run_appPackage+':id/et_wifi_pwd').click()
                time.sleep(2)
                self.driver0(resourceId=''+self.run_appPackage+':id/et_wifi_pwd').send_keys(wifi_word)
                wifi_name=self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/et_wifi_name"]').get_text()
                time.sleep(1)
                print('wifi名称：'+wifi_name+',wifi密码：'+wifi_word)
                self.driver0(text='下一步').click()
                print('开始绑定设备'.center(60,'='))
                if '断电' in run_one:
                    print('开始断电计时开始')
                    self.sleep_num = random.randint(self.EV_wait_time_list[0], self.EV_wait_time_list[1])
                    print(f'配网过程中等待-{self.sleep_num}秒后断电再通电')
                    time.sleep(self.sleep_num)
                    self.control_nums()
                start_time_add=time.time()
                while True:
                    try:
                        self.AppAddTimeOutClick(self.driver0)
                        TextView_xpath='//*[@resource-id="'+self.run_appPackage+':id/rv_devices"]/android.view.ViewGroup[' + str(num_i + 1) + ']/android.widget.TextView'
                        TextView_nums=len(self.driver0.xpath(TextView_xpath).all())
                        logined_xpath = '//*[@resource-id="'+self.run_appPackage+':id/txt_device_list_name"]'
                        logined_list = self.driver0.xpath(logined_xpath).all()
                        logined_nums = len(logined_list)
                        if TextView_nums == 2 or TextView_nums == 3:
                            add_now_flag=self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/rv_devices"]/android.view.ViewGroup[' + str(num_i + 1) + ']/android.widget.TextView['+str(TextView_nums)+']').get_text()
                            target_app_time = time.time()
                            APP_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(target_app_time))
                            print(add_now_flag)
                            if '添加成功' in add_now_flag:
                                add_time=round(time.time()-start_time_add,3)
                                print(add_time)
                                self.AddContinuousFailFlag = False
                                self.AddContinuousFailNums = 0
                                self.driver0(text='完成').click()
                                # time.sleep(2)
                                # self.driver0(text='保存').click()
                                start_time_add_name=time.time()
                                while True:
                                    try:#获取设备名称
                                        save_xpath='//*[@resource-id="com.quectel.ioe:id/rightText"]'
                                        save_xpath_nums=len(self.driver0.xpath(save_xpath).all())
                                        if save_xpath_nums != 0:
                                            self.driver0.xpath(save_xpath).click()#点击保存按钮
                                        error_icon_xpath = '//*[@resource-id="' + self.run_appPackage + ':id/iv_error_icon"]'  # 页面提示网络不小心迷失啦
                                        error_icon_nums = len(self.driver0.xpath(error_icon_xpath).all())
                                        if error_icon_nums != 0:
                                            self.driver0.xpath(error_icon_xpath).click()
                                        new_DName=self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/tv_device_name"]').get_text()
                                        # if devices_name in new_DName:
                                        if add_mac in new_DName:
                                            print('----已找到new——devices----')
                                            online_name=self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/tv_device_status"]').get_text()
                                            print(online_name)
                                            if '上线' in online_name:
                                                print('设备已绑定成功')
                                                add_falg_one ='成功'
                                                break
                                            elif time.time() - start_time_add_name > 15:
                                                if '离线' in online_name:
                                                    print('设备离线状态')
                                                    add_falg_one = '失败（离线）'
                                                    break
                                            else:
                                                if time.time()-start_time_add_name>100:
                                                    print('设备在线状态异常')
                                                    break
                                        else:
                                            if time.time() - start_time_add_name > 100:
                                                print('设备名称没找到')
                                                break
                                    except:
                                        if time.time()-start_time_add_name>100:
                                            print('设备绑定失败')
                                            break
                            elif '绑定超时' in add_now_flag:
                                add_falg_one = '失败'
                                print('设备配网失败')
                                add_falg_name = '绑定超时'
                                break
                            elif '蓝牙连接失败' in add_now_flag:
                                add_falg_one = '蓝牙连接失败'
                                print('蓝牙连接失败')
                                add_falg_name = '蓝牙连接失败'
                                break
                            elif '重试' in add_now_flag:
                                add_falg_one = '重试'
                                print('重试')
                                add_falg_name = '重试'
                                time.sleep(3)
                                add_now_flag = self.driver0.xpath(
                                    '//*[@resource-id="'+self.run_appPackage+':id/rv_devices"]/android.view.ViewGroup[' + str(
                                        num_i + 1) + ']/android.widget.TextView[2]').get_text()
                                add_falg_one = add_now_flag
                                print(add_now_flag)
                                add_falg_name = add_now_flag
                                break
                            elif '配网失败' in add_now_flag:
                                add_falg_one = '配网失败'
                                print('配网失败')
                                add_falg_name = '配网失败'
                                break
                            else:
                                add_falg_one = add_now_flag
                                print(add_now_flag)
                                add_falg_name = add_now_flag
                            break
                        else:
                            if logined_nums == 1:
                                target_app_time = time.time()
                                APP_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(target_app_time))
                                print('app已处于首页界面')
                                add_falg_one = '配网失败(app已处于首页)'
                                print('配网失败(app已处于首页)')
                                add_falg_name = '配网失败(app已处于首页)'
                                break
                            if time.time() - start_time_add > 160:
                                print('没找到app页面配网相关文字')
                                self.all_and = True
                                break
                    except:
                        if time.time()-start_time_add >70:
                            print('----配网流程操作超时200秒---结束----')
                            self.all_and = True
                            break
                do_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(start_time_add))
            except:
                self.driver0.press('back')
                if time.time() -start_time > 250:
                    print('没找到配网设备---250秒--')
                    self.all_and = True
                    break
                time.sleep(2)
                print('再次进入add_ble_devices'.center(100,'='))
                for c_one in range(self.EV_nums):
                    self.control_nums()
                add_in_page_xpath = '//*[@resource-id="' + self.run_appPackage + ':id/centerText"]'
                start_in_time = time.time()
                while True:
                    add_in_page_nums = len(self.driver0.xpath(add_in_page_xpath).all())
                    if add_in_page_nums == 0:
                        break
                    else:
                        self.driver0.press('back')
                        time.sleep(2)
                        if time.time() - start_in_time > 15:
                            break
                return self.add_ble_devices(one_time,add_wait_time,add_mac,run_one)
            if '成功' in add_falg_one:
                add_falg_name='pass'
            else:
                remark=self.get_scrreen(self.driver0,f"./测试设备截图/{self.driver_uuid}","设备配网fail")
                self.driver0.press('back')
                if '离线' in add_falg_one:
                    add_falg_name = 'fail(离线)'
            if '异常' in add_falg_one:
                return add_falg_one
            if '断电' in run_one:
                add_wait_time=self.sleep_num
            else:
                add_wait_time =0
            if self.AddContinuousFailFlag:
                self.AddContinuousFailNums+=1
                if self.AddContinuousFailNums > self.AddConFailNumsMax:
                    if not self.close_open_ble_iphone(self.driver0,self.driver_uuid):
                        self.all_and=True
                    else:
                        ble_open_flag='是'
            datas = [do_name, do_time,add_wait_time ,APP_time,add_time, f'{add_falg_name}（{run_one}）',remark,ble_open_flag]
            writeXlsx(datas, 'APP蓝牙配网设备' , self.file_name,self.dk)
            if '离线' in add_falg_one:
                time.sleep(20)
            return add_falg_one

    def AppAddTimeOutClick(self,app_driver):
        #点击添加设备搜索超时弹窗
        print(str(inspect.stack()[0][3]).center(80, '='))
        TimeOut_APP_xpath = '//*[@resource-id="'+self.run_appPackage+':id/yes"] '  # 搜索超时，未发现设备-APP页面判断
        TimeOut_APP_list = app_driver.xpath(TimeOut_APP_xpath).all()
        TimeOut_APP_nums = len(TimeOut_APP_list)
        if TimeOut_APP_nums == 1:
            app_driver.xpath(TimeOut_APP_xpath).click()

    def delete_devices_outside(self,one_time,flag=False):
        #在app首页删除设备
        print(str(inspect.stack()[0][3]).center(80,'='))
        start_one_time=one_time
        while True:
            try:
                error_icon_xpath='//*[@resource-id="'+self.run_appPackage+':id/iv_error_icon"]'#页面提示网络不小心迷失啦
                error_icon_nums=len(self.driver0.xpath(error_icon_xpath).all())
                if error_icon_nums !=0:
                    self.driver0.xpath(error_icon_xpath).click()
                self.driver0(text='设备列表').click()
                del_xpath_thing='//*[@resource-id="'+self.run_appPackage+':id/swipe_recycler_view"]/android.view.ViewGroup'
                del_TextView_list=self.driver0.xpath(del_xpath_thing).all()
                del_TextView_nums=len(del_TextView_list)
                print(del_TextView_list)
                print(del_TextView_nums)
                del_xpath_Nothing = '//*[@resource-id="'+self.run_appPackage+':id/device_list_empty"]'
                del_Nothing_list = self.driver0.xpath(del_xpath_Nothing).all()
                del_Nothing_nums = len(del_Nothing_list)
                print(del_Nothing_list)
                print(del_Nothing_nums)
                if del_TextView_nums == 0 and del_Nothing_nums == 1:
                    try:
                        self.driver0(text='添加设备').click()
                        print('设备删除成功')
                        self.driver0(resourceId=''+self.run_appPackage+':id/iv_quit').click()
                        if self.check_add_sta:
                            self.reset_wifi_flag = True
                            self.check_order = True
                            self.app_del_device_falg = True
                            self.do_check_time = time.time()
                            start_wait_device_flag = time.time()
                            while True:
                                if self.device_flag:
                                    break
                                if time.time() - start_wait_device_flag > self.delay_check:
                                    for c_one in range(self.EV_nums):
                                        self.control_nums()
                                    time.sleep(5)
                                    self.check_order = True
                                    self.app_del_device_falg = True
                                    self.do_check_time = time.time()
                                    start_wait_device_flag = time.time()
                                    while True:
                                        if self.device_flag:
                                            self.device_flag = False
                                            return True
                                        if time.time() - start_wait_device_flag > self.delay_check:
                                            break
                                    print('设备没处于配网状态，结束运行')
                                    print(self.device_flag)
                                    return False
                        if self.check_add_sta:
                            if not flag:
                                self.device_flag = False
                        return True
                    except:
                        if time.time() - start_one_time > 150:
                            print('设备删除失败')
                            self.all_and = True
                            return False
                else:
                    self.driver0(text='设备列表').click()
                    if not self.click_fisrt_me(self.driver0):
                        return False
                    time.sleep(2)
                    self.driver0.xpath('//*[@resource-id="'+self.run_appPackage+':id/tv_device_name"]').long_click()
                    print('---长按设备卡片----')
                    time.sleep(2)
                    self.driver0.swipe(0.831*self.width, 0.916*self.height, 0.831*self.width, 0.916*self.height)#点击删除
                    self.driver0(text='确定').click()
                    time.sleep(3)
                    self.driver0(text='设备列表').click()
                    self.driver0.swipe(0.531 * self.width, 0.216 * self.height, 0.531 * self.width,
                                       0.816 * self.height)  # 下拉刷新
                    if not self.click_fisrt_me(self.driver0):
                        return False
            except:
                self.click_fisrt_me(self.driver0)
                if time.time() - start_one_time > 150:
                    return False

    def click_fisrt_me(self,app_driver):
        #坐标点击首页、我的
        print(str(inspect.stack()[0][3]).center(80, '='))
        app_driver(text='我的').click() # 点击我的
        time.sleep(1)
        app_driver(text='首页').click()  # 点击首页
        time.sleep(1)
        start_wait_time = time.time()
        while True:
            first_page_xpath = '//*[@resource-id="'+self.run_appPackage+':id/txt_device_list_name"]'
            first_page_num = len(app_driver.xpath(first_page_xpath).all())
            me_page_xpath = '//*[@resource-id="'+self.run_appPackage+':id/iv_system_set"]'
            me_page_num = len(app_driver.xpath(me_page_xpath).all())
            if first_page_num == 0 and me_page_num == 1:
                app_driver(text='首页').click()  # 点击首页
                time.sleep(1)
            elif first_page_num == 1 and me_page_num == 0:
                return True
            elif time.time() - start_wait_time > 60:
                return False

    def close_open_ble_iphone(self,app_driver,uuid):
        #手机下拉-长按蓝牙图标进入手机蓝牙设置界面-关闭后开启手机蓝牙
        print(str(inspect.stack()[0][3]).center(80, '='))
        ble_do_flag=False
        start_time = time.time()
        while True:
            try:
                app_driver.press('back')
                fisrt_page_xpath='//*[@resource-id="'+self.run_appPackage+':id/txt_device_list_name"]'
                fisrt_page_num=len(app_driver.xpath(fisrt_page_xpath).all())
                if fisrt_page_num != 0:
                    break
                if time.time() -start_time >10:
                    return ble_do_flag
            except:
                if time.time() -start_time >10:
                    return ble_do_flag
        ble_button_xpath_outside = self.add_app_start_list[uuid][2]# 手机下拉-蓝牙图标按钮
        ble_button_xpath_inside = self.add_app_start_list[uuid][4]  # 手机蓝牙设置界面-蓝牙开关按钮
        if isinstance(self.add_app_start_list[uuid][4],list):
            ble_button_xpath_inside=self.add_app_start_list[uuid][4][0]
        while True:
            try:
                print('----开始下拉--')
                # app_driver.swipe(0.493*self.width, 0.005*self.height, 0.493*self.width, 0.696*self.height) #手机下拉-手机设置
                app_driver.swipe(0.793 * self.width, 0.005 * self.height, 0.793 * self.width,
                                 0.696 * self.height)  # 手机下拉-手机设置
                app_driver.xpath(ble_button_xpath_outside).long_click()
                if len(self.add_app_start_list[uuid][3]) !=0:
                    time.sleep(2)
                    app_driver.xpath(self.add_app_start_list[uuid][3]).click()#更多蓝牙设置
                    print('已点击更多蓝牙设置')
                    time.sleep(3)
                ble_in_num=len(app_driver.xpath(ble_button_xpath_inside).all())
                if ble_in_num != 0:
                    print(f'---手机已处于蓝牙设置界面----')
                    break
            except:
                if time.time() - start_time >60:
                    print(f'---手机下拉操作蓝牙出现异常----')
                    app_driver.press('back')
                    return ble_do_flag
        do_list=['关闭','开启']
        for do_one in do_list:
            while True:
                try:
                    app_driver.xpath(ble_button_xpath_inside).click()
                    time.sleep(3)
                    if isinstance(self.add_app_start_list[uuid][4], list):
                        do_dit={'关闭':0,'开启':1}
                        now_ble_nums=len(app_driver.xpath(self.add_app_start_list[uuid][4][1]).all())
                        if now_ble_nums == do_dit.get(do_one):
                            print(f'----手机已{do_one}蓝牙---')
                            ble_do_flag = True
                            break
                    else:
                        now_ble_name=app_driver.xpath(ble_button_xpath_inside).get_text()
                        if do_one in now_ble_name:
                            print(f'----手机已{do_one}蓝牙---')
                            ble_do_flag = True
                            break
                except:
                    print(f'---手机{do_one}蓝牙出现异常----')
                    ble_do_flag = False
                    break
        app_driver.press('back')
        return ble_do_flag