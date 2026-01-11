# -*- coding: utf-8 -*-
"""
数据库管理模块
提供所有数据库操作的封装，包括用户管理、背包管理等
使用装饰器自动管理数据库连接和事务
"""

import Error
import pymysql.cursors
import Config

# ==================== 用户管理相关数据库操作 ====================

@Error.DBCatchError
def DBInsertRegisterUser(phonenum, password, nick, sex, idcard, now, cursor:pymysql.cursors.DictCursor = None):
    """
    插入新注册用户到数据库
    
    Args:
        phonenum: 手机号（作为用户ID）
        password: 密码
        nick: 昵称
        sex: 性别
        idcard: 身份证号
        now: 创建时间
        cursor: 数据库游标（由装饰器自动注入）
    """
    sqlStr = "insert into user(userid,password,secpassword,nick,phonenum,sex,idcard,status,createtime) values(%s,%s,%s,%s,%s,%s,%s,%s,%s)"
    cursor.execute(sqlStr, (int(phonenum), password, Config.DEFAULT_SECPASSWORD, nick, phonenum, sex, idcard, Config.USER_STATUS_NOLMAL, now))

# ==================== 背包管理相关数据库操作 ====================

@Error.DBCatchError
def DBInitPackage(userid, packageInfoList, now, cursor:pymysql.cursors.DictCursor = None):
    """
    初始化用户背包，批量插入初始道具
    
    Args:
        userid: 用户ID
        packageInfoList: 道具信息列表，包含propid、propnum、proptype
        now: 创建时间
        cursor: 数据库游标（由装饰器自动注入）
    """
    sqlStr = "insert into package(userid, propid, propnum, proptype, freshtime) values(%s,%s,%s,%s,%s)"
    data = []
    for info in packageInfoList:
        data.append((userid, info['propid'], info['propnum'], info['proptype'], now))
    cursor.executemany(sqlStr, data)

@Error.DBCatchError
def DBGetPackageIdAndNum(userid, cursor:pymysql.cursors.DictCursor = None):
    """
    获取用户背包中所有道具的ID和数量
    
    Args:
        userid: 用户ID
        cursor: 数据库游标（由装饰器自动注入）
    
    Returns:
        list: 道具信息列表，每个元素包含propid和propnum
    """
    sqlStr = "select propid, propnum from package where userid = %s"
    cursor.execute(sqlStr, (userid,))
    res = cursor.fetchall()
    return res

@Error.DBCatchError
def DBUpdatePackageInfoByField(userid, propid, propnum, now, cursor:pymysql.cursors.DictCursor = None):
    """
    更新用户背包中指定道具的数量
    
    Args:
        userid: 用户ID
        propid: 道具ID
        propnum: 道具数量
        now: 更新时间
        cursor: 数据库游标（由装饰器自动注入）
    """
    sqlStr = "update package set propnum = %s, freshtime = %s where userid = %s and propid = %s"
    cursor.execute(sqlStr, (propnum, now, userid, propid))

@Error.DBCatchError
def DBUpdatePackageInfo(data, cursor:pymysql.cursors.DictCursor = None):
    """
    批量更新用户背包道具信息
    
    Args:
        data: 更新数据列表，每个元素为(propnum, freshtime, userid, propid)
        cursor: 数据库游标（由装饰器自动注入）
    """
    sqlStr = "update package set propnum = %s, freshtime = %s where userid = %s and propid = %s"
    cursor.executemany(sqlStr, data)