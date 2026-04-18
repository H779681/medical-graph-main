"""
快速补充之前因网络问题失败的单个基因
"""

from py2neo import Graph, Node, Relationship
from dotenv import load_dotenv
import os

load_dotenv()

NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', '12345678')

graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

# ABL1基因信息（手动补充）
gene_data = {
    'symbol': 'ABL1',
    'gene_id': '25',
    'full_name': 'ABL proto-oncogene 1, non-receptor tyrosine kinase',
    'chromosome': '9'
}

# 创建基因节点
gene_node = Node("Gene", **gene_data, organism='Homo sapiens')
graph.create(gene_node)
print(f"✓ 创建基因节点: {gene_data['symbol']}")

# ABL1编码的蛋白质
protein_data = {
    'name': 'Tyrosine-protein kinase ABL1',
    'uniprot_id': 'P00519'
}

# 查找或创建蛋白质节点
existing_protein = graph.nodes.match("Protein", uniprot_id=protein_data['uniprot_id']).first()
if existing_protein:
    protein_node = existing_protein
else:
    protein_node = Node("Protein", **protein_data)
    graph.create(protein_node)
    print(f"✓ 创建蛋白质节点: {protein_data['name']}")

# 创建ENCODES关系
rel = Relationship(gene_node, "ENCODES", protein_node)
graph.create(rel)
print(f"✓ 创建关系: ABL1 → ENCODES → {protein_data['name']}")

print("\n✅ ABL1基因补充完成！")
