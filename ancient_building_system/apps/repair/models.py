"""
apps/repair/models.py
修缮记录模块
3NF 说明：
  - 每条修缮记录唯一依赖主键 id
  - component / disease / operator 均以外键引用，不冗余存储其他表的属性
  - disease 可为空（NULL），支持预防性修缮（无对应病害记录）的场景
  - 操作人信息来自 User 外键，不在本表冗余存储用户名等
"""

from django.db import models
from apps.component.models import Component
from apps.disease.models import Disease
from apps.user.models import User


class Repair(models.Model):
    """
    构件修缮记录表
    记录对某一构件进行修缮施工的全过程信息。
    - 可关联触发此次修缮的病害记录（可选）
    - 可追溯执行修缮的操作人

    外键策略：
      component → CASCADE：构件删除 → 修缮记录级联删除
      disease   → SET_NULL：病害记录删除 → 修缮记录中 disease 字段置 NULL（保留修缮历史）
      operator  → SET_NULL：用户删除 → 修缮记录中 operator 字段置 NULL（保留施工历史）
    """

    METHOD_CHOICES = [
        ('加固', '加固'),
        ('替换', '替换'),
        ('填补', '填补'),
        ('清洁', '清洁'),
        ('防腐处理', '防腐处理'),
        ('防虫处理', '防虫处理'),
        ('防水处理', '防水处理'),
        ('彩绘修复', '彩绘修复'),
        ('整体翻修', '整体翻修'),
        ('其他', '其他'),
    ]

    # 外键：修缮对象（必填）
    component = models.ForeignKey(
        Component,
        on_delete=models.CASCADE,       # 构件删除 → 修缮记录级联删除
        related_name='repairs',
        verbose_name='修缮构件'
    )
    # 外键：关联病害（可选，允许为 NULL，支持预防性修缮）
    disease = models.ForeignKey(
        Disease,
        on_delete=models.SET_NULL,      # 病害记录删除 → 此字段置 NULL，不影响修缮历史
        related_name='repairs',
        blank=True,
        null=True,
        verbose_name='关联病害',
        help_text='若此次修缮针对特定病害，关联对应病害记录；预防性修缮可留空'
    )
    method = models.CharField(
        max_length=20,
        choices=METHOD_CHOICES,
        verbose_name='修缮方式'
    )
    # 外键：施工操作人（可选，用户注销后记录仍保留）
    operator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,      # 用户删除 → 此字段置 NULL，不影响历史记录
        related_name='repairs',
        blank=True,
        null=True,
        verbose_name='操作人'
    )
    date = models.DateField(
        verbose_name='修缮日期'
    )
    remark = models.TextField(
        blank=True,
        null=True,
        verbose_name='备注',
        help_text='记录修缮材料、工艺要求、验收情况等补充信息'
    )

    class Meta:
        db_table = 'repair'
        verbose_name = '修缮记录'
        verbose_name_plural = '修缮记录'
        ordering = ['-date']            # 默认按修缮日期倒序排列

    def __str__(self):
        operator_name = self.operator.username if self.operator else '未知'
        return f'{self.component.name} - {self.method}（{self.date}，{operator_name}）'
