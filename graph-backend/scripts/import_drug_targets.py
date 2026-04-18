"""
从DrugBank CSV中提取药物-靶点关系并导入Neo4j
利用已有的17,430条药物数据，提取靶点信息创建蛋白质节点和TARGETS关系
"""

import csv
import os
from py2neo import Graph, Node, Relationship
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', '12345678')

print("=" * 80)
print("从DrugBank提取药物-靶点关系")
print("=" * 80)

# 连接Neo4j
try:
    graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    result = graph.run("RETURN 1 as test").data()
    print("✅ Neo4j 连接成功\n")
except Exception as e:
    print(f"❌ Neo4j 连接失败: {e}")
    exit(1)

# DrugBank CSV文件路径 - 使用绝对路径
csv_path = r"C:\Users\ling\Desktop\关系图2.0\medical-graph-main\graph-frontend\public\drug\drugbank_data.csv"

print(f"读取CSV文件: {csv_path}\n")

# 验证文件是否存在
if not os.path.exists(csv_path):
    print(f"❌ 错误: 文件不存在 - {csv_path}")
    exit(1)

# 统计变量
total_drugs = 0
drugs_with_targets = 0
total_targets = 0
created_proteins = 0
created_relationships = 0
skipped_count = 0


def parse_targets(targets_str):
    """解析targets字段（分号分隔的目标名称）"""
    if not targets_str or targets_str.strip() == '':
        return []
    
    # 按分号分割
    targets = [t.strip() for t in targets_str.split(';')]
    # 过滤空字符串
    targets = [t for t in targets if t]
    return targets


def parse_uniprot_ids(uniprot_str):
    """解析UniProt ID字段（分号分隔）"""
    if not uniprot_str or uniprot_str.strip() == '':
        return []
    
    ids = [id.strip() for id in uniprot_str.split(';')]
    ids = [id for id in ids if id]
    return ids


def create_or_get_protein(protein_name, uniprot_id=None):
    """创建或获取蛋白质节点"""
    global created_proteins
    
    # 先尝试查找现有节点
    existing = graph.nodes.match("Protein", name=protein_name).first()
    if existing:
        return existing
    
    # 创建新节点
    protein_node = Node("Protein", name=protein_name)
    if uniprot_id:
        protein_node['uniprot_id'] = uniprot_id
    
    graph.create(protein_node)
    created_proteins += 1
    return protein_node


def create_drug_target_relationship(drug_id, protein_node):
    """创建药物-靶点关系"""
    global created_relationships
    
    # 查找药物节点
    drug_node = graph.nodes.match("Drug", drugbank_id=drug_id).first()
    if not drug_node:
        return False
    
    # 检查关系是否已存在
    existing_rel = graph.match(
        nodes=(drug_node, protein_node), 
        r_type="TARGETS"
    ).first()
    
    if existing_rel:
        return False
    
    # 创建关系
    rel = Relationship(drug_node, "TARGETS", protein_node)
    graph.create(rel)
    created_relationships += 1
    return True


# 开始处理CSV
print("开始处理DrugBank数据...")
print("-" * 80)

with open(csv_path, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    
    for row_num, row in enumerate(reader, 1):
        drugbank_id = row.get('drugbank_id', '').strip()
        drug_name = row.get('name', '').strip()
        targets_str = row.get('targets', '').strip()
        uniprot_str = row.get('uniprot_ids', '').strip()
        
        total_drugs += 1
        
        # 跳过没有靶点信息的药物
        if not targets_str:
            continue
        
        drugs_with_targets += 1
        
        # 解析靶点和UniProt ID
        target_names = parse_targets(targets_str)
        uniprot_ids = parse_uniprot_ids(uniprot_str)
        
        # 为每个靶点创建蛋白质节点和关系
        for i, target_name in enumerate(target_names):
            # 获取对应的UniProt ID（如果有的话）
            uniprot_id = uniprot_ids[i] if i < len(uniprot_ids) else None
            
            # 创建或获取蛋白质节点
            protein_node = create_or_get_protein(target_name, uniprot_id)
            total_targets += 1
            
            # 创建药物-靶点关系
            create_drug_target_relationship(drugbank_id, protein_node)
        
        # 每处理100个药物显示进度
        if row_num % 100 == 0:
            print(f"  已处理 {row_num} 个药物，其中 {drugs_with_targets} 个有靶点信息")

print("\n" + "=" * 80)
print("数据处理完成！")
print("=" * 80)
print(f"\n统计信息:")
print(f"  - 总药物数量: {total_drugs}")
print(f"  - 有靶点信息的药物: {drugs_with_targets}")
print(f"  - 总靶点数: {total_targets}")
print(f"  - 新创建的蛋白质节点: {created_proteins}")
print(f"  - 新创建的TARGETS关系: {created_relationships}")
print(f"  - 跳过的药物: {skipped_count}")

# 验证结果
print("\n" + "=" * 80)
print("验证数据库状态")
print("=" * 80)

# 查询蛋白质节点总数
protein_count = graph.run("MATCH (p:Protein) RETURN count(p) as count").data()[0]['count']
print(f"\n数据库中蛋白质节点总数: {protein_count}")

# 查询TARGETS关系总数
targets_count = graph.run("MATCH ()-[r:TARGETS]->() RETURN count(r) as count").data()[0]['count']
print(f"数据库中TARGETS关系总数: {targets_count}")

# 查询一些示例
print("\n示例：前5个蛋白质节点及其关联药物:")
sample_query = """
MATCH (d:Drug)-[r:TARGETS]->(p:Protein)
RETURN d.name as drug, p.name as protein, p.uniprot_id as uniprot
LIMIT 5
"""
results = graph.run(sample_query).data()
for result in results:
    uniprot_info = f" (UniProt: {result['uniprot']})" if result['uniprot'] else ""
    print(f"  • {result['drug']} → {result['protein']}{uniprot_info}")

print("\n" + "=" * 80)
print("✅ 药物-靶点关系导入完成！")
print("=" * 80)
print("\n现在可以访问 /bio-graph 查看更丰富的生物医学知识图谱")
print("建议搜索关键词: EGFR, ALK, TP53, Cetuximab, Gefitinib")
