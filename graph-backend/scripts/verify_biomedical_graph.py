"""
综合验证生物医学知识图谱数据完整性
展示完整的Drug-Protein-Gene关系网络统计
"""

from py2neo import Graph
from dotenv import load_dotenv
import os

load_dotenv()

NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', '12345678')

graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

print("=" * 80)
print("生物医学知识图谱 - 数据完整性验证")
print("=" * 80)

# 1. 节点统计
print("\n📊 节点统计:")
print("-" * 80)

node_query = """
MATCH (n)
RETURN labels(n)[0] as type, count(n) as count
ORDER BY count DESC
"""
nodes = graph.run(node_query).data()

total_nodes = 0
for node in nodes:
    print(f"  {node['type']:20s}: {node['count']:>8,} 个")
    total_nodes += node['count']

print(f"\n  {'总计':20s}: {total_nodes:>8,} 个")

# 2. 关系统计
print("\n🔗 关系统计:")
print("-" * 80)

rel_query = """
MATCH ()-[r]->()
RETURN type(r) as rel_type, count(r) as count
ORDER BY count DESC
"""
rels = graph.run(rel_query).data()

total_rels = 0
for rel in rels:
    print(f"  {rel['rel_type']:20s}: {rel['count']:>8,} 条")
    total_rels += rel['count']

print(f"\n  {'总计':20s}: {total_rels:>8,} 条")

# 3. 核心生物医学关系统计
print("\n🧬 核心生物医学关系详解:")
print("-" * 80)

# TARGETS关系示例
targets_sample = graph.run("""
MATCH (d:Drug)-[r:TARGETS]->(p:Protein)
RETURN d.name as drug, p.name as protein, p.uniprot_id as uniprot
LIMIT 5
""").data()

print("\n  TARGETS (药物→蛋白质) 示例:")
for item in targets_sample:
    print(f"    • {item['drug'][:30]:30s} → {item['protein'][:40]}")
    if item['uniprot']:
        print(f"      UniProt ID: {item['uniprot']}")

# ENCODES关系示例
encodes_sample = graph.run("""
MATCH (g:Gene)-[r:ENCODES]->(p:Protein)
RETURN g.name as gene, g.full_name as gene_full, p.name as protein, p.uniprot_id as uniprot
LIMIT 5
""").data()

print("\n  ENCODES (基因→蛋白质) 示例:")
for item in encodes_sample:
    gene_name = item['gene'] if item['gene'] else 'Unknown'
    gene_full = item['gene_full'] if item['gene_full'] else 'N/A'
    protein_name = item['protein'] if item['protein'] else 'Unknown'
    uniprot_id = item['uniprot'] if item['uniprot'] else 'N/A'
    
    print(f"    • {gene_name:10s} ({gene_full[:40]}...)")
    print(f"      → {protein_name}")
    print(f"        UniProt: {uniprot_id}")

# 4. 完整的多层关系路径
print("\n🌐 完整的多层关系路径示例:")
print("-" * 80)

path_examples = [
    ("EGFR", "Epidermal growth factor receptor"),
    ("TP53", "Cellular tumor antigen p53"),
    ("BRCA1", "Breast cancer type 1 susceptibility protein"),
]

for gene_name, protein_name in path_examples:
    print(f"\n  【{gene_name} 相关网络】")
    
    # 查找完整的 Drug → Protein ← Gene 路径
    query = f"""
    MATCH (d:Drug)-[:TARGETS]->(p:Protein)<-[:ENCODES]-(g:Gene {{name: '{gene_name}'}})
    RETURN d.name as drug, d.drugbank_id as drug_id, 
           p.name as protein, p.uniprot_id as uniprot,
           g.full_name as gene_full
    LIMIT 3
    """
    
    results = graph.run(query).data()
    
    if results:
        for i, result in enumerate(results, 1):
            print(f"    路径 {i}:")
            print(f"      💊 {result['drug']} ({result['drug_id']})")
            print(f"        ↓ TARGETS")
            print(f"      🧬 {result['protein']} (UniProt: {result['uniprot']})")
            print(f"        ↑ ENCODES")
            print(f"      🔬 {gene_name} ({result['gene_full'][:50]}...)")
    else:
        print(f"    (暂无完整的三层路径)")

# 5. 热门靶点统计
print("\n🎯 热门靶点蛋白（被最多药物靶向）:")
print("-" * 80)

hot_targets = graph.run("""
MATCH (d:Drug)-[:TARGETS]->(p:Protein)
WITH p, count(d) as drug_count
WHERE drug_count >= 5
RETURN p.name as protein, p.uniprot_id as uniprot, drug_count
ORDER BY drug_count DESC
LIMIT 10
""").data()

for i, target in enumerate(hot_targets, 1):
    bar = "█" * min(target['drug_count'], 50)
    print(f"  {i:2d}. {target['protein'][:40]:40s} {bar} ({target['drug_count']}个药物)")
    if target['uniprot']:
        print(f"      UniProt: {target['uniprot']}")

# 6. 多靶点药物统计
print("\n💊 多靶点药物（靶向多个蛋白质）:")
print("-" * 80)

multi_target_drugs = graph.run("""
MATCH (d:Drug)-[:TARGETS]->(p:Protein)
WITH d, count(p) as target_count
WHERE target_count >= 3
RETURN d.name as drug, d.drugbank_id as drug_id, target_count
ORDER BY target_count DESC
LIMIT 10
""").data()

for i, drug in enumerate(multi_target_drugs, 1):
    bar = "●" * min(drug['target_count'], 30)
    print(f"  {i:2d}. {drug['drug'][:40]:40s} {bar} ({drug['target_count']}个靶点)")

# 7. 基因编码的蛋白质数量分布
print("\n🧬 基因编码蛋白质数量分布:")
print("-" * 80)

gene_protein_dist = graph.run("""
MATCH (g:Gene)-[:ENCODES]->(p:Protein)
WITH g, count(p) as protein_count
RETURN protein_count, count(g) as gene_count
ORDER BY protein_count
""").data()

for dist in gene_protein_dist:
    genes_word = "个基因" if dist['gene_count'] > 1 else "个基因"
    proteins_word = "个蛋白质" if dist['protein_count'] > 1 else "个蛋白质"
    print(f"  • 编码 {dist['protein_count']:2d} {proteins_word:6s}: {dist['gene_count']:3d} {genes_word}")

# 8. 数据质量检查
print("\n✅ 数据质量检查:")
print("-" * 80)

# 检查孤立节点
orphan_genes = graph.run("MATCH (g:Gene) WHERE NOT (g)--() RETURN count(g)").data()[0]['count(g)']
orphan_proteins = graph.run("MATCH (p:Protein) WHERE NOT (p)--() RETURN count(p)").data()[0]['count(p)']

print(f"  • 孤立基因节点: {orphan_genes} 个", "✓" if orphan_genes == 0 else "⚠")
print(f"  • 孤立蛋白质节点: {orphan_proteins} 个", "✓" if orphan_proteins < 100 else "⚠")

# 检查UniProt ID覆盖率
proteins_with_uniprot = graph.run("MATCH (p:Protein) WHERE p.uniprot_id IS NOT NULL RETURN count(p)").data()[0]['count(p)']
total_proteins = graph.run("MATCH (p:Protein) RETURN count(p)").data()[0]['count(p)']
uniprot_coverage = (proteins_with_uniprot / total_proteins * 100) if total_proteins > 0 else 0

print(f"  • 蛋白质UniProt ID覆盖率: {uniprot_coverage:.1f}% ({proteins_with_uniprot}/{total_proteins})", 
      "✓" if uniprot_coverage > 90 else "⚠")

# 检查基因GeneID覆盖率
genes_with_id = graph.run("MATCH (g:Gene) WHERE g.gene_id IS NOT NULL RETURN count(g)").data()[0]['count(g)']
total_genes = graph.run("MATCH (g:Gene) RETURN count(g)").data()[0]['count(g)']
geneid_coverage = (genes_with_id / total_genes * 100) if total_genes > 0 else 0

print(f"  • 基因GeneID覆盖率: {geneid_coverage:.1f}% ({genes_with_id}/{total_genes})",
      "✓" if geneid_coverage == 100 else "⚠")

# 总结
print("\n" + "=" * 80)
print("📈 数据概览总结")
print("=" * 80)
print(f"""
  总节点数:     {total_nodes:>8,} 个
  总关系数:     {total_rels:>8,} 条
  
  核心实体:
    • 药物:     {sum(n['count'] for n in nodes if n['type'] == 'Drug'):>8,} 个
    • 蛋白质:   {sum(n['count'] for n in nodes if n['type'] == 'Protein'):>8,} 个
    • 基因:     {sum(n['count'] for n in nodes if n['type'] == 'Gene'):>8,} 个
  
  核心关系:
    • TARGETS:  {sum(r['count'] for r in rels if r['rel_type'] == 'TARGETS'):>8,} 条
    • ENCODES:  {sum(r['count'] for r in rels if r['rel_type'] == 'ENCODES'):>8,} 条
  
  数据质量:
    • UniProt覆盖率: {uniprot_coverage:.1f}%
    • GeneID覆盖率:  {geneid_coverage:.1f}%
    • 孤立节点:      {orphan_genes + orphan_proteins} 个
""")

print("=" * 80)
print("✅ 数据完整性验证完成！")
print("=" * 80)
print("\n🎉 生物医学知识图谱已准备就绪！")
print("   访问 http://localhost:3000/bio-graph 开始探索")
print("=" * 80)
