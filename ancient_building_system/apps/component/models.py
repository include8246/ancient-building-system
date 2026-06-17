"""
apps/component/models.py
构件核心信息模块 —— 系统的核心实体
3NF 说明：
  - 每个字段均直接依赖主键 id
  - code 是业务唯一编码，与主键 id 并列但不产生传递依赖
  - 坐标、尺寸等几何信息以 JSON 字符串或文本存储，避免引入额外冗余属性
"""

from django.db import models
from apps.building.models import Building


class Component(models.Model):
    """
    古建筑构件信息表（核心表）
    每个构件归属于唯一一栋建筑（多对一）。
    一个构件可以有多条病害记录，也可以有多条修缮记录。

    外键策略：
      building → CASCADE：建筑删除后，其所有构件同步删除（级联）
    """

    TYPE_CHOICES = [
        ('柱', '柱'),
        ('梁', '梁'),
        ('斗拱', '斗拱'),
        ('檩', '檩'),
        ('椽', '椽'),
        ('枋', '枋'),
        ('墙体', '墙体'),
        ('门窗', '门窗'),
        ('台基', '台基'),
        ('屋面', '屋面'),
        ('其他', '其他'),
    ]

    MATERIAL_CHOICES = [
        ('木', '木'),
        ('石', '石'),
        ('砖', '砖'),
        ('琉璃', '琉璃'),
        ('铜', '铜'),
        ('铁', '铁'),
        ('混合', '混合'),
        ('其他', '其他'),
    ]

    # 外键：所属建筑
    building = models.ForeignKey(
        Building,
        on_delete=models.CASCADE,       # 建筑删除 → 构件级联删除
        related_name='components',
        verbose_name='所属建筑'
    )
    code = models.CharField(
        max_length=64,
        unique=True,
        verbose_name='构件编码',
        help_text='全系统唯一业务编码，如 BJ-001-ZHU-01'
    )
    name = models.CharField(
        max_length=128,
        verbose_name='构件名称',
        help_text='如：东侧第三根檐柱'
    )
    type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        verbose_name='构件类型'
    )
    material = models.CharField(
        max_length=20,
        choices=MATERIAL_CHOICES,
        verbose_name='材质'
    )
    size_info = models.TextField(
        blank=True,
        null=True,
        verbose_name='尺寸信息',
        help_text='存储 JSON 字符串，如 {"height": 3.2, "diameter": 0.4, "unit": "m"}'
    )
    coord_xyz = models.CharField(
        max_length=128,
        blank=True,
        null=True,
        verbose_name='空间坐标 XYZ',
        help_text='格式：x,y,z，单位米，基于建筑局部坐标系'
    )
    model_path = models.CharField(
        max_length=256,
        blank=True,
        null=True,
        verbose_name='三维模型路径',
        help_text='存储 .obj/.glb 等模型文件的相对路径或 URL'
    )

    class Meta:
        db_table = 'component'
        verbose_name = '构件'
        verbose_name_plural = '构件'

    def __str__(self):
        return f'[{self.code}] {self.name}（{self.building.name}）'
