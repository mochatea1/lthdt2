"""
Permission System - Hệ thống phân quyền
MANAGER: Có đầy đủ quyền
STAFF: Không được xóa, duyệt, hủy
"""

from models import Position


class PermissionDeniedError(Exception):
    pass


class Permission:
    
    @staticmethod
    def can_delete(user):
        return user.is_active and user.position == Position.MANAGER
    
    @staticmethod
    def can_approve(user):
        return user.is_active and user.position == Position.MANAGER
    
    @staticmethod
    def can_cancel(user):
        return user.is_active and user.position == Position.MANAGER
    
    @staticmethod
    def can_create(user):
        return user.is_active
    
    @staticmethod
    def can_update(user):
        return user.is_active
    
    @staticmethod
    def can_read(user):
        return user.is_active
    
    @staticmethod
    def check(user, action):
        actions = {
            'create': Permission.can_create,
            'read': Permission.can_read,
            'update': Permission.can_update,
            'delete': Permission.can_delete,
            'approve': Permission.can_approve,
            'cancel': Permission.can_cancel,
        }
        return actions.get(action, lambda u: False)(user)
    
    @staticmethod
    def require(user, action):
        if not Permission.check(user, action):
            raise PermissionDeniedError(f"Không có quyền '{action}'")