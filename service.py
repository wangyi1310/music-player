import pygame
from tools import DBUtil

class MusicService:
    def __init__(self):
        self.user = None

    def login(self, uname: str, passwd: str) -> bool:
        '''
        登录功能
        :param uname: 用户名
        :param passwd: 密码
        :return: 登录成功返回True，失败返回False
        '''
        # 编写sql
        sql = 'select id,uname from t_user where uname=%s and passwd=%s'
        # 创建工具对象
        db = DBUtil()
        # 执行sql
        user = db.query_one(sql, uname, passwd)
        # 判断是否登录成功, 判断user是否有值,有值返回True,否则返回False
        if user:
            # print('登录成功')
            # 记录用户的信息
            self.user = user
            return True
        else:
            # print('登录失败')
            return False

    def add_music(self, files: tuple[str]) -> None:
        '''
        增加音乐功能
        :param files: 音乐文件路径，默认是多个，里面的元素是字符串
        :return: None
        '''
        # 编写sql
        insert_music_sql = 'insert into t_music (name,path) values (%s,%s)'
        # 遍历数据
        for f in files:
            print(f)
            # 根据路径名称获取音乐名
            name = f[f.rfind('/') + 1:f.rfind('.')]
            # 创建工具对象
            db = DBUtil()
            # 执行sql
            mid = db.execute_dml_back_id(insert_music_sql, name, f)
            # 编写用户和音乐关系的sql
            insert_play_music_sql = 'insert into t_play_list (u_id,m_id) values (%s,%s)'
            # 创建工具对象
            db = DBUtil()
            # 执行sql
            db.execute_dml(insert_play_music_sql, self.user[0], mid)

    def find_user_music(self) -> list[str]:
        # 编写sql
        sql = 'select m.name from t_play_list p left join t_music m on  p.m_id = m.id where u_id = %s'
        # 创建工具对象
        db = DBUtil()
        # 执行sql
        m_list = db.query_all(sql, self.user[0])
        # 返回结果
        return m_list

    def play_music(self, music_name: str):
        '''
        播放音乐
        :param music_name: 音乐名称
        '''
        # 获取音乐的路径path
        sql = 'select m.path from t_play_list p left join t_music m on p.m_id = m.id where u_id = %s and m.name= %s'
        # 执行sql
        path = DBUtil().query_one(sql, self.user[0], music_name)[0]
        # 将音乐名称传递给服务对象
        # 初始化-加载音乐的混合器
        pygame.mixer.init()
        # 加载并播放新歌曲
        pygame.mixer.music.load(path)
        pygame.mixer.music.play()

    def pause_music(self,music_name):
        '''暂停音乐'''
        pygame.mixer.music.pause()

    def unpause_music(self,music_name):
        """恢复播放"""
        pygame.mixer.music.unpause()

    def stop_music(self,music_name):
        '''停止音乐'''
        pygame.mixer.music.stop()

    def delete_music(self, music_name: str):
        '''删除音乐:param music_name: 音乐名称'''
        # 编写sql,查询要删除的音乐的id
        get_id_sql = 'select m.id from t_play_list p left join t_music m on p.m_id = m.id where u_id = %s and m.name=%s'
        # 执行sql
        rs = DBUtil().query_one(get_id_sql, self.user[0], music_name)[0]
        # 编写sql,删除播放列表
        delete_play_list_sql = 'delete from t_play_list where m_id = %s and u_id = %s'
        DBUtil().execute_dml(delete_play_list_sql, rs, self.user[0])
        # 编写sql,删除音乐表
        delete_music_sql = 'delete from t_music where id = %s'
        DBUtil().execute_dml(delete_music_sql, rs)
        pygame.mixer.music.stop()

    def update_total_time(self,music_name):
        # 获取音乐的路径path
        sql = 'select m.path from t_play_list p left join t_music m on p.m_id = m.id where u_id = %s and m.name= %s'
        # 执行sql
        path = DBUtil().query_one(sql, self.user[0], music_name)[0]
        pygame.mixer.music.load(path)



if __name__ == '__main__':
    ser = MusicService()
    ser.login('bz', '123')

