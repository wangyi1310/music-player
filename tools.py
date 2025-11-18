import os
import sqlite3


class DBUtil:
    # SQLite数据库文件路径
    db_path = 'music.db'
    
    def __init__(self):
        """获取链接 获取游标，并确保数据库已初始化"""
        # 初始化数据库（如果不存在）
        self._init_db()
        # 连接数据库
        self.con = sqlite3.connect(DBUtil.db_path)
        self.cursor = self.con.cursor()
    
    def _init_db(self):
        """初始化数据库，创建必要的表结构"""
        # 检查数据库文件是否存在
        if not os.path.exists(DBUtil.db_path):
            # 连接（会自动创建）
            con = sqlite3.connect(DBUtil.db_path)
            cursor = con.cursor()
            
            # 创建用户表
            cursor.execute('''
            CREATE TABLE t_user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uname TEXT NOT NULL UNIQUE,
                passwd TEXT NOT NULL
            )
            ''')
            
            # 创建音乐表
            cursor.execute('''
            CREATE TABLE t_music (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                path TEXT NOT NULL
            )
            ''')
            
            # 创建播放列表关联表
            cursor.execute('''
            CREATE TABLE t_play_list (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                u_id INTEGER NOT NULL,
                m_id INTEGER NOT NULL,
                FOREIGN KEY (u_id) REFERENCES t_user(id),
                FOREIGN KEY (m_id) REFERENCES t_music(id)
            )
            ''')
            
            # 插入默认用户（用户名：bz，密码：123）
            cursor.execute('INSERT INTO t_user (uname, passwd) VALUES (?, ?)', ('bz', '123'))
            
            # 提交并关闭
            con.commit()
            cursor.close()
            con.close()
    
    def close(self):
        """关闭游标与链接"""
        if self.cursor:
            self.cursor.close()
        if self.con:
            self.con.close()
    
    def execute_dml(self, sql, *args):
        '''可以执行dml语句，增删改'''  
        try:
            # 执行sql（SQLite使用?作为参数占位符）
            sql = sql.replace('%s', '?')
            count = self.cursor.execute(sql, args)
            # 提交事务
            self.con.commit()
        except Exception as e:
            print(e)
            if self.con:
                self.con.rollback()
        finally:
            self.close()
    
    def execute_dml_back_id(self, sql, *args):
        '''
        可以执行dml语句，用于数据的增加，并返回新增记录的ID
        '''
        try:
            # 执行SQL（SQLite使用?作为参数占位符）
            sql = sql.replace('%s', '?')
            self.cursor.execute(sql, args)
            # 获取添加的id
            id = self.cursor.lastrowid
            # 提交事务
            self.con.commit()
            # 返回id
            return id
        except Exception as e:
            print(e)
            if self.con:
                self.con.rollback()
        finally:
            self.close()
    
    def query_one(self, sql, *args):
        """获取一条数据"""
        try:
            # 执行SQL（SQLite使用?作为参数占位符）
            sql = sql.replace('%s', '?')
            self.cursor.execute(sql, args)
            # 获取结果
            rs = self.cursor.fetchone()
            # 返回数据
            return rs
        except Exception as e:
            print(e)
        finally:
            self.close()
    
    def query_all(self, sql, *args):
        """获取多条数据"""
        try:
            # 执行SQL（SQLite使用?作为参数占位符）
            sql = sql.replace('%s', '?')
            self.cursor.execute(sql, args)
            # 返回结果集
            return self.cursor.fetchall()
        except Exception as e:
            print(e)
        finally:
            self.close()

if __name__ == '__main__':
    db = DBUtil()
    sql = 'select * from t_user;'
    print(db.query_one(sql))