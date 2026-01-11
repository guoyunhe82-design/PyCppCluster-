# -*- coding: utf-8 -*-
"""
游戏后端服务器配置文件
包含数据库连接池、Redis连接、业务常量等核心配置
"""

import web
import time
import pymysql
import pymysql.cursors
import redis
from dbutils.pooled_db import PooledDB

# ==================== 数据库配置 ====================
# MySQL数据库连接参数
DB_HOST = '10.2.24.4'        # 数据库主机地址
DB_PORT = 3306               # 数据库端口
DB_USER = 'pointer_xuan'     # 数据库用户名
DB_PWD = '123456'           # 数据库密码
DB_NAME = 'gamedb'          # 数据库名称

# dbconn = pymysql.connect(
#     host = DB_HOST,
#     port = DB_PORT,
#     user = DB_USER,
#     password = DB_PWD,
#     charset = 'utf8',
#     database = DB_NAME,
#     cursorclass = pymysql.cursors.DictCursor
# )

# ==================== 数据库连接池配置 ====================
# 使用dbutils.pooled_db实现MySQL连接池，提升数据库访问性能
pool = PooledDB(
    creator=pymysql,           # 数据库驱动，使用pymysql连接MySQL数据库
    maxconnections=10,         # 连接池中允许的最大连接数
    mincached=2,              # 初始化时创建的空闲连接数
    maxcached=5,              # 连接池中空闲连接的最大数量
    maxshared=3,              # 连接池中共享连接的最大数目
    blocking=True,            # 如果没有可用连接时，是否允许阻塞等待
    host=DB_HOST,             # 数据库主机
    port=DB_PORT,             # 数据库端口
    user=DB_USER,             # 数据库用户名
    password=DB_PWD,          # 数据库密码
    db=DB_NAME,               # 数据库名称
    cursorclass=pymysql.cursors.DictCursor  # 游标类型，返回字典格式结果
)

# conn:pymysql.Connection = pool.connection()

# cursor:pymysql.cursors.Cursor = conn.cursor()

# try:
#     cursor.execute("select * from user")
#     res = cursor.fetchall()
#     for r in res:
#         print(r)
# except:
#     pass
# finally:
#     cursor.close()  # 关闭游标
#     conn.close()  # 将连接归还数据库连接池

# 获取结果
# cursor.fetchall()  # 获取所有记录
# cursor.fetchone()  # 获取一个记录
# cursor.fetchmany(2)  # 获取指定个数记录
# userid = '13839365430'

# sql注入
# 解决sql注入问题：参数化查询
# sqlStr = "select * from user where userid = %s"
# cursor.execute(sqlStr, (userid,))

# cursor = dbconn.cursor()
# sqlStr = "select * from user"
# cursor.execute(sqlStr)
# res = cursor.fetchall()
# print(res)
# dbconn.commit()

# time.sleep(10)

# sqlStr = "select * from user"
# cursor.execute(sqlStr)
# res = cursor.fetchall()
# print(res)

# # 批量操作
# data = []
# for i in range(1,101):
#     data.append((i, '123456'))

# cursor = dbconn.cursor()

# start_time = time.time()

# # for d in data:
# #     sqlStr = "insert into test values(%s, %s)"
# #     cursor.execute(sqlStr, d)
# sqlStr = "insert into test values(%s, %s)"
# cursor.executemany(sqlStr, data)

# dbconn.commit()

# end_time = time.time()
# print(end_time - start_time)

# ==================== 业务常量配置 ====================
# 账号相关配置
DEFAULT_SECPASSWORD = 000000    # 默认二级密码
USER_STATUS_NOLMAL = 0          # 账号正常状态
USER_STATUS_FREEZE = 1          # 账号冻结状态

# ==================== Redis配置 ====================
# Redis连接配置，用于缓存和Session存储
grds = redis.Redis(
    host='127.0.0.1',           # Redis服务器地址
    port=6379,                  # Redis服务器端口
    password='123456'           # Redis密码
)

# ==================== Redis Key模板配置 ====================
# 用户背包缓存Key模板，存储用户道具信息
KEY_PACKAGE = "KEY_PACKAGE_{userid}"
KEY_PACKAGE_EXPIRE_TIME = 7*24*60*60  # 背包缓存过期时间：7天

# Session过期时间配置
SESSION_EXPIRETIME = 10 * 60    # Session过期时间：10分钟

# ==================== 邮件服务配置 ====================
# C++邮件服务器连接配置
MAIL_HOST = "127.0.0.1"         # 邮件服务器地址
MAIL_PORT = 1234                # 邮件服务器端口

# 邮件系统Redis Key模板
KEY_MAIL_LIST = "KEY_MAIL_LIST_{userid}"      # 用户邮件列表Key
KEY_MAIL_DETAIL = "KEY_MAIL_DETAIL_{mailid}"  # 邮件详情Key

# ==================== Redis Key使用示例 ====================
"""
邮件系统Redis Key结构示例：
KEY_MAIL_LIST_18988888888          # 用户邮件列表，存储邮件ID列表
├── 18988888888_1741951739         # 邮件ID1
├── 18988888888_1741952008         # 邮件ID2
└── ...

KEY_MAIL_DETAIL_18988888888_1741951739  # 邮件详情，存储具体邮件内容
├── title: "邮件标题"
├── context: "邮件内容"
├── attach: "附件信息"
└── ...
"""