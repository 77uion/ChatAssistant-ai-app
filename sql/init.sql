-- ============================================================
-- AI Chat Assistant - 数据库初始化脚本
-- 使用方式: mysql -u root -p < init.sql
-- ============================================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS ai_chat_assistant
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE ai_chat_assistant;

-- ============================================================
-- 1. 用户表 (users)
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '用户主键ID',
    username    VARCHAR(64)  NOT NULL UNIQUE COMMENT '用户名',
    password    VARCHAR(256) NOT NULL COMMENT '密码（预留，后续扩展登录功能）',
    avatar      VARCHAR(512) DEFAULT NULL COMMENT '头像URL',
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
    updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ============================================================
-- 2. 会话表 (sessions)
-- ============================================================
CREATE TABLE IF NOT EXISTS sessions (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '会话主键ID',
    user_id     BIGINT       NOT NULL COMMENT '所属用户ID',
    title       VARCHAR(255) NOT NULL DEFAULT '新对话' COMMENT '会话标题',
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后活跃时间',
    INDEX idx_user_id (user_id),
    INDEX idx_updated_at (updated_at),
    CONSTRAINT fk_sessions_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='会话表';

-- ============================================================
-- 3. 消息表 (messages)
-- ============================================================
CREATE TABLE IF NOT EXISTS messages (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '消息主键ID',
    session_id  BIGINT       NOT NULL COMMENT '所属会话ID',
    role        VARCHAR(16)  NOT NULL COMMENT '角色: user / assistant',
    content     TEXT         NOT NULL COMMENT '消息内容',
    token_count INT          DEFAULT 0 COMMENT 'Token数量（估算）',
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '发送时间',
    INDEX idx_session_id (session_id),
    INDEX idx_created_at (created_at),
    CONSTRAINT fk_messages_session FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='消息记录表';

-- ============================================================
-- 插入默认游客用户
-- ============================================================
INSERT INTO users (username, password) VALUES ('guest', '')
ON DUPLICATE KEY UPDATE username = 'guest';
