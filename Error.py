# -*- coding: utf-8 -*-
"""
错误处理模块
提供统一的错误处理装饰器和错误响应格式
包含数据库操作错误处理和通用异常处理
"""

import json
import pymysql
import pymysql.cursors
import Config
import logging
import logging.config

# ==================== 日志配置 ====================
# 加载日志配置文件
logging.config.fileConfig('logging.conf')
logger = logging.getLogger('webpy')

# ==================== 错误处理装饰器 ====================

def CatchError(func):
    """
    通用异常处理装饰器
    捕获函数执行过程中的所有异常，并记录到日志
    
    Args:
        func: 被装饰的函数
        
    Returns:
        function: 装饰后的函数
    """
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            # 记录异常信息到日志
            logger.exception(e)
    return wrapper

def DBCatchError(func):
    """
    数据库操作异常处理装饰器
    自动管理数据库连接、事务和游标，确保资源正确释放
    
    Args:
        func: 被装饰的数据库操作函数
        
    Returns:
        function: 装饰后的函数
    """
    def wrapper(*args, **kwargs):
        conn = None
        cursor = None
        try:
            # 从连接池获取数据库连接
            conn: pymysql.Connection = Config.pool.connection()
            cursor: pymysql.cursors.Cursor = conn.cursor()
            
            # 将游标注入到函数参数中
            kwargs['cursor'] = cursor
            
            # 开启数据库事务
            conn.begin()
            
            # 执行数据库操作函数
            res = func(*args, **kwargs)
            
            # 提交事务
            conn.commit()
            return res
            
        except pymysql.MySQLError as e:
            # 数据库异常时回滚事务
            if conn:
                conn.rollback()
            # 记录数据库异常日志
            logger.exception(e)
        finally:
            # 确保资源正确释放
            if cursor:
                cursor.close()  # 关闭游标
            if conn:
                conn.close()  # 将连接归还连接池
    return wrapper

# ==================== 错误响应工具函数 ====================

def ErrResult(code, reason):
    """
    生成标准错误响应格式
    
    Args:
        code: 错误码
        reason: 错误原因描述
        
    Returns:
        str: JSON格式的错误响应
    """
    return json.dumps({'code': code, 'reason': reason})