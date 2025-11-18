import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pygame
import os
from threading import Thread
import time

class MusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("简易音乐播放器")
        self.root.geometry("600x500")  # 增加窗口高度，确保时间显示可见
        self.root.resizable(True, True)  # 允许调整窗口大小

        # 初始化pygame混音器
        pygame.mixer.init()

        # 状态变量
        self.is_playing = False
        self.current_song = None
        self.playlist = []
        self.volume = 0.7  # 默认音量70%
        self.pause_pos = 0  # 暂停时的位置（秒）
        self.is_dragging = False  # 是否正在拖动进度条
        self.total_duration = 0  # 当前歌曲总时长（秒），缓存避免重复加载
        self.sound_object = None  # Sound对象，用于跳转播放
        self.sound_channel = None  # Sound播放通道
        self.seek_offset = 0  # 跳转偏移量（秒），用于计算实际播放位置
        self.seek_start_time = None  # 跳转开始的时间戳

        # 设置默认音量
        pygame.mixer.music.set_volume(self.volume)

        # 创建UI组件
        self.create_widgets()

        # 启动进度条更新线程
        self.progress_thread = Thread(target=self.update_progress, daemon=True)
        self.progress_thread.start()
        
        # 默认加载music目录下的MP3文件
        self.load_music_directory()

    def create_widgets(self):
        # 1. 播放列表区域
        playlist_frame = ttk.LabelFrame(self.root, text="播放列表")
        playlist_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # 滚动条
        scrollbar = ttk.Scrollbar(playlist_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 列表框
        self.playlist_box = tk.Listbox(
            playlist_frame,
            yscrollcommand=scrollbar.set,
            selectmode=tk.SINGLE,
            font=("Arial", 10)
        )
        self.playlist_box.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.playlist_box.yview)

        # 2. 控制按钮区域
        control_frame = ttk.Frame(self.root)
        control_frame.pack(padx=10, pady=5, fill=tk.X)

        # 导入按钮
        self.import_btn = ttk.Button(
            control_frame,
            text="导入音乐",
            command=self.import_music
        )
        self.import_btn.pack(side=tk.LEFT, padx=5)

        # 播放按钮
        self.play_btn = ttk.Button(
            control_frame,
            text="播放",
            command=self.play_music
        )
        self.play_btn.pack(side=tk.LEFT, padx=5)

        # 暂停按钮
        self.pause_btn = ttk.Button(
            control_frame,
            text="暂停",
            command=self.pause_music,
            state=tk.DISABLED
        )
        self.pause_btn.pack(side=tk.LEFT, padx=5)

        # 停止按钮
        self.stop_btn = ttk.Button(
            control_frame,
            text="停止",
            command=self.stop_music,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        # 3. 音量调节区域
        volume_frame = ttk.LabelFrame(self.root, text="音量")
        volume_frame.pack(padx=10, pady=5, fill=tk.X)

        self.volume_slider = ttk.Scale(
            volume_frame,
            from_=0,
            to=1,
            value=self.volume,
            orient=tk.HORIZONTAL,
            command=self.adjust_volume
        )
        self.volume_slider.pack(padx=20, pady=5, fill=tk.X)

        # 音量百分比显示
        self.volume_label = ttk.Label(volume_frame, text=f"{int(self.volume*100)}%")
        self.volume_label.pack(side=tk.RIGHT, padx=10)

        # 4. 进度条区域
        progress_frame = ttk.LabelFrame(self.root, text="播放进度")
        progress_frame.pack(padx=10, pady=5, fill=tk.X)

        self.progress_slider = ttk.Scale(
            progress_frame,
            from_=0,
            to=100,
            value=0,
            orient=tk.HORIZONTAL
        )
        self.progress_slider.pack(padx=20, pady=10, fill=tk.X)

        # 时间显示 - 放在进度条下方，使用ttk组件保持样式一致
        time_frame = ttk.Frame(progress_frame)
        time_frame.pack(pady=5, fill=tk.X, padx=20)
        
        # 当前播放时间（左侧）
        self.current_time_label = ttk.Label(
            time_frame, 
            text="00:00"
        )
        self.current_time_label.pack(side=tk.LEFT, padx=5)
        
        # 添加分隔符
        separator_label = ttk.Label(
            time_frame, 
            text=" / "
        )
        separator_label.pack(side=tk.LEFT, padx=2)

        # 总时长（在分隔符后面）
        self.total_time_label = ttk.Label(
            time_frame, 
            text="00:00"
        )
        self.total_time_label.pack(side=tk.LEFT, padx=5)

        # 绑定进度条鼠标事件
        self.progress_slider.bind("<ButtonPress-1>", self.on_slider_press)
        self.progress_slider.bind("<ButtonRelease-1>", self.on_slider_release)
        self.progress_slider.bind("<B1-Motion>", self.on_slider_drag)

    def on_slider_press(self, event):
        """进度条按下事件，暂停进度更新"""
        self.is_dragging = True

    def on_slider_drag(self, event):
        """拖动进度条时实时更新显示"""
        if self.current_song:
            try:
                current_value = self.progress_slider.get()
                # 使用缓存的总时长，避免重复加载文件
                if self.total_duration <= 0:
                    self.total_duration = pygame.mixer.Sound(self.current_song).get_length()
                
                # 计算目标位置（秒）
                target_seconds = (float(current_value) / 100) * self.total_duration
                
                # 更新显示（不触发播放跳转）
                current_minutes = int(target_seconds) // 60
                current_seconds = int(target_seconds) % 60
                self.current_time_label.config(text=f"{current_minutes:02d}:{current_seconds:02d}")
            except:
                pass

    def on_slider_release(self, event):
        """进度条释放事件，恢复进度更新"""
        # 获取当前滑块位置并应用
        current_value = self.progress_slider.get()
        self.seek_progress(current_value)
        # 延迟一点再恢复更新，确保seek_progress完成
        self.root.after(100, lambda: setattr(self, 'is_dragging', False))

    def load_music_directory(self):
        """默认加载music目录下的MP3文件"""
        music_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")
        if os.path.exists(music_dir):
            # 查找所有MP3文件（不区分大小写）
            mp3_files = []
            for filename in os.listdir(music_dir):
                if filename.lower().endswith('.mp3'):
                    filepath = os.path.join(music_dir, filename)
                    if filepath not in self.playlist:
                        self.playlist.append(filepath)
                        mp3_files.append(filename)
            
            # 按文件名排序
            mp3_files.sort()
            
            # 添加到播放列表
            for filename in mp3_files:
                self.playlist_box.insert(tk.END, filename)
            
            # 默认选择第一个
            if self.playlist_box.size() > 0:
                self.playlist_box.selection_set(0)
                self.playlist_box.see(0)

    def import_music(self):
        """导入音乐文件"""
        filepaths = filedialog.askopenfilenames(
            title="选择音乐文件",
            filetypes=[
                ("音频文件", "*.mp3 *.wav *.ogg *.flac"),
                ("所有文件", "*.*")
            ]
        )

        if filepaths:
            for filepath in filepaths:
                if filepath not in self.playlist:
                    self.playlist.append(filepath)
                    # 只显示文件名，不显示完整路径
                    filename = os.path.basename(filepath)
                    self.playlist_box.insert(tk.END, filename)

    def play_music(self):
        """播放音乐"""
        selected_index = self.playlist_box.curselection()
        if not selected_index:
            messagebox.showwarning("警告", "请先选择一首音乐！")
            return

        # 获取选中的歌曲
        song_index = selected_index[0]
        new_song = self.playlist[song_index]
        
        # 如果是新歌曲，重置暂停位置并加载
        if new_song != self.current_song:
            self.pause_pos = 0
            self.seek_offset = 0  # 重置跳转偏移量
            self.seek_start_time = None  # 重置跳转开始时间
            self.total_duration = 0  # 重置总时长缓存，让新歌曲重新加载
            self.current_song = new_song
            # 停止之前的Sound对象
            if self.sound_channel:
                try:
                    self.sound_channel.stop()
                except:
                    pass
            pygame.mixer.music.load(self.current_song)
            pygame.mixer.music.play()
        # 如果是同一首歌且之前暂停了，使用unpause继续播放
        elif not self.is_playing and self.pause_pos > 0:
            # 如果音乐已经加载，使用unpause
            pygame.mixer.music.unpause()
        else:
            # 加载并播放新歌曲
            self.seek_offset = 0  # 重置跳转偏移量
            self.seek_start_time = None  # 重置跳转开始时间
            # 停止之前的Sound对象
            if self.sound_channel:
                try:
                    self.sound_channel.stop()
                except:
                    pass
            pygame.mixer.music.load(self.current_song)
            pygame.mixer.music.play()

        self.is_playing = True
        # 更新按钮状态
        self.play_btn.config(state=tk.DISABLED)
        self.pause_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.NORMAL)

        # 更新总时长显示
        self.update_total_time()

    def pause_music(self):
        """暂停音乐"""
        if self.is_playing:
            pygame.mixer.music.pause()
            self.is_playing = False
            # 记录暂停位置（毫秒转秒）
            current_pos = pygame.mixer.music.get_pos()
            if current_pos >= 0:
                current_seconds = current_pos / 1000.0
                # 如果设置了跳转偏移量，需要加上偏移量来得到实际的文件位置
                if self.seek_offset > 0 and self.seek_start_time:
                    # 计算从跳转开始到现在的时间
                    elapsed_since_seek = time.time() - self.seek_start_time
                    # 如果get_pos()返回的值很小，使用时间差来计算
                    if current_seconds < 1.0:
                        self.pause_pos = self.seek_offset + elapsed_since_seek
                    else:
                        self.pause_pos = self.seek_offset + current_seconds
                else:
                    self.pause_pos = current_seconds
            self.play_btn.config(state=tk.NORMAL)
            self.pause_btn.config(state=tk.DISABLED)

    def stop_music(self):
        """停止音乐"""
        pygame.mixer.music.stop()
        pygame.mixer.stop()  # 停止所有音频通道
        if self.sound_channel:
            try:
                self.sound_channel.stop()
            except:
                pass
        self.is_playing = False
        self.pause_pos = 0
        self.seek_offset = 0  # 重置跳转偏移量
        self.seek_start_time = None  # 重置跳转开始时间
        self.total_duration = 0  # 重置总时长缓存
        self.progress_slider.set(0)
        self.current_time_label.config(text="00:00")
        # 更新按钮状态
        self.play_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.DISABLED)

    def adjust_volume(self, value):
        """调节音量"""
        self.volume = float(value)
        pygame.mixer.music.set_volume(self.volume)
        self.volume_label.config(text=f"{int(self.volume*100)}%")

    def update_total_time(self):
        """更新总时长显示"""
        if self.current_song:
            # 获取歌曲总时长（秒）
            try:
                # 缓存总时长，避免重复加载
                self.total_duration = pygame.mixer.Sound(self.current_song).get_length()
                total_minutes = int(self.total_duration) // 60
                total_seconds_remainder = int(self.total_duration) % 60
                self.total_time_label.config(text=f"{total_minutes:02d}:{total_seconds_remainder:02d}")
                # 更新窗口标题显示当前播放的歌曲
                song_name = os.path.basename(self.current_song)
                self.root.title(f"简易音乐播放器 - {song_name}")
            except Exception as e:
                print(f"获取总时长错误: {e}")
                self.total_time_label.config(text="--:--")
                self.total_duration = 0

    def update_progress(self):
        """实时更新进度条和当前播放时间"""
        while True:
            # 检查是否正在播放
            is_busy = False
            if self.sound_channel:
                is_busy = self.sound_channel.get_busy()
            elif pygame.mixer.music.get_busy():
                is_busy = True
            
            # 只有在播放且没有拖动进度条时才更新
            if self.is_playing and is_busy and not self.is_dragging:
                # 获取当前播放位置
                current_seconds_pos = 0
                
                # 使用mixer.music播放
                current_ms = pygame.mixer.music.get_pos()
                if current_ms == -1:  # 播放结束或出错
                    # 检查是否真的播放结束
                    if self.current_song and self.total_duration > 0:
                        if self.pause_pos >= self.total_duration - 1:  # 接近结束
                            self.stop_music()
                    continue
                
                # 获取当前播放位置（毫秒转秒）
                # 注意：get_pos()返回的是从播放开始的时间，不是从文件开始的时间
                current_seconds_pos = current_ms / 1000.0
                
                # 如果设置了跳转偏移量，说明是跳转后的播放
                # 需要加上偏移量来得到实际的文件位置
                if self.seek_offset > 0 and self.seek_start_time:
                    # 计算从跳转开始到现在的时间
                    elapsed_since_seek = time.time() - self.seek_start_time
                    # 如果get_pos()返回的值很小（说明刚跳转），使用时间差来计算
                    # 否则使用get_pos()加上偏移量
                    if current_seconds_pos < 1.0:  # 刚跳转，get_pos()可能不准确
                        current_seconds_pos = self.seek_offset + elapsed_since_seek
                    else:
                        # get_pos()已经准确了，直接加上偏移量
                        current_seconds_pos = self.seek_offset + current_seconds_pos
                    
                    # 如果超过总时长，重置偏移量
                    if current_seconds_pos >= self.total_duration:
                        current_seconds_pos = self.total_duration
                        self.seek_offset = 0
                        self.seek_start_time = None

                # 使用缓存的总时长，避免重复加载文件
                try:
                    if self.total_duration > 0:
                        # 确保位置不超过总时长
                        if current_seconds_pos > self.total_duration:
                            current_seconds_pos = self.total_duration
                        
                        # 正常更新进度条
                        progress_percent = (current_seconds_pos / self.total_duration) * 100
                        self.progress_slider.set(progress_percent)
                        # 更新pause_pos以同步
                        self.pause_pos = current_seconds_pos

                        # 更新当前时间显示
                        current_minutes = int(current_seconds_pos) // 60
                        current_seconds = int(current_seconds_pos) % 60
                        self.current_time_label.config(text=f"{current_minutes:02d}:{current_seconds:02d}")
                except Exception as e:
                    print(f"更新进度错误: {e}")
            # 暂停状态下也显示暂停位置的时间
            elif not self.is_playing and self.pause_pos > 0 and self.current_song and not self.is_dragging:
                try:
                    if self.total_duration > 0:
                        # 计算进度百分比
                        progress_percent = (self.pause_pos / self.total_duration) * 100
                        self.progress_slider.set(progress_percent)

                        # 更新当前时间显示为暂停位置
                        current_minutes = int(self.pause_pos) // 60
                        current_seconds = int(self.pause_pos) % 60
                        self.current_time_label.config(text=f"{current_minutes:02d}:{current_seconds:02d}")
                except:
                    pass

            time.sleep(0.2)  # 降低更新频率，减少CPU占用

    def seek_progress(self, value):
        """拖动进度条调节播放位置"""
        if self.current_song:
            try:
                # 使用缓存的总时长，避免重复加载文件
                if self.total_duration <= 0:
                    self.total_duration = pygame.mixer.Sound(self.current_song).get_length()
                
                # 计算目标位置（秒）
                # 拖动的位置百分比转换为秒
                target_seconds = (float(value) / 100) * self.total_duration
                self.pause_pos = target_seconds

                # 更新进度条位置（确保保持在拖动位置）
                self.progress_slider.set(float(value))

                # 更新显示
                current_minutes = int(target_seconds) // 60
                current_seconds = int(target_seconds) % 60
                self.current_time_label.config(text=f"{current_minutes:02d}:{current_seconds:02d}")

                # 如果正在播放，从目标位置开始播放
                if self.is_playing:
                    try:
                        # 使用pygame.mixer.music.set_pos()来实现跳转
                        # 注意：对于MP3文件，需要先rewind()再set_pos()才能绝对定位
                        # 对于OGG文件，set_pos()直接使用绝对位置
                        
                        # 获取文件扩展名来判断文件类型
                        file_ext = os.path.splitext(self.current_song)[1].lower()
                        
                        if file_ext == '.mp3':
                            # MP3文件：需要先rewind()，然后set_pos()使用绝对位置
                            # 先停止当前播放
                            pygame.mixer.music.stop()
                            # 重新加载
                            pygame.mixer.music.load(self.current_song)
                            # 播放
                            pygame.mixer.music.play()
                            # 等待一小段时间确保播放开始
                            time.sleep(0.1)
                            # 先rewind到开头（MP3需要这样才能绝对定位）
                            try:
                                pygame.mixer.music.rewind()
                            except:
                                pass
                            # 然后设置到目标位置（rewind后，set_pos使用绝对位置）
                            try:
                                pygame.mixer.music.set_pos(target_seconds)
                            except Exception as e:
                                print(f"MP3跳转错误: {e}")
                                # 如果set_pos失败，至少确保能正常播放
                                pass
                        else:
                            # OGG等其他格式：直接使用set_pos()设置绝对位置
                            try:
                                pygame.mixer.music.set_pos(target_seconds)
                            except Exception as e:
                                print(f"跳转错误: {e}")
                                # 如果set_pos失败，重新加载并播放
                                pygame.mixer.music.stop()
                                pygame.mixer.music.load(self.current_song)
                                pygame.mixer.music.play()
                                # 尝试再次设置位置
                                try:
                                    time.sleep(0.1)
                                    pygame.mixer.music.set_pos(target_seconds)
                                except:
                                    pass
                        
                        # 更新pause_pos和跳转信息
                        self.pause_pos = target_seconds
                        self.seek_offset = target_seconds  # 记录跳转位置
                        self.seek_start_time = time.time()  # 记录跳转开始时间
                        
                    except Exception as e:
                        print(f"跳转播放错误: {e}")
                        # 如果跳转失败，至少确保能正常播放
                        try:
                            pygame.mixer.music.stop()
                            pygame.mixer.music.load(self.current_song)
                            pygame.mixer.music.set_volume(self.volume)
                            pygame.mixer.music.play()
                            self.seek_offset = 0
                        except Exception as e2:
                            print(f"播放失败: {e2}")
                            messagebox.showerror("错误", f"无法播放音乐: {e2}")
            except Exception as e:
                print(f"拖动进度错误: {e}")
                messagebox.showerror("错误", "无法调节进度！")

    def __del__(self):
        """退出时清理资源"""
        pygame.mixer.quit()

if __name__ == "__main__":
    root = tk.Tk()
    app = MusicPlayer(root)
    root.mainloop()