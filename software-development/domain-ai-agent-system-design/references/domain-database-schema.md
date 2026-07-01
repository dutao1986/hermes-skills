# Domain AI Agent Database Schema Reference

> Canonical table patterns for domain-specific AI agent systems. Based on the 康养 (healthcare/elderly care) agent design.

## Core Entity Table

Stores the primary domain entities (patients, users, subjects, cases).

```sql
CREATE TABLE entity_profile (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    name VARCHAR(100) NOT NULL COMMENT '姓名/名称',
    age INT COMMENT '年龄',
    gender ENUM('male','female') COMMENT '性别',
    conditions TEXT COMMENT '疾病列表，JSON格式 ["糖尿病","高血压"]',
    medications TEXT COMMENT '当前用药，JSON格式 [{"name":"二甲双胍","dose":"500mg"}]',
    additional_info TEXT COMMENT '其他信息，JSON格式',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='核心实体表';
```

## Domain Record Table

Stores the condition/symptom/issue records for each entity. One entity can have multiple records across time.

```sql
CREATE TABLE domain_record (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    entity_id INT NOT NULL COMMENT '关联实体ID',
    condition_name VARCHAR(100) NOT NULL COMMENT '疾病/状况名称',
    description TEXT NOT NULL COMMENT '用户描述/症状描述',
    severity ENUM('mild','moderate','severe') DEFAULT 'moderate' COMMENT '严重程度',
    duration VARCHAR(100) COMMENT '持续时间描述',
    status ENUM('active','resolved','archived') DEFAULT 'active' COMMENT '状态',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (entity_id) REFERENCES entity_profile(id) ON DELETE CASCADE,
    INDEX idx_entity (entity_id),
    INDEX idx_condition (condition_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='领域记录表';
```

## Recommendation Table

Stores the AI-generated recommendations/results.

```sql
CREATE TABLE recommendation (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    record_id INT NOT NULL COMMENT '关联领域记录ID',
    summary TEXT COMMENT '综合评估摘要',
    non_drug_approach TEXT COMMENT '非药物方案，JSON格式',
    drug_reference TEXT COMMENT '药物参考，JSON格式',
    lifestyle_advice TEXT COMMENT '生活建议',
    precautions TEXT COMMENT '注意事项',
    disclaimer VARCHAR(500) DEFAULT '本建议仅供参考，请咨询专业医师' COMMENT '免责声明',
    llm_model VARCHAR(50) COMMENT '使用的LLM模型',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES domain_record(id) ON DELETE CASCADE,
    INDEX idx_record (record_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='推荐方案表';
```

## Demo Case Table

Pre-built demo scenarios for instant system demonstration.

```sql
CREATE TABLE demo_case (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    title VARCHAR(200) NOT NULL COMMENT '案例标题',
    description TEXT COMMENT '案例简介',
    input_data TEXT NOT NULL COMMENT '输入数据，JSON格式 {"condition":"糖尿病","description":"..."}',
    expected_output_prefix TEXT COMMENT '预期输出的开头部分，用于快速验证',
    sort_order INT DEFAULT 0 COMMENT '排序',
    category VARCHAR(50) COMMENT '分类标签',
    is_active TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_sort (sort_order),
    INDEX idx_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='演示案例表';
```

## Demo Case Seed Data Pattern

Insert 5-10 representative cases that cover the domain's diversity:

```sql
INSERT INTO demo_case (title, description, input_data, sort_order, category) VALUES
(
    '2型糖尿病 + 入睡困难',
    '68岁女性，糖尿病史10年，近期入睡困难，夜间易醒',
    '{"condition":"2型糖尿病","description":"入睡困难，夜间易醒（每晚醒3-4次），总睡眠不足5小时","age":68}',
    1,
    '常见组合'
),
(
    '高血压 + 早醒',
    '72岁男性，高血压20年，凌晨3-4点早醒无法再入睡',
    '{"condition":"高血压","description":"早醒，凌晨3-4点醒后无法再入睡，白天头晕乏力","age":72}',
    2,
    '常见组合'
),
(
    '冠心病 + 入睡心慌',
    '75岁女性，冠心病支架术后，躺下睡觉心慌，难以入睡',
    '{"condition":"冠心病","description":"入睡困难，躺下后心慌不适，需半卧位才能入睡","age":75}',
    3,
    '常见组合'
);
```

## Typical Query Patterns

### Look up a patient and their latest record

```sql
SELECT e.*, dr.condition_name, dr.description, dr.severity
FROM entity_profile e
LEFT JOIN domain_record dr ON dr.entity_id = e.id
WHERE e.id = ? AND dr.status = 'active'
ORDER BY dr.created_at DESC
LIMIT 5;
```

### Get full consultation history for a condition

```sql
SELECT r.*, dr.condition_name, dr.description
FROM recommendation r
JOIN domain_record dr ON r.record_id = dr.id
WHERE dr.entity_id = ?
ORDER BY r.created_at DESC;
```

### List demo cases by category

```sql
SELECT id, title, description, input_data
FROM demo_case
WHERE is_active = 1 AND category = ?
ORDER BY sort_order;
```

## Notes

- All tables use `utf8mb4` charset for full Unicode/Chinese support
- Use `TEXT` for JSON fields (MySQL 8 has JSON type but TEXT is more portable)
- Index on `created_at` for time-ordered queries
- Cascade delete for referential integrity when cleaning test data
