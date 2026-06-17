"""
apps/building/models.py
古建筑基础信息模块
3NF 说明：所有字段（名称、年代、类型、地址、描述）均直接依赖主键，
无部分依赖或传递依赖
"""

from django.db import models


class Building(models.Model):
    """
    古建筑信息表
    记录建筑整体概况，是构件（Component）的父实体。
    一栋建筑可以包含多个构件（一对多关系）。
    """

    ERA_CHOICES = [
        ('先秦', '先秦'),
        ('汉', '汉'),
        ('唐', '唐'),
        ('宋', '宋'),
        ('元', '元'),
        ('明', '明'),
        ('清', '清'),
        ('近现代', '近现代'),
        ('其他', '其他'),
    ]

    TYPE_CHOICES = [
        ('宫殿', '宫殿'),
        ('庙宇', '庙宇'),
        ('园林', '园林'),
        ('民居', '民居'),
        ('城楼', '城楼'),
        ('塔', '塔'),
        ('桥', '桥'),
        ('其他', '其他'),
    ]

    name = models.CharField(
        max_length=128,
        verbose_name='建筑名称'
    )
    era = models.CharField(
        max_length=20,
        choices=ERA_CHOICES,
        verbose_name='历史年代'
    )
    type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        verbose_name='建筑类型'
    )
    address = models.CharField(
        max_length=256,
        verbose_name='地址'
    )
    description = models.TextField(
        blank=True,
        null=True,
        verbose_name='建筑描述',
        help_text='可填写历史背景、保护等级、建筑特色等'
    )

    class Meta:
        db_table = 'building'
        verbose_name = '古建筑'
        verbose_name_plural = '古建筑'

    def __str__(self):
        return f'{self.name}（{self.era}·{self.type}）'
