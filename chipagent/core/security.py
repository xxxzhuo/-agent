"""
安全和权限控制模块
"""

import hashlib
import hmac
import time
import json
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass, field
from chipagent.logging_config import LoggerManager

logger = LoggerManager.get_logger("core.security")


class Permission(Enum):
    """权限枚举"""
    # 工具权限
    USE_TOOLS = "use_tools"
    USE_ADVANCED_TOOLS = "use_advanced_tools"
    
    # Agent权限
    USE_SINGLE_AGENT = "use_single_agent"
    USE_MULTI_AGENTS = "use_multi_agents"
    
    # 系统权限
    VIEW_CONFIG = "view_config"
    MODIFY_CONFIG = "modify_config"
    VIEW_LOGS = "view_logs"
    CLEAR_MEMORY = "clear_memory"
    
    # 数据权限
    ACCESS_RAG = "access_rag"
    ACCESS_MEMORY = "access_memory"


class UserRole(Enum):
    """用户角色"""
    ADMIN = "admin"
    DEVELOPER = "developer"
    USER = "user"
    GUEST = "guest"


@dataclass
class User:
    """用户信息"""
    user_id: str
    username: str
    role: UserRole
    permissions: List[Permission] = field(default_factory=list)
    api_key: Optional[str] = None
    is_active: bool = True
    created_at: float = field(default_factory=time.time)
    last_login: Optional[float] = None
    
    def has_permission(self, permission: Permission) -> bool:
        """检查用户是否有某个权限"""
        return permission in self.permissions
    
    def add_permission(self, permission: Permission) -> None:
        """添加权限"""
        if permission not in self.permissions:
            self.permissions.append(permission)
            logger.info(f"用户 {self.username} 获得权限: {permission.value}")
    
    def revoke_permission(self, permission: Permission) -> None:
        """撤销权限"""
        if permission in self.permissions:
            self.permissions.remove(permission)
            logger.warning(f"用户 {self.username} 撤销权限: {permission.value}")


class SecurityManager:
    """安全管理器"""
    
    # 默认角色权限映射
    ROLE_PERMISSIONS = {
        UserRole.ADMIN: [
            Permission.USE_TOOLS, Permission.USE_ADVANCED_TOOLS,
            Permission.USE_SINGLE_AGENT, Permission.USE_MULTI_AGENTS,
            Permission.VIEW_CONFIG, Permission.MODIFY_CONFIG,
            Permission.VIEW_LOGS, Permission.CLEAR_MEMORY,
            Permission.ACCESS_RAG, Permission.ACCESS_MEMORY
        ],
        UserRole.DEVELOPER: [
            Permission.USE_TOOLS, Permission.USE_ADVANCED_TOOLS,
            Permission.USE_SINGLE_AGENT, Permission.USE_MULTI_AGENTS,
            Permission.VIEW_CONFIG,
            Permission.ACCESS_RAG, Permission.ACCESS_MEMORY
        ],
        UserRole.USER: [
            Permission.USE_TOOLS,
            Permission.USE_SINGLE_AGENT, Permission.USE_MULTI_AGENTS,
            Permission.ACCESS_RAG, Permission.ACCESS_MEMORY
        ],
        UserRole.GUEST: [
            Permission.USE_TOOLS,
            Permission.USE_SINGLE_AGENT
        ]
    }
    
    def __init__(self):
        self.users: Dict[str, User] = {}
        self.current_user: Optional[User] = None
        self.api_keys: Dict[str, str] = {}  # api_key -> user_id
        self.blacklist: set = set()  # 黑名单用户ID
        logger.info("初始化安全管理器")
    
    def create_user(self, user_id: str, username: str, role: UserRole) -> User:
        """创建用户"""
        if user_id in self.users:
            logger.warning(f"用户已存在: {user_id}")
            return self.users[user_id]
        
        user = User(
            user_id=user_id,
            username=username,
            role=role,
            permissions=self.ROLE_PERMISSIONS[role].copy()
        )
        self.users[user_id] = user
        logger.info(f"创建用户: {username} ({role.value})")
        return user
    
    def authenticate(self, user_id: str, password_hash: str) -> bool:
        """认证用户"""
        if user_id not in self.users:
            logger.warning(f"用户不存在: {user_id}")
            return False
        
        user = self.users[user_id]
        
        if not user.is_active:
            logger.warning(f"用户被禁用: {user_id}")
            return False
        
        if user_id in self.blacklist:
            logger.warning(f"用户在黑名单中: {user_id}")
            return False
        
        # 实际应用中应该验证密码哈希
        self.current_user = user
        user.last_login = time.time()
        logger.info(f"用户认证成功: {user.username}")
        return True
    
    def generate_api_key(self, user_id: str) -> str:
        """为用户生成API密钥"""
        if user_id not in self.users:
            logger.error(f"用户不存在: {user_id}")
            return ""
        
        # 生成API密钥
        api_key = hashlib.sha256(
            f"{user_id}:{time.time()}:{hmac.new(b'secret', b'data', hashlib.sha256).hexdigest()}"
            .encode()
        ).hexdigest()
        
        self.api_keys[api_key] = user_id
        self.users[user_id].api_key = api_key
        logger.info(f"为用户生成API密钥: {user_id}")
        return api_key
    
    def verify_api_key(self, api_key: str) -> Optional[User]:
        """验证API密钥"""
        if api_key not in self.api_keys:
            logger.warning(f"无效的API密钥")
            return None
        
        user_id = self.api_keys[api_key]
        user = self.users.get(user_id)
        
        if not user or not user.is_active:
            logger.warning(f"API密钥对应的用户无效: {user_id}")
            return None
        
        return user
    
    def check_permission(self, permission: Permission) -> bool:
        """检查当前用户是否有权限"""
        if not self.current_user:
            logger.warning("没有当前用户")
            return False
        
        has_perm = self.current_user.has_permission(permission)
        if not has_perm:
            logger.warning(f"用户 {self.current_user.username} 没有权限: {permission.value}")
        
        return has_perm
    
    def get_current_user(self) -> Optional[User]:
        """获取当前用户"""
        return self.current_user
    
    def logout(self) -> None:
        """登出当前用户"""
        if self.current_user:
            logger.info(f"用户登出: {self.current_user.username}")
            self.current_user = None
    
    def disable_user(self, user_id: str) -> None:
        """禁用用户"""
        if user_id in self.users:
            self.users[user_id].is_active = False
            self.blacklist.add(user_id)
            logger.warning(f"用户已禁用: {user_id}")
    
    def enable_user(self, user_id: str) -> None:
        """启用用户"""
        if user_id in self.users:
            self.users[user_id].is_active = True
            self.blacklist.discard(user_id)
            logger.info(f"用户已启用: {user_id}")


class AuditLogger:
    """审计日志记录器"""
    
    def __init__(self):
        self.audit_log: List[Dict[str, Any]] = []
        logger.info("初始化审计日志记录器")
    
    def log_action(self, user_id: str, action: str, resource: str, 
                   details: Optional[Dict[str, Any]] = None, success: bool = True) -> None:
        """记录操作审计日志"""
        entry = {
            "timestamp": time.time(),
            "user_id": user_id,
            "action": action,
            "resource": resource,
            "success": success,
            "details": details or {}
        }
        self.audit_log.append(entry)
        
        status = "成功" if success else "失败"
        logger.info(f"审计: {user_id} - {action} {resource} ({status})")
    
    def get_audit_log(self, user_id: Optional[str] = None, 
                      action: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取审计日志"""
        results = self.audit_log
        
        if user_id:
            results = [log for log in results if log["user_id"] == user_id]
        
        if action:
            results = [log for log in results if log["action"] == action]
        
        return results
    
    def clear_audit_log(self) -> None:
        """清除审计日志"""
        self.audit_log.clear()
        logger.warning("审计日志已清除")
