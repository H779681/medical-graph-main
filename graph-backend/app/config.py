import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    # Neo4j配置 - 从环境变量读取，提供默认值
    NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
    NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', '12345678')
    NEO4J_DATABASE = os.getenv('NEO4J_DATABASE', 'neo4j')
    NEO4J_BOLT_PORT = int(os.getenv('NEO4J_BOLT_PORT', '7687'))
    NEO4J_HTTP_PORT = int(os.getenv('NEO4J_HTTP_PORT', '7474'))
    NEO4J_URI = os.getenv('NEO4J_URI', f'bolt://localhost:{os.getenv("NEO4J_BOLT_PORT", "7687")}')
    
    # 实体类型配置 - 生物医学知识发现平台核心实体
    ENTITY_TYPES = {
        "Disease": "疾病",
        "Drug": "药物",
        "Gene": "基因",
        "Protein": "蛋白质",
        "Target": "靶点"
    }
    
    # 关系类型配置 - 生物医学核心关系
    RELATION_TYPES = {
        "ENCODES": "编码",
        "TARGETS": "靶向",
        "TREATS": "治疗",
        "CAUSES": "导致",
        "ASSOCIATED_WITH": "相关",
        "INTERACTS_WITH": "相互作用",
        "PARTICIPATES_IN": "参与",
        "BIOMARKER_OF": "生物标记物"
    }
    
    # 数据处理配置
    DATA_DIR = "data"
    RAW_DATA_DIR = "data/raw"
    PROCESSED_DATA_DIR = "data/processed"
    
    # 模型配置
    MODEL_PATH = "app/models/bert_bilstm_crf"
    
    # Flask配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'