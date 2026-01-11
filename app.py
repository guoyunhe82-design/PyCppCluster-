# -*- coding: utf-8 -*-
"""
游戏后端服务器主应用文件
基于Web.py框架，提供RESTful API接口
包含用户注册登录、商店系统、任务系统、邮件系统等功能
"""

import web
import Account
import json
import ErrorCfg
import Error
import Shop
import Task
from RedisStore import RedisStore
import Config
import Lobby

# ==================== URL路由配置 ====================
# 定义所有API接口路由
urls = (
    '/', 'Hello',                    # 首页测试接口
    '/register', 'Register',         # 用户注册接口
    '/login', 'Login',               # 用户登录接口
    '/shop/cfg', 'Shopcfg',          # 获取商店配置接口
    '/shop/buy', 'Shopbuy',          # 商店购买接口
    '/task/cfg', 'Taskcfg',          # 获取任务配置接口
    '/task/reward', 'Taskreward',    # 任务奖励领取接口
    '/sign', 'Sign',                 # 用户签到接口
    '/mail/send', 'Mailsend',        # 发送邮件接口
    '/mail/list', 'Maillist',        # 获取邮件列表接口
)

# 创建Web应用实例
app = web.application(urls, globals())

# ==================== Session配置 ====================
# 配置基于Redis的Session存储，解决分布式部署中的Session同步问题
if web.config.get('_session') is None:
    # 使用Redis存储Session，替代默认的文件存储
    session = web.session.Session(app, RedisStore(Config.grds, Config.SESSION_EXPIRETIME))
    web.config._session = session
else:
    session = web.config._session


# ==================== API接口实现 ====================

class Hello:
    """首页测试接口"""
    def GET(self):
        return 'Hello, World!'

class Register:
    """用户注册接口"""
    @Error.CatchError
    def POST(self):
        # 获取注册参数
        req = web.input(phonenum='', password='', nick='', sex='', idcard='')
        phonenum = req['phonenum']
        password = req['password']
        nick = req['nick']
        sex = req['sex']
        idcard = req['idcard']

        # 1. 检测手机号格式是否正确
        if not Account.CheckPhonenum(phonenum):
            return Error.ErrResult(ErrorCfg.EC_REGISTER_PHONENUM_TYPE_ERROR, ErrorCfg.ER_REGISTER_PHONENUM_TYPE_ERROR)

        # 2. 检测密码格式是否符合要求（8-16位，包含数字和字母）
        if not Account.CheckPassword(password):
            return Error.ErrResult(ErrorCfg.EC_REGISTER_PASSWORD_TYPE_ERROR, ErrorCfg.ER_REGISTER_PASSWORD_TYPE_ERROR)

        # 3. 检测账号是否已存在
        if not Account.CheckUserIdNotRepeat(phonenum):
            return Error.ErrResult(ErrorCfg.EC_REGISTER_USERID_REPEAT, ErrorCfg.ER_REGISTER_USERID_REPEAT)

        # 4. 检测身份证号格式（可选，当前已注释）
        # if not Account.CheckIdCard(idcard):
        #     return Error.ErrResult(ErrorCfg.EC_REGISTER_IDCARD_TYPE_ERROR, ErrorCfg.ER_REGISTER_IDCARD_TYPE_ERROR)

        # 5. 执行用户注册，包括创建用户记录和初始化背包
        Account.InitUser(phonenum, password, nick, sex, idcard)

        return json.dumps({'code': ErrorCfg.EC_REQ_NOLMAL})
    

class Login:
    """用户登录接口"""
    @Error.CatchError
    def POST(self):
        # 获取登录参数
        req = web.input(userid='', password='')
        userid = req['userid']
        password = req['password']
        
        # 1. 验证账号密码是否正确
        res = Account.VerifyAccount(userid, password)
        if res['code'] != ErrorCfg.EC_REQ_NOLMAL:
            return Error.ErrResult(res['code'], res['reason'])
        
        # 2. 处理登录成功后的操作（设置Session、更新登录时间等）
        res = Account.HanleLogin(userid, session)
        if res['code'] != ErrorCfg.EC_REQ_NOLMAL:
            return Error.ErrResult(res['code'], res['reason'])
        
        return {'code': 0}

class Shopcfg:
    """获取商店配置接口"""
    @Error.CatchError
    @Account.CheckLogin  # 需要登录验证
    def GET(self):
        # 获取客户端版本号
        req = web.input(version="")
        version = int(req['version'])
        
        # 根据版本号获取商店配置
        shopcfg = Shop.GetShopCfg(version)
        return {'code': 0, 'shopcfg': shopcfg}

class Shopbuy:
    """商店购买接口"""
    @Error.CatchError
    @Account.CheckLogin  # 需要登录验证
    def POST(self):
        # 获取购买参数
        req = web.input(userid='', propid='', propnum='', shopversion='', version='', paytype='')
        userid = int(req['userid'])
        propid = int(req['propid'])
        propnum = int(req['propnum'])
        shopversion = int(req['shopversion'])
        version = int(req['version'])
        paytype = int(req['paytype'])
        
        # 执行购买逻辑
        dictInfo = Shop.ShopBuy(userid, propid, propnum, shopversion, version, paytype)
        return json.dumps(dictInfo)


class Taskcfg:
    """获取任务配置接口"""
    @Error.CatchError
    @Account.CheckLogin  # 需要登录验证
    def GET(self):
        # 获取用户ID和客户端版本号
        req = web.input(userid='', version='')
        userid = req['userid']
        version = int(req['version'])
        
        # 获取用户任务配置
        taskcfg = Task.GetTaskCfg(userid, version)
        return json.dumps({'code': 0, 'taskcfg': taskcfg})
    
class Taskreward:
    """任务奖励领取接口"""
    @Error.CatchError
    @Account.CheckLogin  # 需要登录验证
    def POST(self):
        req = web.input(userid='', taskid='')
        # TODO: 实现任务奖励领取逻辑
        return {'code': 0}

class Sign:
    """用户签到接口"""
    @Error.CatchError
    @Account.CheckLogin  # 需要登录验证
    def POST(self):
        # 获取签到参数
        req = web.input(userid='', signtype='1', date='')
        userid = int(req['userid'])
        signtype = int(req['signtype'])
        date = req['date']
        
        # 执行签到操作
        Task.UserSign(userid, signtype, date)
        return json.dumps({'code': 0})

# ==================== WSGI应用入口 ====================
# 导出WSGI应用对象，供uWSGI服务器使用
application = app.wsgifunc()

class Mailsend:
    """发送邮件接口"""
    @Error.CatchError
    def POST(self):
        # 获取邮件发送参数
        req = web.input(
            useridlist='', title='', context='', type='',
            attach={}, isglobal=0, fromuserid=0, buttontext='',
        )
        
        # 处理用户ID列表（逗号分隔的字符串转数组）
        req['useridlist'] = req['useridlist'].split(',')
        # 处理附件信息（JSON字符串转对象）
        req['attach'] = json.loads(req['attach'])
        
        # 发送邮件到C++邮件服务器
        Lobby.SendMail(req)
        return json.dumps({"code": 0})
    
class Maillist:
    """获取邮件列表接口"""
    @Error.CatchError
    @Account.CheckLogin  # 需要登录验证
    def GET(self):
        # 获取用户ID
        req = web.input(userid='')
        userid = int(req.userid)
        
        # 获取用户邮件列表
        mailinfolist = Lobby.GetMailList(userid)
        return json.dumps({'code': 0, 'mailinfolist': mailinfolist})

# ==================== 开发调试入口 ====================
# 开发环境下可以直接运行此文件启动服务器
# if __name__ == "__main__":
#     app.run()
