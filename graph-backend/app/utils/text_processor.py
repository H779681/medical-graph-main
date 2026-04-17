import jieba
import re
import traceback
import logging
from app.config import Config
from app.services.neo4j_service import Neo4jService

# 设置日志记录
logger = logging.getLogger(__name__)

class TextProcessor:
    def __init__(self):
        self.entity_types = Config.ENTITY_TYPES
        self.relation_types = Config.RELATION_TYPES
        self.neo4j_service = Neo4jService()
        self._init_jieba()

    def _init_jieba(self):
        """初始化结巴分词"""
        try:
            # 从Neo4j中获取所有实体名称并添加到结巴分词词典
            for entity_type in self.entity_types.keys():
                try:
                    entities = self.neo4j_service.get_entities_by_type(entity_type)
                    logger.info(f"获取到 {len(entities)} 个 {entity_type} 类型的实体")

                    for entity in entities:
                        if 'name' in entity:
                            entity_name = entity['name']
                            jieba.add_word(entity_name)
                            logger.debug(f"添加到结巴词典: {entity_name} ({entity_type})")
                except Exception as e:
                    logger.error(f"获取 {entity_type} 类型实体时出错: {str(e)}")
                    continue

            logger.info("结巴分词词典初始化完成")
        except Exception as e:
            logger.error(f"初始化结巴分词词典时出错: {str(e)}")
            logger.error(f"错误详情: {traceback.format_exc()}")

    def extract_entities(self, text):
        """从文本中提取实体"""
        entities = []

        try:
            logger.info(f"开始从文本中提取实体: {text[:50]}...")

            # 使用结巴分词进行分词
            words = jieba.lcut(text)
            logger.debug(f"分词结果: {words}")

            # 获取所有可能的实体组合（2-4个字）
            possible_entities = []
            for length in [2, 3, 4]:  # 尝试2-4个字的实体
                for i in range(len(words) - length + 1):
                    entity = ''.join(words[i:i+length]).strip()
                    if len(entity) >= 2:
                        possible_entities.append(entity)
                        logger.debug(f"添加可能实体: {entity} (长度: {length})")

            # 添加单字词（作为备选）
            for word in words:
                if len(word.strip()) >= 2:  # 过滤掉单字词
                    possible_entities.append(word.strip())
                    logger.debug(f"添加可能实体: {word} (单字词)")

            # 去重
            possible_entities = list(set(possible_entities))
            logger.debug(f"所有可能实体: {possible_entities}")

            # 在Neo4j中查找实体
            for entity_name in possible_entities:
                try:
                    logger.debug(f"查找实体: {entity_name}")
                    for entity_type in self.entity_types.keys():
                        entity_info = self.neo4j_service.get_entity_info(entity_name, entity_type)
                        if entity_info:
                            entities.append({
                                'name': entity_name,
                                'type': entity_type,
                                'info': entity_info
                            })
                            logger.info(f"找到实体: {entity_name} ({entity_type})")
                            break  # 找到一个匹配就停止继续查找
                except Exception as e:
                    logger.error(f"处理实体时出错: {entity_name}, 错误: {str(e)}")
                    continue

            logger.info(f"总共提取到 {len(entities)} 个实体: {[e['name'] for e in entities]}")
            return entities

        except Exception as e:
            logger.error(f"实体提取过程中发生错误: {str(e)}")
            logger.error(f"错误详情: {traceback.format_exc()}")
            return entities

    def extract_relations(self, text):
        """从文本中提取关系"""
        relations = []
        # 用于去重的关系集合，使用(source_name, relation_type, target_name)作为唯一标识
        unique_relations = set()

        try:
            logger.info(f"开始从文本中提取关系: {text[:50]}...")

            # 首先提取文本中的实体
            entities = self.extract_entities(text)
            logger.info(f"提取到 {len(entities)} 个实体: {[e['name'] for e in entities]}")

            if len(entities) < 2:
                logger.info("文本中实体数量不足，无法提取关系")
                return relations

            # 创建实体名称到实体信息的映射，便于查找
            entity_map = {entity['name']: entity for entity in entities}
            logger.info(f"创建实体映射，包含 {len(entity_map)} 个实体")

            # 对每个实体，查找它在知识图谱中的所有关系
            for entity in entities:
                entity_name = entity['name']
                logger.debug(f"处理实体: {entity_name}")

                # 查找该实体的所有出边关系
                query = """
                MATCH (source {name: $entity_name})-[r]->(target)
                RETURN source, r, target
                """
                try:
                    result = self.neo4j_service.graph.run(
                        query,
                        entity_name=entity_name
                    ).data()

                    # 处理每个关系
                    for rel in result:
                        try:
                            target_name = rel['target']['name']
                            logger.debug(f"找到关系: {entity_name} -> {target_name}")

                            # 检查目标实体是否在文本中提取的实体列表中
                            if target_name in entity_map:
                                target_entity = entity_map[target_name]

                                # 确保关系类型是小写形式，与前端配置一致
                                try:
                                    # 尝试获取关系类型
                                    if hasattr(rel['r'], 'type') and callable(rel['r'].type):
                                        # 如果type是函数，尝试调用它获取关系类型
                                        try:
                                            # 尝试不带参数调用
                                            relation_type = rel['r'].type().lower()
                                        except:
                                            # 如果失败，尝试带参数调用
                                            try:
                                                relation_type = rel['r'].type('name').lower()
                                            except:
                                                # 如果还是失败，尝试从字符串中提取关系类型
                                                rel_str = str(rel['r'])
                                                # 使用正则表达式提取关系类型
                                                import re
                                                match = re.search(r'\[:([^\s]+)', rel_str)
                                                if match:
                                                    relation_type = match.group(1).lower()
                                                else:
                                                    relation_type = "unknown"
                                    else:
                                        # 如果type是属性，直接获取
                                        relation_type = str(rel['r'].type).lower()

                                    # 检查是否是我们支持的关系类型
                                    if relation_type not in self.relation_types:
                                        logger.warning(f"不支持的关系类型: {relation_type}")
                                        relation_type = "unknown"
                                except Exception as e:
                                    logger.warning(f"无法获取关系类型: {str(e)}")
                                    relation_type = "unknown"

                                # 创建关系唯一标识
                                relation_key = (entity_name, relation_type, target_name)
                                
                                # 检查关系是否已存在
                                if relation_key not in unique_relations:
                                    # 添加关系
                                    relation = {
                                        'source': {
                                            'name': entity_name,
                                            'type': entity['type'],
                                            'info': entity['info']
                                        },
                                        'target': {
                                            'name': target_name,
                                            'type': target_entity['type'],
                                            'info': target_entity['info']
                                        },
                                        'type': relation_type,
                                        'properties': dict(rel['r'])
                                    }
                                    relations.append(relation)
                                    unique_relations.add(relation_key)
                                    logger.debug(f"添加关系: {entity_name} -[{relation_type}]-> {target_name}")
                                else:
                                    logger.debug(f"关系已存在，跳过: {entity_name} -[{relation_type}]-> {target_name}")
                        except Exception as e:
                            logger.error(f"处理关系时出错: {str(e)}")
                            continue
                except Exception as e:
                    logger.error(f"查询实体关系时出错: {entity_name}, 错误: {str(e)}")
                    continue

            logger.info(f"总共提取到 {len(relations)} 个关系")
            return relations

        except Exception as e:
            logger.error(f"关系抽取过程中发生错误: {str(e)}")
            logger.error(f"错误详情: {traceback.format_exc()}")
            return relations

    def _is_entity(self, word):
        """判断一个词是否是实体"""
        for entity_type in self.entity_types.keys():
            entity_info = self.neo4j_service.get_entity_info(word, entity_type)
            if entity_info:
                return True
        return False

    def _get_entity_type(self, word):
        """获取实体的类型"""
        for entity_type in self.entity_types.keys():
            entity_info = self.neo4j_service.get_entity_info(word, entity_type)
            if entity_info:
                return entity_type
        return None

    def _extract_relation_pattern(self, text):
        """使用规则模式提取关系"""
        # 这里需要实现基于规则的关系抽取逻辑
        pass

    def _extract_relation_ml(self, text):
        """使用机器学习模型提取关系"""
        # 这里需要实现基于机器学习的关系抽取逻辑
        pass