"""
apps/disease/models.py
病害记录模块
3NF 说明：
  - 每条病害记录唯一依赖主键 id
  - 构件信息存储于 component 外键，不在本表冗余存储建筑名等信息
  - 检查日期、病害类型、严重程度等均直接描述该次病害事件，无传递依赖
"""

from django.db import models
from apps.component.models import Component


class Disease(models.Model):
    """
    构件病害记录表
    记录针对某一构件某次检查发现的病害情况。
    一个构件可以有多条病害记录（一对多）。

    外键策略：
      component → CASCADE：构件删除后，其所有病害记录同步删除
    """

    TYPE_CHOICES = [
        ('开裂', '开裂'),
        ('腐朽', '腐朽'),
        ('虫蛀', '虫蛀'),
        ('变形', '变形'),
        ('风化', '风化'),
        ('脱落', '脱落'),
        ('渗水', '渗水'),
        ('污染', '污染'),
        ('缺失', '缺失'),
        ('其他', '其他'),
    ]

    SEVERITY_CHOICES = [
        ('轻微', '轻微'),
        ('一般', '一般'),
        ('严重', '严重'),
        ('危急', '危急'),
    ]

    # 外键：所属构件
    component = models.ForeignKey(
        Component,
        on_delete=models.CASCADE,       # 构件删除 → 病害记录级联删除
        related_name='diseases',
        verbose_name='所属构件'
    )
    type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        verbose_name='病害类型'
    )
    severity = models.CharField(
        max_length=10,
        choices=SEVERITY_CHOICES,
        verbose_name='严重程度'
    )
    photo = models.CharField(
        max_length=256,
        blank=True,
        null=True,
        verbose_name='病害照片路径',
        help_text='存储上传图片的相对路径，如 uploads/diseases/2024/xxx.jpg'
    )
    check_date = models.DateField(
        verbose_name='检查日期'
    )
    detail = models.TextField(
        blank=True,
        null=True,
        verbose_name='病害详细描述',
        help_text='填写病害部位、范围、成因分析等详细信息'
    )

    class Meta:
        db_table = 'disease'
        verbose_name = '病害记录'
        verbose_name_plural = '病害记录'
        ordering = ['-check_date']      # 默认按检查日期倒序排列

    def __str__(self):
        return f'{self.component.name} - {self.type}（{self.severity}）{self.check_date}'
