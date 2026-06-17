-- ============================================================
-- 古建筑应急管理保护构件级信息管理系统
-- MySQL 建表 SQL（与 Django models 完全一致）
-- 字符集：utf8mb4，引擎：InnoDB
-- Docker 环境：数据库由 docker-compose 自动创建，此文件仅建表
-- ============================================================

-- USE ancient_building_db;  (Docker 自动选库，无需此行)

-- ------------------------------------------------------------
-- 1. 用户表 user
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `user` (
    `id`          BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
    `username`    VARCHAR(64)  NOT NULL                COMMENT '用户名，唯一',
    `password`    VARCHAR(128) NOT NULL                COMMENT '哈希密码',
    `role`        VARCHAR(10)  NOT NULL DEFAULT 'user' COMMENT '角色：admin/user',
    `phone`       VARCHAR(20)      NULL                COMMENT '联系电话',
    `create_time` DATETIME(6)  NOT NULL                COMMENT '创建时间（自动写入）',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uq_user_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='系统用户表';

-- ------------------------------------------------------------
-- 2. 古建筑表 building
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `building` (
    `id`          BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
    `name`        VARCHAR(128) NOT NULL                COMMENT '建筑名称',
    `era`         VARCHAR(20)  NOT NULL                COMMENT '历史年代',
    `type`        VARCHAR(20)  NOT NULL                COMMENT '建筑类型',
    `address`     VARCHAR(256) NOT NULL                COMMENT '地址',
    `description` LONGTEXT         NULL                COMMENT '建筑描述',
    PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='古建筑基础信息表';

-- ------------------------------------------------------------
-- 3. 构件表 component（核心）
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `component` (
    `id`          BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
    `building_id` BIGINT       NOT NULL                COMMENT '所属建筑外键',
    `code`        VARCHAR(64)  NOT NULL                COMMENT '构件唯一编码',
    `name`        VARCHAR(128) NOT NULL                COMMENT '构件名称',
    `type`        VARCHAR(20)  NOT NULL                COMMENT '构件类型',
    `material`    VARCHAR(20)  NOT NULL                COMMENT '材质',
    `size_info`   LONGTEXT         NULL                COMMENT '尺寸信息（JSON字符串）',
    `coord_xyz`   VARCHAR(128)     NULL                COMMENT '空间坐标 x,y,z',
    `model_path`  VARCHAR(256)     NULL                COMMENT '三维模型文件路径',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uq_component_code` (`code`),
    CONSTRAINT `fk_component_building`
        FOREIGN KEY (`building_id`) REFERENCES `building` (`id`)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='古建筑构件信息表（核心表）';

-- ------------------------------------------------------------
-- 4. 病害记录表 disease
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `disease` (
    `id`           BIGINT      NOT NULL AUTO_INCREMENT COMMENT '主键',
    `component_id` BIGINT      NOT NULL                COMMENT '所属构件外键',
    `type`         VARCHAR(20) NOT NULL                COMMENT '病害类型',
    `severity`     VARCHAR(10) NOT NULL                COMMENT '严重程度',
    `photo`        VARCHAR(256)    NULL                COMMENT '病害照片路径',
    `check_date`   DATE        NOT NULL                COMMENT '检查日期',
    `detail`       LONGTEXT        NULL                COMMENT '病害详细描述',
    PRIMARY KEY (`id`),
    CONSTRAINT `fk_disease_component`
        FOREIGN KEY (`component_id`) REFERENCES `component` (`id`)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='构件病害记录表';

-- ------------------------------------------------------------
-- 5. 修缮记录表 repair
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `repair` (
    `id`           BIGINT      NOT NULL AUTO_INCREMENT COMMENT '主键',
    `component_id` BIGINT      NOT NULL                COMMENT '修缮构件外键',
    `disease_id`   BIGINT          NULL                COMMENT '关联病害外键（可为空）',
    `method`       VARCHAR(20) NOT NULL                COMMENT '修缮方式',
    `operator_id`  BIGINT          NULL                COMMENT '操作人外键（可为空）',
    `date`         DATE        NOT NULL                COMMENT '修缮日期',
    `remark`       LONGTEXT        NULL                COMMENT '备注',
    PRIMARY KEY (`id`),
    CONSTRAINT `fk_repair_component`
        FOREIGN KEY (`component_id`) REFERENCES `component` (`id`)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT `fk_repair_disease`
        FOREIGN KEY (`disease_id`) REFERENCES `disease` (`id`)
        ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT `fk_repair_operator`
        FOREIGN KEY (`operator_id`) REFERENCES `user` (`id`)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='构件修缮记录表';
