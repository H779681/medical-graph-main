class Config:
    # Neo4j配置
    NEO4J_USER = "neo4j"
    NEO4J_PASSWORD = "12345678"
    NEO4J_DATABASE = "neo4j"
    NEO4J_BOLT_PORT = 7687
    NEO4J_HTTP_PORT = 7474
    
    # 实体类型配置
    ENTITY_TYPES = {
        "Disease": "疾病",
        "Symptom": "症状",
        "Drug": "药物",
        "Food": "食物",
        "Check": "检查",
        "Department": "科室"
    }
    
    # 关系类型配置
    RELATION_TYPES = {
        "has_symptom": "有症状",
        "acompany_with": "并发症",
        "belongs_to": "属于",
        "common_drug": "常用药",
        "recommand_drug": "推荐用药",
        "recommand_eat": "推荐食用",
        "need_check": "需要检查",
        "no_eat": "忌食",
        "do_eat": "宜食"
    }
    
    # 数据处理配置
    DATA_DIR = "data"
    RAW_DATA_DIR = "data/raw"
    PROCESSED_DATA_DIR = "data/processed"
    
    # 模型配置
    MODEL_PATH = "app/models/bert_bilstm_crf"