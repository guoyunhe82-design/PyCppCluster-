# 游戏后端服务器项目

## 项目概述

这是一个基于Python和C++的混合架构游戏后端服务器项目，采用现代化的技术栈实现高性能、高并发的游戏服务。项目集成了用户管理、商店系统、任务系统、邮件系统等完整的游戏后端功能。

## 技术架构

### 核心技术栈

- **Web框架**: Web.py (Python)
- **数据库**: MySQL + Redis
- **应用服务器**: uWSGI
- **网络库**: libhv (C++)
- **通信协议**: Protocol Buffers
- **进程管理**: Supervisor
- **反向代理**: Nginx

### 架构特点

1. **模块化设计**: 采用模块化架构，各功能模块独立开发维护
2. **混合语言**: Python处理业务逻辑，C++处理高性能网络通信
3. **缓存策略**: Redis作为缓存中间件，提升系统性能
4. **连接池**: 数据库连接池管理，减少连接开销
5. **异步处理**: C++邮件服务器采用异步Redis操作

## 项目结构

```
webcppcluster/
├── app.py                 # 主应用文件，API路由定义
├── Config.py              # 配置文件，数据库和Redis连接配置
├── DBManage.py            # 数据库管理模块
├── RedisStore.py          # Redis Session存储实现
├── Error.py               # 错误处理模块
├── Account.py             # 用户账户管理模块
├── Shop.py                # 商店系统模块
├── Task.py                # 任务系统模块
├── Lobby.py               # 大厅系统模块
├── Action.py              # 行为监控模块
├── ActionMonitor.py       # 行为监控器
├── TaskMonitor.py         # 任务监控器
├── service.py             # 服务通信模块
├── logging.conf           # 日志配置文件
├── uwsgi.ini              # uWSGI配置文件
├── proto/                 # Protocol Buffers定义文件
│   ├── general.proto      # 通用消息定义
│   ├── message.proto      # 消息定义
│   └── proto.sh           # 编译脚本
└── MailServer/            # C++邮件服务器
    ├── mail_server.cpp    # 邮件服务器主程序
    ├── proto/             # Protocol Buffers定义
    ├── include/           # 头文件目录
    └── generated/         # 生成的代码文件
```

## 核心功能模块

### 1. 用户管理系统 (Account.py)

- **用户注册**: 支持手机号注册，包含格式验证
- **用户登录**: 基于Session的登录验证
- **数据验证**: 手机号、密码、身份证号格式验证
- **登录装饰器**: `@CheckLogin` 自动验证用户登录状态

**主要功能**:
- `CheckPhonenum()`: 手机号格式验证
- `CheckPassword()`: 密码强度验证
- `CheckUserIdNotRepeat()`: 用户ID重复检查
- `InitUser()`: 用户注册初始化
- `VerifyAccount()`: 账号密码验证
- `HanleLogin()`: 登录后处理

### 2. 商店系统 (Shop.py)

- **商品配置**: 支持版本控制的商品配置
- **购买逻辑**: 完整的购买流程，包含余额检查
- **道具发放**: 购买后自动发放道具到背包
- **价格计算**: 支持折扣和多种支付方式

**主要功能**:
- `GetShopCfg()`: 获取商店配置
- `ShopBuy()`: 执行购买操作
- `PresentProp()`: 发放道具

### 3. 任务系统 (Task.py)

- **任务配置**: 支持日/周/月/年任务
- **进度跟踪**: 实时跟踪任务完成进度
- **奖励系统**: 任务完成奖励发放
- **签到功能**: 基于位图的签到系统

**主要功能**:
- `GetTaskCfg()`: 获取任务配置
- `UserSign()`: 用户签到
- `InitTaskCfg()`: 初始化任务配置

### 4. 邮件系统

#### Python邮件接口 (Lobby.py)
- **邮件发送**: 支持批量邮件发送
- **邮件列表**: 获取用户邮件列表
- **附件处理**: 支持邮件附件

#### C++邮件服务器 (MailServer/mail_server.cpp)
- **高性能处理**: 基于libhv的异步网络处理
- **Redis集成**: 异步Redis操作，支持高并发
- **Protocol Buffers**: 二进制协议通信

### 5. 数据库管理 (DBManage.py)

- **连接池管理**: 自动管理数据库连接
- **事务处理**: 自动事务管理，异常回滚
- **批量操作**: 支持批量数据库操作

**主要功能**:
- `DBInsertRegisterUser()`: 插入注册用户
- `DBInitPackage()`: 初始化用户背包
- `DBGetPackageIdAndNum()`: 获取背包道具
- `DBUpdatePackageInfo()`: 更新背包信息

### 6. Redis存储 (RedisStore.py)

- **Session存储**: 基于Redis的分布式Session
- **自动过期**: 支持Session自动过期
- **序列化**: JSON序列化/反序列化

### 7. 错误处理 (Error.py)

- **统一异常处理**: 装饰器模式统一处理异常
- **数据库异常**: 专门的数据库异常处理
- **日志记录**: 自动记录异常日志

## API接口文档

### 用户相关接口

#### 用户注册
- **URL**: `/register`
- **方法**: POST
- **参数**: 
  - `phonenum`: 手机号
  - `password`: 密码
  - `nick`: 昵称
  - `sex`: 性别
  - `idcard`: 身份证号

#### 用户登录
- **URL**: `/login`
- **方法**: POST
- **参数**:
  - `userid`: 用户ID
  - `password`: 密码

### 商店相关接口

#### 获取商店配置
- **URL**: `/shop/cfg`
- **方法**: GET
- **参数**:
  - `version`: 客户端版本号

#### 购买商品
- **URL**: `/shop/buy`
- **方法**: POST
- **参数**:
  - `userid`: 用户ID
  - `propid`: 道具ID
  - `propnum`: 购买数量
  - `shopversion`: 商店版本
  - `version`: 客户端版本
  - `paytype`: 支付方式

### 任务相关接口

#### 获取任务配置
- **URL**: `/task/cfg`
- **方法**: GET
- **参数**:
  - `userid`: 用户ID
  - `version`: 客户端版本

#### 用户签到
- **URL**: `/sign`
- **方法**: POST
- **参数**:
  - `userid`: 用户ID
  - `signtype`: 签到类型
  - `date`: 签到日期

### 邮件相关接口

#### 发送邮件
- **URL**: `/mail/send`
- **方法**: POST
- **参数**:
  - `useridlist`: 收件人列表（逗号分隔）
  - `title`: 邮件标题
  - `context`: 邮件内容
  - `type`: 邮件类型
  - `attach`: 附件信息（JSON格式）
  - `fromuserid`: 发件人ID
  - `buttontext`: 按钮文本

#### 获取邮件列表
- **URL**: `/mail/list`
- **方法**: GET
- **参数**:
  - `userid`: 用户ID

## 部署配置

### 环境要求

- Python 3.8+
- MySQL 5.7+
- Redis 6.0+
- uWSGI
- Nginx
- Supervisor

### 数据库配置

1. **MySQL配置**:
   ```sql
   CREATE DATABASE gamedb;
   CREATE TABLE user (
       userid BIGINT PRIMARY KEY,
       password VARCHAR(255),
       secpassword INT,
       nick VARCHAR(100),
       phonenum VARCHAR(20),
       sex TINYINT,
       idcard VARCHAR(20),
       status TINYINT,
       createtime DATETIME,
       lastlogintime DATETIME
   );
   
   CREATE TABLE package (
       userid BIGINT,
       propid INT,
       propnum INT,
       proptype TINYINT,
       freshtime DATETIME,
       PRIMARY KEY (userid, propid)
   );
   ```

2. **Redis配置**:
   ```bash
   # 启动Redis服务
   redis-server --port 6379 --requirepass 123456
   ```

### 应用部署

1. **安装依赖**:
   ```bash
   pip install web.py pymysql redis dbutils
   ```

2. **配置uWSGI**:
   ```ini
   [uwsgi]
   http = 0.0.0.0:8085
   chdir = /path/to/webcppcluster
   wsgi-file = app.py
   master = True
   processes = 4
   daemonize = /var/log/uwsgi.log
   ```

3. **配置Nginx**:
   ```nginx
   upstream game_backend {
       server 127.0.0.1:8085;
   }
   
   server {
       listen 80;
       location / {
           proxy_pass http://game_backend;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

4. **编译C++邮件服务器**:
   ```bash
   cd MailServer
   g++ -o mail_server mail_server.cpp -lhv -lhiredis -lprotobuf
   ```

## 性能优化

### 1. 数据库优化
- 使用连接池减少连接开销
- 批量操作提升写入性能
- 索引优化查询性能

### 2. 缓存策略
- Redis缓存热点数据
- Session分布式存储
- 邮件系统Redis存储

### 3. 网络优化
- C++异步网络处理
- Protocol Buffers压缩传输
- 连接复用

### 4. 并发处理
- uWSGI多进程部署
- 异步Redis操作
- 互斥锁保护共享资源

## 监控和日志

### 日志配置
- 使用Python logging模块
- 按天轮转日志文件
- 分级日志记录

### 监控指标
- 数据库连接池状态
- Redis连接状态
- 接口响应时间
- 错误率统计

## 安全考虑

1. **数据验证**: 严格的输入数据验证
2. **SQL注入防护**: 参数化查询
3. **Session安全**: Redis存储，自动过期
4. **密码安全**: 密码强度验证
5. **访问控制**: 登录状态验证

## 扩展性设计

1. **模块化架构**: 便于功能扩展
2. **配置化**: 支持动态配置
3. **版本控制**: 支持客户端版本管理
4. **分布式部署**: 支持水平扩展

## 开发规范

1. **代码注释**: 详细的函数和模块注释
2. **错误处理**: 统一的异常处理机制
3. **日志记录**: 完整的操作日志
4. **配置管理**: 集中化配置管理

## 联系方式

如有问题或建议，请联系项目维护者。

---

*本文档最后更新时间: 2024年*
