import tkinter as tk
from tkinter import ttk
import pygame
from tkinter.filedialog import askopenfilenames
from service import MusicService

class PlayerWindow:
    def __init__(self):
        # 创建窗口
        top = tk.Tk()
        top.title('简易音乐播放器')
        top.geometry('600x500')
        top.resizable(False,False)

        # 状态变量
        self.is_playing = False
        self.volume = 0.7  # 默认音量70%

        # 创建列表
        playlist_frame = ttk.Labelframe(top, text="播放列表")
        playlist_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        # 创建滚动条
        scrollbar = ttk.Scrollbar(playlist_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        # 列表框
        self.playlist_box = tk.Listbox(playlist_frame,yscrollcommand=scrollbar.set,selectmode=tk.SINGLE,font=("Arial", 10))
        self.playlist_box.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.playlist_box.yview)

        # 获取播放列表
        self.load_music()

        # 控制按钮区域
        control_frame = ttk.Frame(top)
        control_frame.pack(padx=10, pady=5, fill=tk.X)
        # 相关操作按钮
        self.btn1 = ttk.Button(control_frame,text='导入音乐',command=self.import_music)
        self.btn1.pack(side=tk.LEFT, padx=5)
        self.btn2 = ttk.Button(control_frame,text="播放",command=self.play_music)
        self.btn2.pack(side=tk.LEFT, padx=5)
        self.btn3 = ttk.Button(control_frame,text="暂停",command=self.pause_music,state=tk.DISABLED)
        self.btn3.pack(side=tk.LEFT, padx=5)
        self.btn4 = ttk.Button(control_frame,text="停止",command=self.stop_music,state=tk.DISABLED)
        self.btn4.pack(side=tk.LEFT, padx=5)
        self.btn5 = ttk.Button(control_frame,text='删除',command=self.delete_music)
        self.btn5.pack(side=tk.LEFT,padx=5)

        # 设置按钮的事件处理
        self.btn1.bind('<ButtonRelease-1>', self.import_music)
        self.btn2.bind('<ButtonRelease-1>', self.play_music)
        self.btn3.bind('<ButtonRelease-1>', self.pause_music)
        self.btn4.bind('<ButtonRelease-1>', self.stop_music)
        self.btn5.bind('<ButtonRelease-1>', self.delete_music)

        # 音量调节
        volume_frame = ttk.LabelFrame(top, text="音量")
        volume_frame.pack(padx=10, pady=5,fill=tk.X)
        btn5 = ttk.Scale(volume_frame,from_=0,to=1,value=self.volume,orient=tk.HORIZONTAL,command=self.adjust_volume)
        btn5.pack(side=tk.LEFT, padx=5)
        # 音量百分比显示
        self.volume_label = ttk.Label(volume_frame,text=f"{int(self.volume*100)}%")
        self.volume_label.pack(side=tk.LEFT,padx=5,fill=tk.X)

        # # 4. 进度条区域
        # progress_frame = ttk.LabelFrame(top, text="播放进度")
        # progress_frame.pack(padx=10, pady=5, fill=tk.X)
        #
        # self.progress_slider = ttk.Scale(
        #     progress_frame,
        #     from_=0,
        #     to=100,
        #     value=0,
        #     orient=tk.HORIZONTAL,
        #     command=self.seek_progress
        # )
        # self.progress_slider.pack(padx=20, pady=5, fill=tk.X)
        #
        # # 时间显示
        # time_frame = ttk.Frame(progress_frame)
        # time_frame.pack(side=tk.BOTTOM, pady=2)
        #
        # self.current_time_label = ttk.Label(time_frame, text="00:00")
        # self.current_time_label.pack(side=tk.LEFT, padx=20)
        #
        # self.total_time_label = ttk.Label(time_frame, text="00:00")
        # self.total_time_label.pack(side=tk.RIGHT, padx=20)

        top.mainloop()

    def import_music(self):
        # 弹出文件选择框
        filenames = askopenfilenames(filetype=[('mp3', '.mp3'), ('flac', '.flac')])
        # 调用增加音乐功能
        ms.add_music(filenames)
        # 获取播放列表
        self.load_music()

    def load_music(self):
        # 调用获取播放列表功能
        m_list = ms.find_user_music()
        # 清空列表
        self.playlist_box.delete(0, tk.END)
        # 重新加载
        for m in m_list:
            self.playlist_box.insert(0, m[0])

    def play_music(self):
        # 获取当前列表中选中的音乐
        index = self.playlist_box.curselection()
        # 根据索引获取音乐的名称
        music_name = self.playlist_box.get(index)
        print(music_name)
        ms.play_music(music_name)
        self.is_playing = True
        # 更新按钮状态
        self.btn2.config(state=tk.DISABLED)
        self.btn3.config(state=tk.NORMAL)
        self.btn4.config(state=tk.NORMAL)

    def pause_music(self):
        """暂停音乐"""
        # 获取当前列表中选中的音乐
        index = self.playlist_box.curselection()
        # 根据索引获取音乐的名称
        music_name = self.playlist_box.get(index)
        print(music_name)
        if self.is_playing:
            # 将音乐名称传递给服务对象
            ms.pause_music(music_name)
            self.is_playing = False
            self.btn3.config(text="继续")
        else:
            ms.unpause_music(music_name)
            self.is_playing = True
            self.btn3.config(text='暂停')

    def stop_music(self):
        """停止音乐"""
        # 获取当前列表中选中的音乐
        index = self.playlist_box.curselection()
        # 根据索引获取音乐的名称
        music_name = self.playlist_box.get(index)
        print(music_name)
        # 将音乐名称传递给服务对象
        ms.stop_music(music_name)
        self.is_playing = False
        # 更新按钮状态
        self.btn2.config(state=tk.NORMAL)
        self.btn3.config(state=tk.DISABLED)
        self.btn4.config(state=tk.DISABLED)

    def delete_music(self,event):
        # 删除用户指定的音乐
        index = self.playlist_box.curselection()
        # 根据索引获取音乐的名称
        music_name = self.playlist_box.get(index)
        # 调用删除音乐功能
        ms.delete_music(music_name)
        # 重新加载播放列表
        self.load_music()


    def adjust_volume(self, value):
        """调节音量"""
        self.volume = float(value)
        pygame.mixer.music.set_volume(self.volume)
        self.volume_label.config(text=f"{int(self.volume * 100)}%")

    def __del__(self):
        """退出时清理资源"""
        pygame.mixer.quit()

if __name__ == '__main__':
    uname = input('请输入用户名：')
    passwd = input('请输入密码：')
    # 创建服务对象
    ms = MusicService()
    # 调用登录功能，判断是否登录成功
    if ms.login(uname, passwd):
        print('登录成功,欢迎使用')
        pw = PlayerWindow()
    else:
        print('登录失败')