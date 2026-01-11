# -*- coding: utf-8 -*-
"""
Redis Session存储实现
继承web.session.Store，实现基于Redis的Session存储
解决分布式部署中的Session同步问题
"""

import redis
import json
from web.session import Store

class RedisStore(Store):
    """
    基于Redis的Session存储类
    实现Session数据的Redis存储，支持自动过期和序列化
    """
    
    def __init__(self, grds, timeout):
        """
        初始化Redis Session存储
        
        Args:
            grds: Redis连接对象
            timeout: Session过期时间（秒）
        """
        self.redis = grds
        self.timeout = timeout
        print("Redis Session Store initialized")

    def encode(self, session_dict):
        """
        将Session字典序列化为JSON字符串
        
        Args:
            session_dict: Session数据字典
            
        Returns:
            str: JSON序列化后的字符串
        """
        return json.dumps(session_dict)
    
    def decode(self, session_data):
        """
        将JSON字符串反序列化为Session字典
        
        Args:
            session_data: JSON序列化的Session数据
            
        Returns:
            dict: Session数据字典
        """
        return json.loads(session_data)

    def __contains__(self, key):
        """
        检查Session Key是否存在
        
        Args:
            key: Session Key
            
        Returns:
            bool: Key是否存在
        """
        return self.redis.exists(key)

    def __getitem__(self, key):
        """
        获取Session数据，并自动续期
        
        Args:
            key: Session Key
            
        Returns:
            dict: Session数据字典
            
        Raises:
            KeyError: 当Session不存在时
        """
        value = self.redis.get(key)
        if value:
            # 获取数据时自动续期
            self.redis.expire(key, self.timeout)
            return self.decode(value)
        else:
            raise KeyError(key)

    def __setitem__(self, key, value):
        """
        设置Session数据，并设置过期时间
        
        Args:
            key: Session Key
            value: Session数据字典
        """
        print("Setting session data for key:", key)
        self.redis.setex(key, self.timeout, self.encode(value))

    def __delitem__(self, key):
        """
        删除Session数据
        
        Args:
            key: Session Key
        """
        self.redis.delete(key)

    def cleanup(self, timeout):
        """
        清理过期Session（Redis自动处理，无需实现）
        
        Args:
            timeout: 过期时间（Redis自动处理）
        """
        # Redis自身支持过期时间，因此这里不需要实现清理逻辑
        pass