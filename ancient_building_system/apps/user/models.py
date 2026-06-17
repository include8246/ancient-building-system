"""
apps/user/models.py
用户管理模块 —— 存储系统登录账户信息
3NF 说明：每个字段都直接依赖主键 id，无传递依赖
"""

from django.db import models


class User(models.Model):
    """
    系统用户表
    角色分为管理员（admin）和普通用户（user），
    用于后续权限控制（管理员可审批修缮方案，普通用户只能录入信息）
    """

    ROLE_CHOICES = [
        ('admin', '管理员'),
        ('user', '普通用户'),
    ]

    # 主键：Django 默认自动生成 AUTO INCREMENT 整型主键 id
    username = models.CharField(
        max_length=64,
        unique=True,
        verbose_name='用户名',
        help_text='登录账号，全系统唯一'
    )
    password = models.CharField(
        max_length=128,
        verbose_name='密码',
        help_text='存储哈希后的密码，建议使用 make_password()'
    )
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='user',
        verbose_name='角色'
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name='联系电话'
    )
    create_time = models.DateTimeField(
        auto_now_add=True,
        verbose_name='创建时间'
    )

    class Meta:
        db_table = 'user'           # 对应 MySQL 表名
        verbose_name = '用户'
        verbose_name_plural = '用户'

    def __str__(self):
        return f'{self.username}（{self.get_role_display()}）'
